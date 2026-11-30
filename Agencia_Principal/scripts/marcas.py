#!/usr/bin/env python3
"""Descubrimiento dinámico y creación segura de carpetas aisladas por marca o empresa."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

RAIZ_AGENCIA = Path(__file__).resolve().parents[1]
RAIZ_REPO = RAIZ_AGENCIA.parent
PLANTILLA_DIR = RAIZ_AGENCIA / "contexts" / "brands" / "_plantilla_marca"
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,79}$")


def validar_slug_marca(slug: str) -> str:
    """Valida que el slug de marca sea seguro y sin path traversal."""
    if not isinstance(slug, str) or not SLUG_RE.fullmatch(slug) or slug.startswith(("_", ".")):
        raise ValueError(
            "Slug de marca inválido: usa 1 a 80 caracteres en minúsculas (a-z, 0-9, -, _) sin prefijo '_' o '.'."
        )
    return slug


def listar_marcas(raiz_agencia: Path = RAIZ_AGENCIA, raiz_repo: Path | None = None) -> list[dict]:
    """Descubre dinámicamente todas las marcas reales registradas en contexts/brands/."""
    brands_dir = raiz_agencia / "contexts" / "brands"
    repo = raiz_repo or raiz_agencia.parent
    if not brands_dir.exists():
        return []

    resultado: list[dict] = []
    for entry in sorted(brands_dir.iterdir(), key=lambda p: p.name):
        if not entry.is_dir() or entry.is_symlink() or entry.name.startswith((".", "_")):
            continue
        slug = entry.name
        fuentes = sorted(p.name for p in entry.glob("fuentes*.md") if p.is_file())
        auditorias_dir = entry / "auditorias"
        auditorias = sorted(p.name for p in auditorias_dir.glob("*.md") if p.is_file()) if auditorias_dir.is_dir() else []
        proyectos_2d = (
            len([p for p in (repo / "video-studio-2d" / "projects" / slug).glob("*/*") if p.is_dir()])
            if (repo / "video-studio-2d" / "projects" / slug).is_dir()
            else 0
        )
        proyectos_3d = (
            len([p for p in (repo / "video-studio-3d" / "projects" / slug).glob("*/*") if p.is_dir()])
            if (repo / "video-studio-3d" / "projects" / slug).is_dir()
            else 0
        )
        resultado.append(
            {
                "slug": slug,
                "ruta": str(entry.relative_to(raiz_agencia)),
                "tiene_voz_y_tono": (entry / "voz_y_tono.md").is_file(),
                "tiene_identidad_visual": (entry / "identidad_visual.md").is_file(),
                "tiene_registro_fuentes": (entry / "registro_fuentes_y_estado.md").is_file(),
                "archivos_fuentes": fuentes,
                "auditorias_count": len(auditorias),
                "proyectos_2d": proyectos_2d,
                "proyectos_3d": proyectos_3d,
            }
        )
    return resultado


def crear_marca(
    slug: str,
    nombre: str = "",
    tipo: str = "propio",
    raiz_agencia: Path = RAIZ_AGENCIA,
) -> Path:
    """Crea la carpeta aislada de una marca desde _plantilla_marca sin sobrescribir existentes."""
    slug_limpio = validar_slug_marca(slug)
    nombre_visible = (nombre or slug_limpio).strip()
    tipo_limpio = tipo if tipo in ("propio", "cliente") else "propio"

    brands_dir = raiz_agencia / "contexts" / "brands"
    brands_dir.mkdir(parents=True, exist_ok=True)
    destino = brands_dir / slug_limpio
    plantilla = brands_dir / "_plantilla_marca"

    creada = not destino.exists()
    destino.mkdir(parents=True, exist_ok=True)

    reemplazos = {
        "<Nombre de la Marca>": nombre_visible,
        "<slug-marca>": slug_limpio,
        "`propio` | `cliente`": f"`{tipo_limpio}`",
    }

    if plantilla.is_dir():
        for src in plantilla.iterdir():
            if src.is_file():
                target = destino / src.name
                if not target.exists():
                    texto = src.read_text(encoding="utf-8")
                    for viejo, nuevo in reemplazos.items():
                        texto = texto.replace(viejo, nuevo)
                    target.write_text(texto, encoding="utf-8")
    else:
        for archivo in ("voz_y_tono.md", "identidad_visual.md", "ejemplos_dorados.md", "registro_fuentes_y_estado.md"):
            target = destino / archivo
            if not target.exists():
                target.write_text(f"# {archivo} — {nombre_visible} (`{slug_limpio}`)\n", encoding="utf-8")

    for sub in ("auditorias", "activos"):
        subdir = destino / sub
        subdir.mkdir(parents=True, exist_ok=True)
        gitkeep = subdir / ".gitkeep"
        if not any(subdir.iterdir()):
            gitkeep.write_text("", encoding="utf-8")

    if not creada:
        # Asegura archivos mínimos faltantes sin tocar lo existente
        pass
    return destino


def main() -> int:
    parser = argparse.ArgumentParser(description="Lista o crea carpetas aisladas por marca/canal/empresa.")
    subparsers = parser.add_subparsers(dest="accion", required=True)

    p_listar = subparsers.add_parser("listar", help="Descubre dinámicamente las marcas existentes en contexts/brands/.")
    p_listar.add_argument("--json", action="store_true", help="Emite salida estructurada en JSON.")

    p_crear = subparsers.add_parser("crear", help="Crea una nueva carpeta de marca aislada desde _plantilla_marca.")
    p_crear.add_argument("slug", help="Identificador único en minúsculas (ej. mi-canal, empresa-x).")
    p_crear.add_argument("--nombre", default="", help="Nombre legible de la marca o empresa.")
    p_crear.add_argument("--tipo", choices=["propio", "cliente"], default="propio", help="Tipo de propiedad.")

    args = parser.parse_args()
    if args.accion == "listar":
        marcas = listar_marcas()
        if args.json:
            print(json.dumps({"marcas": marcas}, ensure_ascii=False, indent=2))
            return 0
        if not marcas:
            print("[i] No hay marcas configuradas aún en Agencia_Principal/contexts/brands/.")
            print("    Crea la primera con: python3 Agencia_Principal/scripts/agencia.py marcas crear <slug> --nombre \"<Nombre>\"")
            return 0
        print("=== MARCAS / CANALES REGISTRADOS LOCALMENTE ===")
        for m in marcas:
            print(
                f"  - {m['slug']} | fuentes={len(m['archivos_fuentes'])} | "
                f"registro={'✓' if m['tiene_registro_fuentes'] else '○'} | "
                f"auditorias={m['auditorias_count']} | videos_2d={m['proyectos_2d']} | videos_3d={m['proyectos_3d']}"
            )
        return 0

    try:
        ruta = crear_marca(args.slug, nombre=args.nombre, tipo=args.tipo)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"[✓] Carpeta de marca lista (aislada e ignorada en Git): {ruta}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
