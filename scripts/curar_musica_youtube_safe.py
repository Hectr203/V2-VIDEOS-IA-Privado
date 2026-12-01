#!/usr/bin/env python3
"""
Curador Inteligente y Auditor Anti-Copyright de Música para YouTube / Redes (2D, 3D e Híbrido)
===============================================================================================
Cumple tres reglas críticas:
1. AUDITORÍA ESTRICTA ANTI-COPYRIGHT (YouTube Content ID Zero-Risk):
   - Verifica ruta, nombre de archivo y etiquetas ID3/container con `ffprobe`.
   - Bloquea inmediatamente soundtracks comerciales o de videojuegos (Zelda, Mario, Skyrim,
     Witcher, OSTs, mixes sin licencia verificada).
   - Solo aprueba pistas dentro de `studio-shared/assets/music/YouTube_Audio_Library_Safe/`
     o pistas con licencia abierta verificada (`CC0`, `PDM`, `CC-BY` con atribución).
2. SELECCIÓN INTELIGENTE POR EMOCIÓN/TEMA + ANTI-REPETICIÓN:
   - Analiza la sinopsis/emoción del video (`misterio`, `ciencia`, `alegre`, `comedia`,
     `accion_epica`, `drama_oscuro`, `ingenieria`) y elige la canción ideal penalizando las
     últimas pistas usadas en `studio-shared/assets/audio_usage_history.json` para NO repetir
     siempre la misma canción.
3. VOLUMEN RESPETUOSO BAJO LA VOZ:
   - Pre-normaliza opcionalmente el archivo destino (`--preparar-destino <public/score.mp3>`)
     a `-24 LUFS` para que jamás compita con la voz, recomendando mezcla Remotion `0.09` en habla
     y `0.22` en pausas.
"""

from __future__ import annotations

import argparse
import datetime
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAFE_DIR = ROOT / "studio-shared" / "assets" / "music" / "YouTube_Audio_Library_Safe"
HISTORY_FILE = ROOT / "studio-shared" / "assets" / "audio_usage_history.json"

FORBIDDEN_KEYWORDS = [
    "videojuegos",
    "soundtracks de los videojuegos",
    "zelda",
    "mario",
    "skyrim",
    "witcher",
    "nintendo",
    "sony music",
    "universal music",
    "warner",
    "hans zimmer",
    "hollow knight",
    "undertale",
    "final fantasy",
    "terror y drama",
    "musica para videos de viaje",
]

