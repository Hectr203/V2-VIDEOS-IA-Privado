#!/usr/bin/env python3
"""CLI genérico y libre de datos privados para listar y probar modelos locales de Applio (RVC v2)."""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def find_applio_root() -> Path | None:
    for candidate in (REPO_ROOT / "Applio", REPO_ROOT / "studio-shared" / "tools" / "Applio"):
        if (candidate / "core.py").is_file():
            return candidate
    return None


def discover_models() -> dict[str, dict[str, str]]:
    root = find_applio_root()
    if root is None:
        return {}
    logs_dir = root / "logs"
    if not logs_dir.is_dir():
        return {}
    models: dict[str, dict[str, str]] = {}
    for entry in sorted(logs_dir.iterdir()):
        if not entry.is_dir():
            continue
        pths = [p for p in sorted(entry.glob("*.pth")) if not re.match(r"^[GD]_\d+\.pth$", p.name)]
        if not pths:
            continue
        idxs = sorted(entry.glob("*.index"))
        models[entry.name] = {
            "pth": str(pths[-1]),
            "index": str(idxs[-1]) if idxs else "",
            "dir": str(entry),
        }
    return models


async def _edge_tts_to_file(text: str, voice: str, rate: str, out_mp3: Path) -> None:
    import edge_tts  # type: ignore

    comm = edge_tts.Communicate(text, voice, rate=rate)
    await comm.save(str(out_mp3))


def cmd_listar(args: argparse.Namespace) -> int:
    models = discover_models()
    if args.json:
        print(json.dumps(models, ensure_ascii=False, indent=2))
        return 0
    if not models:
        print("No se encontraron modelos locales de Applio en Applio/logs/.")
        return 1
    print("=== MODELOS LOCALES APPLIO (IGNORADOS EN GIT) ===")
    for name, info in models.items():
        pth_name = Path(info["pth"]).name
        idx_name = Path(info["index"]).name if info["index"] else "sin .index"
        print(f"  - {name} | pth={pth_name} | index={idx_name}")
    return 0


def cmd_probar(args: argparse.Namespace) -> int:
    root = find_applio_root()
    models = discover_models()
    if root is None or args.modelo not in models:
        print(f"Modelo '{args.modelo}' no disponible. Disponibles: {', '.join(models.keys())}")
        return 1
    info = models[args.modelo]
    py_bin = root / ".venv" / "bin" / "python"
    if not py_bin.is_file():
        py_bin = Path(sys.executable)

    out_path = Path(args.salida).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        base_mp3 = Path(td) / "base.mp3"
        asyncio.run(_edge_tts_to_file(args.texto, args.voz_base, args.velocidad, base_mp3))
        cmd = [
            str(py_bin),
            str(root / "core.py"),
            "infer",
            "--input-path", str(base_mp3),
            "--output-path", str(out_path),
            "--pth-path", info["pth"],
            "--index-path", info["index"],
            "--pitch", str(args.pitch),
            "--index-rate", str(args.index_rate),
            "--f0-method", "rmvpe",
            "--embedder-model", "contentvec",
            "--export-format", "MP3",
        ]
        res = subprocess.run(cmd, cwd=str(root), capture_output=True, text=True)
        if res.returncode != 0 or not out_path.is_file():
            print("Error ejecutando Applio infer:", res.stderr or res.stdout)
            return 1
    print(f"✅ Audio de prueba generado con '{args.modelo}': {out_path}")
    return 0


