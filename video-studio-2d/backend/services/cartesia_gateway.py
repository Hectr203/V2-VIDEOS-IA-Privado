"""
Gateway resiliente multi-cuenta con rotación y failover para Cartesia (Sonic TTS).

Almacenamiento unificado en `video-studio-2d/backend/.env` (ignorado en Git):
  - `CARTESIA_API_KEY_1` .. `CARTESIA_API_KEY_N`
  - `CARTESIA_API_KEYS` (lista separada por comas)
  - `CARTESIA_API_KEY` (clave única)
  - `CARTESIA_MODEL_ID` (default: `sonic-latest`)
  - `CARTESIA_VOICE_ID` (opcional)
  - `CARTESIA_VERSION` (default: `2025-04-16`)
"""
from __future__ import annotations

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

API_BASE_URL = "https://api.cartesia.ai"
DEFAULT_MODEL_ID = "sonic-latest"
DEFAULT_API_VERSION = "2025-04-16"
DEFAULT_LANGUAGE = "es"
DEFAULT_TIMEOUT_SECONDS = 35
EXHAUSTED_COOLDOWN_SECONDS = 900.0
TRANSIENT_COOLDOWN_SECONDS = 120.0


def collect_cartesia_keys(env: Optional[Dict[str, str]] = None) -> List[Tuple[str, str]]:
    source = env if env is not None else dict(os.environ)
    collected: List[Tuple[str, str]] = []
    seen: set[str] = set()
    used_labels: set[str] = set()

    def _add(label: Optional[str], raw_key: str) -> None:
        clean = (raw_key or "").strip().strip("\"'")
        if not clean or clean.lower().startswith(("tu_api_key", "your_api_key", "sk_car_ejemplo")):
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
        m = re.fullmatch(r"CARTESIA_API_KEY_(\d+)", k)
        if m:
            indexed.append((int(m.group(1)), f"cuenta_{int(m.group(1))}", v))
    for _, lbl, val in sorted(indexed, key=lambda x: x[0]):
        _add(lbl, val)

    for raw in re.split(r"[\n,]+", source.get("CARTESIA_API_KEYS", "")):
        _add(None, raw)

    _add(None, source.get("CARTESIA_API_KEY", ""))
    return collected


class CartesiaGateway:
    def __init__(self, env_file: Optional[Path] = None) -> None:
        load_backend_env(env_file=env_file)
        self._lock = threading.Lock()
        self._accounts = collect_cartesia_keys()
        self._cooldowns: Dict[str, float] = {}
        self.default_model_id = os.getenv("CARTESIA_MODEL_ID", DEFAULT_MODEL_ID).strip() or DEFAULT_MODEL_ID
        self.default_voice_id = os.getenv("CARTESIA_VOICE_ID", "").strip()
        self.api_version = os.getenv("CARTESIA_VERSION", DEFAULT_API_VERSION).strip() or DEFAULT_API_VERSION

    @property
    def has_keys(self) -> bool:
        return len(self._accounts) > 0

    def _headers(self, api_key: str) -> Dict[str, str]:
        return {
            "X-API-Key": api_key,
            "Cartesia-Version": self.api_version,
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
            "provider": "cartesia",
            "configured_accounts": len(self._accounts),
            "ready_accounts": ready,
            "default_model_id": self.default_model_id,
            "default_voice_id": self.default_voice_id or "(sin configurar)",
            "api_version": self.api_version,
            "accounts": accounts_out,
        }

    def list_voices(self, language: str = "es") -> List[Dict[str, Any]]:
        if not self._accounts:
            return []
        for label, key in self._accounts:
            req = urllib.request.Request(
                f"{API_BASE_URL}/voices?limit=100",
                headers=self._headers(key),
                method="GET",
            )
            try:
                with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT_SECONDS) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    items = data if isinstance(data, list) else data.get("data", [])
                    if language:
                        filtered = [v for v in items if str(v.get("language", "")).lower().startswith(language.lower())]
                        if filtered:
                            return filtered
                    return items
            except Exception:
                continue
        return []

    def synthesize_with_failover(
        self,
        text: str,
        voice_id: Optional[str] = None,
        model_id: Optional[str] = None,
        language: str = DEFAULT_LANGUAGE,
        speed: str = "normal",
    ) -> Dict[str, Any]:
        if not self._accounts:
            raise RuntimeError("No hay claves CARTESIA_API_KEY_* configuradas en video-studio-2d/backend/.env")

        target_voice = (voice_id or self.default_voice_id).strip()
        if not target_voice:
            voices = self.list_voices(language=language)
            if voices:
                target_voice = str(voices[0].get("id") or "")
        if not target_voice:
            raise RuntimeError("Falta CARTESIA_VOICE_ID (configúralo en .env o pásalo por argumento).")

        payload = {
            "model_id": (model_id or self.default_model_id).strip(),
            "transcript": text,
            "voice": {"mode": "id", "id": target_voice},
            "language": language,
            "output_format": {
                "container": "mp3",
                "bit_rate": 128000,
                "sample_rate": 44100,
            },
        }
        if speed and speed != "normal":
            payload["generation_config"] = {"speed": speed}

        body = json.dumps(payload).encode("utf-8")
        last_err: Optional[str] = None
        now = time.time()

        for label, key in self._accounts:
            if self._cooldowns.get(label, 0.0) > now:
                continue
            req = urllib.request.Request(
                f"{API_BASE_URL}/tts/bytes",
                data=body,
                headers=self._headers(key),
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT_SECONDS) as resp:
                    audio_bytes = resp.read()
                if not audio_bytes:
                    raise RuntimeError("Cartesia devolvió audio vacío")
                return {
                    "provider": "cartesia",
                    "account": label,
                    "voice_id": target_voice,
                    "model_id": payload["model_id"],
                    "audio_bytes": audio_bytes,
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

        raise RuntimeError(f"Todas las cuentas de Cartesia fallaron ({last_err})")