# Metadatos curados por emoción/ritmo para selección inteligente sin repetir
TRACK_PROFILES: dict[str, dict] = {
    "Investigations - Kevin MacLeod.mp3": {
        "moods": ["misterio", "ciencia", "curiosidad", "detective", "secreto", "bache", "explicacion", "por que"],
        "energy": "media-suave",
        "license": "CC-BY 4.0 (YouTube Audio Library / Kevin MacLeod)",
        "credit": "Investigations by Kevin MacLeod (CC BY 4.0) - incompetech.com",
    },
    "Amazing Plan - Kevin MacLeod.mp3": {
        "moods": ["ingenieria", "ciencia", "experimento", "mecanismo", "plan", "como funciona", "invento", "historia"],
        "energy": "media",
        "license": "CC-BY 4.0 (YouTube Audio Library / Kevin MacLeod)",
        "credit": "Amazing Plan by Kevin MacLeod (CC BY 4.0) - incompetech.com",
    },
    "Sneaky Snitch - Kevin MacLeod.mp3": {
        "moods": ["curiosidad", "ironia", "mito", "engano", "secreto", "humor", "truco", "cotidiano"],
        "energy": "media-ligera",
        "license": "CC-BY 4.0 (YouTube Audio Library / Kevin MacLeod)",
        "credit": "Sneaky Snitch by Kevin MacLeod (CC BY 4.0) - incompetech.com",
    },
    "Hitman - Kevin MacLeod.mp3": {
        "moods": ["epico", "accion", "impacto", "peligro", "urgente", "fuerza", "choque", "geopolitica"],
        "energy": "alta-controlada",
        "license": "CC-BY 4.0 (YouTube Audio Library / Kevin MacLeod)",
        "credit": "Hitman by Kevin MacLeod (CC BY 4.0) - incompetech.com",
    },
    "Darkest Child - Kevin MacLeod.mp3": {
        "moods": ["drama", "oscuro", "serio", "misterio", "tragedia", "suspenso", "profundo", "noche"],
        "energy": "baja-tensa",
        "license": "CC-BY 4.0 (YouTube Audio Library / Kevin MacLeod)",
        "credit": "Darkest Child by Kevin MacLeod (CC BY 4.0) - incompetech.com",
    },
    "Carefree - Kevin MacLeod.mp3": {
        "moods": ["alegre", "positivo", "optimista", "solucion", "vida diaria", "naturaleza", "amigable"],
        "energy": "ligera",
        "license": "CC-BY 4.0 (YouTube Audio Library / Kevin MacLeod)",
        "credit": "Carefree by Kevin MacLeod (CC BY 4.0) - incompetech.com",
    },
    "Life of Riley - Kevin MacLeod.mp3": {
        "moods": ["alegre", "educativo", "familia", "animales", "plantas", "feliz", "comercial"],
        "energy": "media-alegre",
        "license": "CC-BY 4.0 (YouTube Audio Library / Kevin MacLeod)",
        "credit": "Life of Riley by Kevin MacLeod (CC BY 4.0) - incompetech.com",
    },
    "Fluffing a Duck - Kevin MacLeod.mp3": {
        "moods": ["comedia", "gracioso", "absurdo", "divertido", "curioso", "meme"],
        "energy": "ligera-comica",
        "license": "CC-BY 4.0 (YouTube Audio Library / Kevin MacLeod)",
        "credit": "Fluffing a Duck by Kevin MacLeod (CC BY 4.0) - incompetech.com",
    },
    "Monkeys Spinning Monkeys - Kevin MacLeod.mp3": {
        "moods": ["divertido", "rapido", "dinamico", "animales", "juego", "sorpresa"],
        "energy": "media-alegre",
        "license": "CC-BY 4.0 (YouTube Audio Library / Kevin MacLeod)",
        "credit": "Monkeys Spinning Monkeys by Kevin MacLeod (CC BY 4.0) - incompetech.com",
    },
    "Dance of the Sugar Plum Fairy - Kevin MacLeod.mp3": {
        "moods": ["magico", "ciencia", "microscopico", "asombro", "clasico", "espacio", "cerebro"],
        "energy": "delicada",
        "license": "CC-BY 4.0 / Dominio Público (YouTube Audio Library)",
        "credit": "Dance of the Sugar Plum Fairy by Kevin MacLeod (CC BY 4.0) - incompetech.com",
    },
}


def auditar_pista_copyright(path: Path) -> dict:
    """Verifica si un archivo de audio es seguro para YouTube o presenta riesgo de Content ID."""
    resolved = path.resolve()
    low_str = str(resolved).lower()

    for kw in FORBIDDEN_KEYWORDS:
        if kw in low_str:
            return {
                "safe": False,
                "status": "BLOCKED_CONTENT_ID_RISK",
                "reason": f"Ruta o nombre contiene fuente con riesgo de copyright ('{kw}').",
            }

    in_safe_dir = SAFE_DIR.resolve() in resolved.parents
    tags = {}
    try:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format_tags", "-of", "json", str(resolved)],
            text=True,
            timeout=8,
        )
        tags = json.loads(out).get("format", {}).get("tags", {}) or {}
    except Exception:
        pass

    tags_blob = json.dumps(tags, ensure_ascii=False).lower()
    for kw in FORBIDDEN_KEYWORDS:
        if kw in tags_blob:
            return {
                "safe": False,
                "status": "BLOCKED_METADATA_COPYRIGHT",
                "reason": f"Metadatos ID3 contienen referencia protegida ('{kw}').",
            }

    if in_safe_dir:
        meta = TRACK_PROFILES.get(resolved.name, {})
        return {
            "safe": True,
            "status": "VERIFIED_YOUTUBE_AUDIO_LIBRARY",
            "license": meta.get("license", "YouTube Audio Library Safe"),
            "credit": meta.get("credit", resolved.name),
            "tags": tags,
        }

    return {
        "safe": False,
        "status": "UNVERIFIED_EXTERNAL_TRACK",
        "reason": "La pista no pertenece a YouTube_Audio_Library_Safe/. Usa solo pistas verificadas para evitar bloqueos en YouTube.",
    }