def load_local_presets(root: Path) -> dict[str, dict]:
    presets_file = root / "presets_locales.json"
    if not presets_file.is_file():
        return {}
    try:
        data = json.loads(presets_file.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def cmd_convertir(args: argparse.Namespace) -> int:
    root = find_applio_root()
    models = discover_models()
    if root is None or args.modelo not in models:
        print(f"Modelo '{args.modelo}' no disponible. Disponibles: {', '.join(models.keys())}")
        return 1
    in_path = Path(args.entrada).expanduser().resolve()
    if not in_path.is_file():
        print(f"No existe el archivo de entrada: {in_path}")
        return 1
    out_path = Path(args.salida).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    info = models[args.modelo]
    preset = load_local_presets(root).get(args.modelo, {})
    py_bin = root / ".venv" / "bin" / "python"
    if not py_bin.is_file():
        py_bin = Path(sys.executable)

    if args.pitch is not None:
        pitch = args.pitch
    elif args.genero_origen == "femenina" and "pitch_desde_femenina" in preset:
        pitch = int(preset["pitch_desde_femenina"])
    elif args.genero_origen == "masculina" and "pitch_desde_masculina" in preset:
        pitch = int(preset["pitch_desde_masculina"])
    else:
        pitch = int(preset.get("pitch", 0))

    f0_method = str(preset.get("f0_method", "fcpe"))
    index_rate = float(args.index_rate if args.index_rate is not None else preset.get("index_rate", 0.35))
    protect = float(preset.get("protect", 0.48))
    volume_envelope = float(preset.get("volume_envelope", 0.25))
    pre_gain = preset.get("pre_gain_db", -6)
    velocidad = float(args.velocidad if args.velocidad is not None else preset.get("velocidad_pre", 1.25))
    deesser_pre = preset.get("deesser_pre", "equalizer=f=6800:t=q:w=1.4:g=-6,equalizer=f=8500:t=q:w=1.5:g=-5")
    post_eq = preset.get("post_eq", "equalizer=f=3000:t=q:w=1.2:g=1.5,equalizer=f=6800:t=q:w=1.5:g=-3")
    target_lufs = float(preset.get("target_lufs", -18.5))

    with tempfile.TemporaryDirectory() as td:
        pre_wav = Path(td) / "pre.wav"
        raw_wav = Path(td) / "raw.wav"
        pre_filters = []
        if abs(velocidad - 1.0) > 0.01:
            clamped = max(0.5, min(2.0, velocidad))
            pre_filters.append(f"atempo={clamped:.3f}")
        pre_filters.append(f"volume={pre_gain}dB")
        if deesser_pre:
            pre_filters.append(deesser_pre)
        pre_af = ",".join(pre_filters)
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(in_path), "-af", pre_af, "-ar", "48000", "-ac", "1", str(pre_wav), "-loglevel", "error"],
            check=True,
        )
        cmd = [
            str(py_bin),
            str(root / "core.py"),
            "infer",
            "--input-path", str(pre_wav),
            "--output-path", str(raw_wav),
            "--pth-path", info["pth"],
            "--index-path", info["index"],
            "--f0-method", f0_method,
            "--pitch", str(pitch),
            "--index-rate", str(index_rate),
            "--protect", str(protect),
            "--volume-envelope", str(volume_envelope),
            "--export-format", "WAV",
        ]
        if preset.get("formant_shifting"):
            cmd.extend([
                "--formant-shifting",
                "--formant-qfrency", str(preset.get("formant_qfrency", 1.0)),
                "--formant-timbre", str(preset.get("formant_timbre", 1.0)),
            ])
        res = subprocess.run(cmd, cwd=str(root), capture_output=True, text=True)
        if res.returncode != 0 or not raw_wav.is_file():
            print("Error ejecutando Applio infer:", res.stderr or res.stdout)
            return 1
        post_af = f"{post_eq},loudnorm=I={target_lufs}:TP=-2.0:LRA=7" if post_eq else f"loudnorm=I={target_lufs}:TP=-2.0:LRA=7"
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(raw_wav), "-af", post_af, "-b:a", "192k", str(out_path), "-loglevel", "error"],
            check=True,
        )
    print(f"✅ Audio convertido con '{args.modelo}' (vel={velocidad:.2f}x, pitch={pitch}, f0={f0_method}): {out_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Utilidad local de Applio RVC v2 para la agencia.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("listar", help="Lista modelos locales detectados en Applio/logs/")
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(func=cmd_listar)

    p_test = sub.add_parser("probar", help="Genera una frase de prueba con un modelo local")
    p_test.add_argument("--modelo", required=True)
    p_test.add_argument("--texto", required=True)
    p_test.add_argument("--salida", required=True)
    p_test.add_argument("--voz-base", default="es-CL-LorenzoNeural")
    p_test.add_argument("--velocidad", default="+12%")
    p_test.add_argument("--pitch", type=int, default=0)
    p_test.add_argument("--index-rate", type=float, default=0.75)
    p_test.set_defaults(func=cmd_probar)

    p_conv = sub.add_parser("convertir", help="Convierte un audio existente aplicando el preset local del modelo")
    p_conv.add_argument("--modelo", required=True)
    p_conv.add_argument("--entrada", required=True)
    p_conv.add_argument("--salida", required=True)
    p_conv.add_argument("--genero-origen", choices=("masculina", "femenina"), default="masculina")
    p_conv.add_argument("--pitch", type=int, default=None)
    p_conv.add_argument("--index-rate", type=float, default=None)
    p_conv.add_argument("--velocidad", type=float, default=None, help="Factor de velocidad previo a Applio (default: 1.25)")
    p_conv.set_defaults(func=cmd_convertir)

    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
