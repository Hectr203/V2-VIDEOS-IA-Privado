#!/usr/bin/env python3
"""
Masterización EBU R128 en dos pasadas y QA de audio para videos MP4.

Flujo:
1. Verifica con ``ffprobe`` si el video contiene pista de audio.
   Si no tiene audio, escribe el reporte JSON (``has_audio: false``) y termina con código 0.
2. Paso 1: Mide el loudness integrado (LUFS), True Peak (dBTP), LRA y offset
   con ``ffmpeg`` (``loudnorm=...:print_format=json``).
3. Paso 2 (salvo ``--solo-medir``): Aplica normalización lineal exacta en
   segunda pasada copiando el stream de video sin recodificar
   (``-c:v copy -c:a aac -b:a 192k -ar 48000``) sobre un archivo temporal
   ``.master.tmp.mp4`` y reemplaza atómicamente el video original.
4. Paso 3: Vuelve a medir el video resultante y evalúa ``ebu_r128_pass``
   (``-20.5 <= output_i <= -16.5`` y ``output_tp <= -1.0``).
5. Guarda el reporte JSON y muestra un resumen en consola.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

TARGET_LUFS_DEFAULT = -18.5
TARGET_TP_DEFAULT = -1.2
LRA_DEFAULT = 11.0
EBU_R128_MIN_LUFS = -20.5
EBU_R128_MAX_LUFS = -16.5
EBU_R128_MAX_TP = -1.0


def _parse_float(value: Any) -> float | None:
    """Convierte un valor de medición a float finito, o None si es infinito/inválido."""
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    return parsed if math.isfinite(parsed) else None


def _extraer_json_loudnorm(stderr: str) -> dict[str, Any]:
    """Extrae el bloque JSON emitido por el filtro loudnorm desde stderr."""
    candidatos = list(re.finditer(r"\{[^{}]*\}", stderr, re.DOTALL))
    for match in reversed(candidatos):
        try:
            data = json.loads(match.group(0))
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict) and "input_i" in data and "input_tp" in data:
            return data
    raise RuntimeError(
        "No se pudo extraer el bloque JSON de loudnorm desde la salida de ffmpeg."
    )


def tiene_pista_audio(video_path: Path) -> bool:
    """Comprueba con ffprobe si el video tiene al menos una pista de audio."""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "a",
        "-show_entries",
        "stream=index,codec_type",
        "-of",
        "json",
        str(video_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(
            f"ffprobe falló al inspeccionar {video_path}: {res.stderr.strip()}"
        )
    data = json.loads(res.stdout or "{}")
    streams = data.get("streams", [])
    return len(streams) > 0


def medir_loudnorm(
    video_path: Path,
    target_lufs: float = TARGET_LUFS_DEFAULT,
    target_tp: float = TARGET_TP_DEFAULT,
    lra: float = LRA_DEFAULT,
) -> dict[str, Any]:
    """Ejecuta medición loudnorm (paso 1) sobre el video y retorna el JSON crudo."""
    filtro = (
        f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={lra}:print_format=json"
    )
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-i",
        str(video_path),
        "-af",
        filtro,
        "-f",
        "null",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(
            f"ffmpeg falló midiendo loudnorm en {video_path}: {res.stderr.strip()}"
        )
    return _extraer_json_loudnorm(res.stderr)


def normalizar_audio_lineal(
    video_path: Path,
    medicion: dict[str, Any],
    target_lufs: float = TARGET_LUFS_DEFAULT,
    target_tp: float = TARGET_TP_DEFAULT,
    lra: float = LRA_DEFAULT,
) -> None:
    """Aplica normalización lineal (paso 2) a archivo temporal y reemplaza atómicamente."""
    tmp_path = video_path.parent / f"{video_path.stem}.master.tmp.mp4"
    filtro = (
        f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={lra}:"
        f"measured_I={medicion['input_i']}:"
        f"measured_TP={medicion['input_tp']}:"
        f"measured_LRA={medicion['input_lra']}:"
        f"measured_thresh={medicion['input_thresh']}:"
        f"offset={medicion['target_offset']}:"
        f"linear=true"
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-nostats",
        "-i",
        str(video_path),
        "-af",
        filtro,
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        str(tmp_path),
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0 or not tmp_path.is_file():
            raise RuntimeError(
                f"ffmpeg falló aplicando normalización lineal en {video_path}: "
                f"{res.stderr.strip()}"
            )
        os.replace(tmp_path, video_path)
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def evaluar_ebu_r128(output_i: float | None, output_tp: float | None) -> bool:
    """Evalúa si las métricas finales cumplen el rango EBU R128 de la agencia."""
    if output_i is None or output_tp is None:
        return False
    return (EBU_R128_MIN_LUFS <= output_i <= EBU_R128_MAX_LUFS) and (
        output_tp <= EBU_R128_MAX_TP
    )


def masterizar_audio_video(
    video_path: Path,
    reporte_path: Path | None = None,
    target_lufs: float = TARGET_LUFS_DEFAULT,
    target_tp: float = TARGET_TP_DEFAULT,
    solo_medir: bool = False,
) -> dict[str, Any]:
    """Ejecuta el flujo completo de masterización EBU R128 y QA de audio."""
    video_path = video_path.resolve()
    if not video_path.is_file():
        raise FileNotFoundError(f"No se encontró el archivo de video: {video_path}")

    if reporte_path is None:
        reporte_path = video_path.parent / "qa_audio.json"
    else:
        reporte_path = reporte_path.resolve()
    reporte_path.parent.mkdir(parents=True, exist_ok=True)

    if not tiene_pista_audio(video_path):
        reporte: dict[str, Any] = {
            "video": str(video_path),
            "has_audio": False,
            "ebu_r128_pass": False,
            "note": "sin pista de audio",
            "target_lufs": target_lufs,
            "target_tp": target_tp,
            "solo_medir": solo_medir,
        }
        reporte_path.write_text(
            json.dumps(reporte, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        return reporte

    # Paso 1: Medición inicial
    medicion_inicial = medir_loudnorm(
        video_path, target_lufs=target_lufs, target_tp=target_tp
    )
    input_i = _parse_float(medicion_inicial.get("input_i"))
    input_tp = _parse_float(medicion_inicial.get("input_tp"))
    input_lra = _parse_float(medicion_inicial.get("input_lra"))
    input_thresh = _parse_float(medicion_inicial.get("input_thresh"))
    target_offset = _parse_float(medicion_inicial.get("target_offset"))

    # Paso 2 y Paso 3
    if solo_medir or input_i is None or input_tp is None:
        medicion_final = medicion_inicial
    else:
        normalizar_audio_lineal(
            video_path,
            medicion_inicial,
            target_lufs=target_lufs,
            target_tp=target_tp,
        )
        medicion_final = medir_loudnorm(
            video_path, target_lufs=target_lufs, target_tp=target_tp
        )

    # En la medición de verificación sobre el video resultante, la señal medida
    # aparece en los campos input_* de la salida JSON de loudnorm.
    output_i = _parse_float(medicion_final.get("input_i"))
    output_tp = _parse_float(medicion_final.get("input_tp"))
    output_lra = _parse_float(medicion_final.get("input_lra"))
    output_thresh = _parse_float(medicion_final.get("input_thresh"))
    ebu_pass = evaluar_ebu_r128(output_i, output_tp)

    reporte = {
        "video": str(video_path),
        "has_audio": True,
        "solo_medir": solo_medir,
        "target_lufs": target_lufs,
        "target_tp": target_tp,
        "input_i": input_i,
        "input_tp": input_tp,
        "input_lra": input_lra,
        "input_thresh": input_thresh,
        "target_offset": target_offset,
        "output_i": output_i,
        "output_tp": output_tp,
        "output_lra": output_lra,
        "output_thresh": output_thresh,
        "ebu_r128_pass": ebu_pass,
    }
    reporte_path.write_text(
        json.dumps(reporte, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return reporte


def _imprimir_resumen(reporte: dict[str, Any], reporte_path: Path) -> None:
    """Imprime un resumen legible de la medición y QA de audio."""
    print(f"Video: {reporte['video']}")
    if not reporte["has_audio"]:
        print(f"Estado: {reporte['note']} (ebu_r128_pass=False)")
    else:
        estado = "PASS" if reporte["ebu_r128_pass"] else "FAIL"
        print(
            f"Entrada: {reporte['input_i']} LUFS | TP {reporte['input_tp']} dBTP"
        )
        print(
            f"Salida : {reporte['output_i']} LUFS | TP {reporte['output_tp']} dBTP"
        )
        print(f"EBU R128 QA: {estado}")
    print(f"Reporte: {reporte_path}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Masteriza el audio de un video MP4 a EBU R128 en 2 pasadas "
            "(loudnorm lineal) y genera un reporte JSON de QA."
        )
    )
    parser.add_argument(
        "--video",
        required=True,
        help="Ruta al archivo de video MP4 a medir/masterizar.",
    )
    parser.add_argument(
        "--reporte",
        default=None,
        help="Ruta del archivo JSON de reporte (default: <dir_video>/qa_audio.json).",
    )
    parser.add_argument(
        "--target-lufs",
        type=float,
        default=TARGET_LUFS_DEFAULT,
        help=f"Objetivo de sonoridad integrada en LUFS (default: {TARGET_LUFS_DEFAULT}).",
    )
    parser.add_argument(
        "--target-tp",
        type=float,
        default=TARGET_TP_DEFAULT,
        help=f"Objetivo de True Peak en dBTP (default: {TARGET_TP_DEFAULT}).",
    )
    parser.add_argument(
        "--solo-medir",
        action="store_true",
        help="Solo mide y escribe el reporte JSON sin modificar el video.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    video_path = Path(args.video)
    reporte_path = (
        Path(args.reporte)
        if args.reporte is not None
        else video_path.resolve().parent / "qa_audio.json"
    )

    try:
        reporte = masterizar_audio_video(
            video_path=video_path,
            reporte_path=reporte_path,
            target_lufs=args.target_lufs,
            target_tp=args.target_tp,
            solo_medir=args.solo_medir,
        )
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    _imprimir_resumen(reporte, reporte_path.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