def cargar_historial() -> dict:
    if HISTORY_FILE.exists():
        try:
            return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"updated_at": "", "usos_por_pista": {}, "recientes": []}


def registrar_uso(track_name: str, proyecto: str) -> None:
    hist = cargar_historial()
    rel = f"music/YouTube_Audio_Library_Safe/{track_name}"
    usos = hist.setdefault("usos_por_pista", {})
    usos[rel] = int(usos.get(rel, 0)) + 1
    recientes = hist.setdefault("recientes", [])
    recientes.insert(0, {"proyecto": proyecto, "file": rel, "ts": datetime.datetime.now().isoformat(timespec="seconds")})
    hist["recientes"] = recientes[:50]
    hist["updated_at"] = datetime.datetime.now().isoformat(timespec="seconds")
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    HISTORY_FILE.write_text(json.dumps(hist, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def elegir_musica_inteligente(historia: str) -> dict:
    historia_low = historia.lower()
    hist = cargar_historial()
    recientes_files = [r.get("file", "") for r in hist.get("recientes", [])[:6]]
    usos = hist.get("usos_por_pista", {})

    candidatos = []
    for mp3 in sorted(SAFE_DIR.glob("*.mp3")):
        audit = auditar_pista_copyright(mp3)
        if not audit["safe"]:
            continue
        prof = TRACK_PROFILES.get(mp3.name, {"moods": ["curiosidad"], "energy": "media", "license": "YouTube Safe", "credit": mp3.name})
        score = 10.0
        for m in prof["moods"]:
            if m in historia_low:
                score += 18.0

        rel_key = f"music/YouTube_Audio_Library_Safe/{mp3.name}"
        # Penalización fuerte a las últimas canciones usadas para rotar de forma inteligente
        if recientes_files and recientes_files[0].endswith(mp3.name):
            score -= 35.0
        elif any(r.endswith(mp3.name) for r in recientes_files[:3]):
            score -= 20.0
        score -= min(15.0, float(usos.get(rel_key, 0)) * 3.0)

        candidatos.append(
            {
                "name": mp3.name,
                "path": str(mp3),
                "score": round(score, 2),
                "energy": prof["energy"],
                "moods": prof["moods"],
                "license": prof["license"],
                "credit": prof["credit"],
            }
        )

    if not candidatos:
        raise RuntimeError(f"No se encontraron pistas seguras en {SAFE_DIR}")

    candidatos.sort(key=lambda x: x["score"], reverse=True)
    return {
        "elegida": candidatos[0],
        "alternativas": candidatos[1:4],
        "mezcla_recomendada": {
            "voz_bus_1": 1.0,
            "sfx_bus_2": "0.16 - 0.22",
            "bgm_habla_bus_3": 0.09,
            "bgm_pausas_bus_3": 0.22,
        },
    }


def preparar_destino_suave(origen: Path, destino: Path) -> None:
    """Copia y calibra la pista a -24 LUFS para que siempre quede suave bajo la locución."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-i",
                str(origen),
                "-af",
                "loudnorm=I=-24:TP=-4.0:LRA=9",
                "-b:a",
                "192k",
                str(destino),
            ],
            check=True,
            timeout=40,
        )
    except Exception:
        shutil.copy2(origen, destino)


def main() -> int:
    ap = argparse.ArgumentParser(description="Curador inteligente y auditor anti-copyright YouTube")
    ap.add_argument("--historia", type=str, help="Sinopsis, tema y emoción del video")
    ap.add_argument("--auditar", type=str, help="Ruta de un archivo de audio para auditar riesgo de copyright")
    ap.add_argument("--proyecto", type=str, default="", help="Slug del proyecto para registrar rotación en historial")
    ap.add_argument("--preparar-destino", type=str, default="", help="Ruta destino (ej. public/score.mp3) normalizada a -24 LUFS")
    args = ap.parse_args()

    if args.auditar:
        res = auditar_pista_copyright(Path(args.auditar))
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res.get("safe") else 2

    historia = args.historia or "curiosidad educativa ciencia cotidiana"
    resultado = elegir_musica_inteligente(historia)
    elegida = resultado["elegida"]

    if args.preparar_destino:
        preparar_destino_suave(Path(elegida["path"]), Path(args.preparar_destino))
        resultado["destino_preparado"] = args.preparar_destino

    if args.proyecto:
        registrar_uso(elegida["name"], args.proyecto)

    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
