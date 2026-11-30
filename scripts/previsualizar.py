#!/usr/bin/env python3
"""
Pipeline de Previsualización Rápida (Stills) de Remotion para V2-VIDEOS-IA.

Genera fotogramas clave en segundos para mostrar al usuario "cómo va quedando"
antes de ejecutar el render completo del video en MP4.

Uso:
    python3 scripts/previsualizar.py --proyecto video-studio-3d/projects/un-dato-mas/2026-11-25/misterio-oro-3d/
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parents[1]


def previsualizar_proyecto(proyecto_path: Path, frames: list[int] | None = None) -> list[Path]:
    proyecto_path = proyecto_path.resolve()
    if not proyecto_path.exists():
        raise FileNotFoundError(f"No se encontró el directorio del proyecto: {proyecto_path}")

    previews_dir = proyecto_path / "previews"
    renders_dir = proyecto_path / "renders"
    previews_dir.mkdir(parents=True, exist_ok=True)
    renders_dir.mkdir(parents=True, exist_ok=True)

    es_3d = "video-studio-3d" in str(proyecto_path)
    studio_dir = WORKSPACE_ROOT / ("video-studio-3d" if es_3d else "video-studio-2d")

    render_mjs = proyecto_path / "render.mjs"
    if render_mjs.exists():
        generados: list[Path] = []
        print("📸 Generando previsualizaciones vía render.mjs (con alias shared-art/shared-art-3d)...")
        subprocess.run(["node", str(render_mjs), "--thumbnail"], cwd=studio_dir, check=True)
        subprocess.run(["node", str(render_mjs), "--stills"], cwd=studio_dir, check=True)
        thumb_render = renders_dir / "thumbnail.png"
        thumb_preview = previews_dir / "preview_thumbnail.png"
        if thumb_render.exists():
            import shutil
            shutil.copy2(thumb_render, thumb_preview)
            generados.append(thumb_preview)
        for p in sorted(previews_dir.glob("preview_beat_*.png")):
            generados.append(p)
        return generados

    entry_point = proyecto_path / "src" / "index.ts"
    if not entry_point.exists():
        entry_point = proyecto_path / "src" / "index.tsx"

    if not entry_point.exists():
        raise FileNotFoundError(f"No se encontró el punto de entrada Remotion en: {entry_point}")

    # Determinar si el proyecto pertenece a 2d o 3d para ubicar el binario de remotion
    remotion_bin = studio_dir / "remotion" / "node_modules" / ".bin" / "remotion"

    if not remotion_bin.exists():
        # Fallback a npx remotion
        remotion_cmd = ["npx", "remotion"]
    else:
        remotion_cmd = [str(remotion_bin)]

    generados: list[Path] = []

    # 1. Previsualizar Thumbnail (si la composición existe)
    thumb_output = previews_dir / "preview_thumbnail.png"
    print("📸 Generando vista previa de Miniatura (Thumbnail)...")
    cmd_thumb = remotion_cmd + [
        "still",
        str(entry_point),
        "Thumbnail",
        str(thumb_output),
        "--frame=0",
        f"--props={json_props(proyecto_path)}",
        "--log=error",
    ]
    try:
        subprocess.run(cmd_thumb, cwd=studio_dir, check=True)
        if thumb_output.exists():
            generados.append(thumb_output)
            print(f"  ✅ Miniatura: {thumb_output}")
    except subprocess.CalledProcessError as e:
        print(f"  ⚠️ No se pudo generar preview de Thumbnail (puede que no exista en la composición): {e}")

    # 2. Previsualizar fotogramas clave de la composición principal (Main o Film)
    comp_name = "Main"
    if frames is None:
        frames = [30, 90, 180]

    for idx, f in enumerate(frames, start=1):
        beat_output = previews_dir / f"preview_beat_{idx:02d}.png"
        print(f"📸 Generando captura de fotograma clave (frame {f})...")
        cmd_still = remotion_cmd + [
            "still",
            str(entry_point),
            comp_name,
            str(beat_output),
            f"--frame={f}",
            f"--props={json_props(proyecto_path)}",
            "--log=error",
        ]
        try:
            subprocess.run(cmd_still, cwd=studio_dir, check=True)
            if beat_output.exists():
                generados.append(beat_output)
                print(f"  ✅ Beat {idx} (frame {f}): {beat_output}")
        except subprocess.CalledProcessError as e:
            print(f"  ⚠️ Error capturando frame {f}: {e}")

    return generados


def json_props(proyecto_path: Path) -> str:
    timeline_file = proyecto_path / "timeline.json"
    if timeline_file.exists():
        return f'{{"timelinePath":"{timeline_file}"}}'
    return "{}"


def main():
    parser = argparse.ArgumentParser(description="Previsualizar fotogramas clave de un proyecto Remotion.")
    parser.add_argument("--proyecto", "-p", required=True, help="Ruta de la carpeta del proyecto")
    parser.add_argument("--frames", "-f", nargs="*", type=int, default=[30, 90, 180], help="Fotogramas a capturar")

    args = parser.parse_args()
    archivos = previsualizar_proyecto(Path(args.proyecto), args.frames)

    print("\n🎉 Previsualización terminada. Fotogramas generados:")
    for a in archivos:
        print(f"  - file://{a}")


if __name__ == "__main__":
    main()
