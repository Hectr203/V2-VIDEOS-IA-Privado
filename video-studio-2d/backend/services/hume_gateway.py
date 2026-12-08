"""
Gateway resiliente multi-cuenta con rotación y failover para Hume AI (Octave TTS).

Almacenamiento unificado en `video-studio-2d/backend/.env` (ignorado en Git):
  - `HUME_API_KEY_1` .. `HUME_API_KEY_N`
  - `HUME_API_KEYS` (lista separada por comas)
  - `HUME_API_KEY` (clave única)
  - `HUME_VOICE_ID` (opcional: nombre o UUID de voz en Hume)
  - `HUME_STYLE_PROMPT` (opcional: dirección actoral/emocional para Octave)
"""
from __future__ import annotations

import base64
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from backend.services.elevenlabs_gateway import load_backend_env, mask_api_key

API_BASE_URL = "https://api.hume.ai/v0/tts"
DEFAULT_STYLE_PROMPT = "Voz expresiva, cálida y dinámica de divulgación en español latinoamericano neutro."
DEFAULT_TIMEOUT_SECONDS = 40
EXHAUSTED_COOLDOWN_SECONDS = 900.0
TRANSIENT_COOLDOWN_SECONDS = 120.0


def collect_hume_keys(env: Optional[Dict[str, str]] = None) -> List[Tuple[str, str]]:
    source = env if env is not None else dict(os.environ)
    collected: List[Tuple[str, str]] = []
    seen: set[str] = set()
    used_labels: set[str] = set()

    def _add(label: Optional[str], raw_key: str) -> None:
        clean = (raw_key or "").strip().strip("\"'")
        if not clean or clean.lower().startswith(("tu_api_key", "your_api_key", "hume_ejemplo")):
            return
        if clean in seen:
            return
        idx = 1
        while f"cuenta_{idx}" in used_labels:
            idx += 1
        final_label = label if (label and label not in used_labels) else f"cuenta_{idx}"
        seen.add(clean)
        used_labels.add(final_label)
        collected.append((final_label, clean))

    indexed: List[Tuple[int, str, str]] = []
    for k, v in source.items():
        m = re.fullmatch(r"HUME_API_KEY_(\d+)", k)
        if m:
            indexed.append((int(m.group(1)), f"cuenta_{int(m.group(1))}", v))
    for _, lbl, val in sorted(indexed, key=lambda x: x[0]):
        _add(lbl, val)

    for raw in re.split(r"[\n,]+", source.get("HUME_API_KEYS", "")):
        _add(None, raw)

    _add(None, source.get("HUME_API_KEY", ""))
    return collected


class HumeGateway:
    def __init__(self, env_file: Optional[Path] = None) -> None:
        load_backend_env(env_file=env_file)
        self._lock = threading.Lock()
        self._accounts = collect_hume_keys()
        self._cooldowns: Dict[str, float] = {}
        self.default_voice_id = os.getenv("HUME_VOICE_ID", "").strip()
        self.default_style_prompt = os.getenv("HUME_STYLE_PROMPT", DEFAULT_STYLE_PROMPT).strip() or DEFAULT_STYLE_PROMPT

    @property
    def has_keys(self) -> bool:
        return len(self._accounts) > 0

    def _headers(self, api_key: str) -> Dict[str, str]:
        return {
            "X-Hume-Api-Key": api_key,
            "Content-Type": "application/json",
        }

    def list_accounts_status(self) -> Dict[str, Any]:
        now = time.time()
        accounts_out = []
        ready = 0
        for label, key in self._accounts:
            cd = self._cooldowns.get(label, 0.0)
            in_cd = cd > now
            if not in_cd:
                ready += 1
            accounts_out.append({
                "label": label,
                "masked_key": mask_api_key(key),
                "status": "cooldown" if in_cd else "active",
            })
        return {
            "provider": "hume",
            "configured_accounts": len(self._accounts),
            "ready_accounts": ready,
            "default_voice_id": self.default_voice_id or "(automática por descripción)",
            "default_style_prompt": self.default_style_prompt,
            "accounts": accounts_out,
        }

    def list_voices(self) -> List[Dict[str, Any]]:
        if not self._accounts:
            return []
        for _, key in self._accounts:
            req = urllib.request.Request(
                f"{API_BASE_URL}/voices?provider=HUME_AI",
                headers=self._headers(key),
                method="GET",
            )
            try:
                with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT_SECONDS) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    return data.get("voices_page", data.get("voices", [])) if isinstance(data, dict) else data
            except Exception:
                continue
        return []

    def synthesize_with_failover(
        self,
        text: str,
        voice_id: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        if not self._accounts:
            raise RuntimeError("No hay claves HUME_API_KEY_* configuradas en video-studio-2d/backend/.env")

        utterance: Dict[str, Any] = {
            "text": text,
            "description": (description or self.default_style_prompt).strip(),
        }
        chosen_voice = (voice_id or self.default_voice_id).strip()
        if chosen_voice:
            utterance["voice"] = {"name": chosen_voice, "provider": "HUME_AI"}

        payload = {
            "utterances": [utterance],
            "format": {"type": "mp3"},
            "num_generations": 1,
        }
        body = json.dumps(payload).encode("utf-8")
        last_err: Optional[str] = None
        now = time.time()

        for label, key in self._accounts:
            if self._cooldowns.get(label, 0.0) > now:
                continue
            req = urllib.request.Request(
                API_BASE_URL,
                data=body,
                headers=self._headers(key),
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT_SECONDS) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                gens = data.get("generations") or []
                audio_b64 = gens[0].get("audio") if gens else None
                if not audio_b64:
                    raise RuntimeError("Hume Octave devolvió respuesta sin audio base64")
                return {
                    "provider": "hume",
                    "account": label,
                    "voice_id": chosen_voice or "octave-auto",
                    "audio_bytes": base64.b64decode(audio_b64),
                }
            except urllib.error.HTTPError as exc:
                code = exc.code
                detail = exc.read().decode("utf-8", errors="ignore")[:240]
                last_err = f"{label} HTTP {code}: {detail}"
                with self._lock:
                    self._cooldowns[label] = time.time() + (
                        EXHAUSTED_COOLDOWN_SECONDS if code in (401, 402, 403, 429) else TRANSIENT_COOLDOWN_SECONDS
                    )
            except Exception as exc:
                last_err = f"{label}: {exc}"
                with self._lock:
                    self._cooldowns[label] = time.time() + TRANSIENT_COOLDOWN_SECONDS

        raise RuntimeError(f"Todas las cuentas de Hume AI fallaron ({last_err})")
