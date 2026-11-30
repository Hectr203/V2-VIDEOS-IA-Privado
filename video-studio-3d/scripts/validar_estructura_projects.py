#!/usr/bin/env python3
"""
Validador de estructura para video-studio/projects.

Garantiza que:
1. NINGÚN proyecto, archivo de video (.mp4, .mov, etc.) o enlace simbólico se guarde
   en la raíz de 'video-studio/projects/'.
2. Todo proyecto resida estrictamente dentro de:
   - 'projects/<DD de mes de YYYY>/<slug>/' o 'projects/<YYYY-MM-DD>/<slug>/'
   - 'projects/<canal>/<YYYY-MM-DD>/<slug>/' o 'projects/<canal>/<DD de mes de YYYY>/<slug>/'
3. La raíz de projects/ solo contenga carpetas de fecha válidas, carpetas de canal/marca
   (SLUG_PATTERN) y metadatos del sistema permitidos en PERMITTED_ROOT_FILES.
"""

import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECTS_DIR = HERE.parent / "projects"

# Excepciones administrativas permitidas en la raíz de projects/ y subdirectorios de canal/fecha
PERMITTED_ROOT_FILES = {
    ".gitkeep",
    ".gitignore",
    "tsconfig.json",
    "render_jobs",
    ".DS_Store",
}

# Patrón para validar carpetas con formato: "25 de octubre de 2026" o "2026-11-25"
FECHA_DIR_PATTERN = re.compile(
    r"^(?:\d{1,2} de (?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre) de \d{4}|\d{4}-\d{2}-\d{2})$",
    re.IGNORECASE,
)

SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _validar_carpeta_fecha(fecha_dir: Path, etiqueta_relativa: str, errores: list[str]) -> None:
    """Valida que dentro de una carpeta de fecha únicamente existan carpetas <slug> válidas o PERMITTED_ROOT_FILES."""
    for subitem in fecha_dir.iterdir():
        if subitem.name in PERMITTED_ROOT_FILES:
            continue

        if subitem.is_symlink():
            errores.append(
                f"Enlace simbólico en '{etiqueta_relativa}/{subitem.name}'. Use carpetas reales."
            )
            continue

        if subitem.is_file():
            errores.append(
                f"Archivo suelto en '{etiqueta_relativa}/{subitem.name}'. Solo se permiten carpetas de proyecto."
            )
            continue

        if not SLUG_PATTERN.match(subitem.name):
            errores.append(
                f"Slug de proyecto inválido: '{etiqueta_relativa}/{subitem.name}'. Use minúsculas y guiones."
            )


def validar_estructura(auto_reparar: bool = False) -> bool:
    if not PROJECTS_DIR.exists():
        print(f"[ERROR] El directorio {PROJECTS_DIR} no existe.", file=sys.stderr)
        return False

    errores: list[str] = []
    elementos_raiz = list(PROJECTS_DIR.iterdir())

    for item in elementos_raiz:
        nombre = item.name

        # Permitir archivos y carpetas del sistema
        if nombre in PERMITTED_ROOT_FILES:
            continue

        # Prohibir cualquier enlace simbólico en la raíz de projects/
        if item.is_symlink():
            errores.append(
                f"Enlace simbólico no permitido en la raíz de projects: '{nombre}' -> '{os.readlink(item)}'. "
                f"Elimínelo. Los proyectos deben residir únicamente en su carpeta fechada."
            )
            if auto_reparar:
                item.unlink()
                print(f"[REPARADO] Enlace simbólico eliminado: {nombre}")
            continue

        # Prohibir archivos sueltos (videos, scripts, json, etc.) en la raíz
        if item.is_file():
            errores.append(
                f"Archivo no permitido en la raíz de projects: '{nombre}'. "
                f"Todo archivo debe pertenecer a una producción dentro de una carpeta de fecha."
            )
            continue

        # Es un directorio: puede ser una carpeta de fecha válida o una carpeta de canal/marca (SLUG_PATTERN)
        if FECHA_DIR_PATTERN.match(nombre):
            _validar_carpeta_fecha(item, nombre, errores)
            continue

        if SLUG_PATTERN.match(nombre):
            for subitem in item.iterdir():
                if subitem.name in PERMITTED_ROOT_FILES:
                    continue

                if subitem.is_symlink():
                    errores.append(
                        f"Enlace simbólico en canal '{nombre}/{subitem.name}'. Use carpetas reales."
                    )
                    continue

                if subitem.is_file():
                    errores.append(
                        f"Archivo no permitido en canal '{nombre}': '{nombre}/{subitem.name}'. "
                        f"Solo se permiten archivos permitidos o subcarpetas de fecha válidas."
                    )
                    continue

                if not FECHA_DIR_PATTERN.match(subitem.name):
                    errores.append(
                        f"Subcarpeta en canal '{nombre}' no cumple el formato de fecha: '{nombre}/{subitem.name}'. "
                        f"Formato requerido: 'YYYY-MM-DD' o '<DD de mes de YYYY>'."
                    )
                    continue

                _validar_carpeta_fecha(subitem, f"{nombre}/{subitem.name}", errores)
            continue

        errores.append(
            f"Directorio en la raíz no cumple el formato de fecha ni de canal/marca válido: '{nombre}'. "
            f"Formato requerido: '<YYYY-MM-DD>', '<DD de mes de YYYY>' o '<canal-slug>'."
        )

    if errores:
        print("\n" + "=" * 70, file=sys.stderr)
        print(f"❌ FALLO DE VALIDACIÓN DE ESTRUCTURA EN {HERE.parent.name}/projects/", file=sys.stderr)
        print("=" * 70, file=sys.stderr)
        for err in errores:
            print(f"  • {err}", file=sys.stderr)
        print("=" * 70 + "\n", file=sys.stderr)
        return False

    print(
        f"[OK] Estructura válida en {HERE.parent.name}/{PROJECTS_DIR.name}/: "
        f"Todos los proyectos están organizados por fecha o canal/fecha."
    )
    return True


if __name__ == "__main__":
    reparar = "--fix" in sys.argv
    exito = validar_estructura(auto_reparar=reparar)
    sys.exit(0 if exito else 1)
