#!/usr/bin/env python3
"""
Guardia pre-commit de privacidad y separación público/privado.

Audita archivos añadidos/copiados/modificados/renombrados (ACMR) en el índice de Git
y sus líneas añadidas en el diff para impedir la filtración de:
- Índices locales (.codegraph/, graphify-out/)
- Contextos privados de marcas, clientes, campañas, ideas o estilos
- Carpetas privadas (/privado/, skills/privado-*)
- Archivos sensibles (.env, *.env excepto .env.example, *.key, *.enc, *.pem)
- Claves API literales y rutas personales de directorios home
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

REPO_ROOT = Path(__file__).resolve().parent.parent

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("clave sk_", re.compile(r"sk_[A-Za-z0-9]{20,}")),
    ("clave sk-", re.compile(r"sk-[A-Za-z0-9]{20,}")),
    ("clave Google AIza", re.compile(r"AIza[0-9A-Za-z_-]{35}")),
    ("token GitHub ghp_", re.compile(r"ghp_[0-9A-Za-z]{30,}")),
]

# Construcción segura de regex para rutas personales e identificadores de marca sin literales directos
HOME_PATH_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"/" + r"home/[a-zA-Z0-9._-]+/"),
    re.compile(r"/" + r"Users/[a-zA-Z0-9._-]+/"),
]

PERSONAL_BRAND_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("componente privado heredado", re.compile(r"Brand" + r"UnDatoMasCard")),
    ("marca personal Un Dato Más", re.compile(r"Un Dato M[" + r"aá]s")),
    ("marca personal Más Que Contar", re.compile(r"M[" + r"aá]s Que Contar")),
]

HOME_PATH_EXCLUDED_FILES = {
    "scripts/verificar_fugas_privacidad.py",
    "tests/test_fugas_privacidad.py",
}

PRE_COMMIT_HOOK_CONTENT = """#!/usr/bin/env bash
# Git pre-commit hook: Valida estructura de projects/ (2D/3D) y audita fugas de privacidad

REPO_ROOT="$(git rev-parse --show-toplevel)"

for STUDIO in video-studio-2d video-studio-3d; do
  VALIDATOR="$REPO_ROOT/$STUDIO/scripts/validar_estructura_projects.py"
  if [ -f "$VALIDATOR" ]; then
    python3 "$VALIDATOR"
    STATUS=$?
    if [ $STATUS -ne 0 ]; then
      echo "❌ Commit abortado: la estructura de $STUDIO/projects/ viola las reglas de organización." >&2
      exit 1
    fi
  fi
done

python3 "$REPO_ROOT/scripts/verificar_fugas_privacidad.py" --staged
STATUS=$?
if [ $STATUS -ne 0 ]; then
  echo "❌ Commit abortado: se detectaron rutas o contenidos privados prohibidos." >&2
  exit 1
fi

exit 0
"""


def _normalizar_ruta(ruta: str) -> str:
    norm = ruta.replace("\\", "/").strip()
    while norm.startswith("./"):
        norm = norm[2:]
    return norm.lstrip("/")


def _verificar_ruta_prohibida(ruta: str) -> str | None:
    norm = _normalizar_ruta(ruta)
    if not norm:
        return None

    parts = list(PurePosixPath(norm).parts)
    if not parts:
        return None

    if any(p in {".codegraph", "graphify-out"} for p in parts):
        return f"Ruta prohibida (índice/grafo local): '{norm}'"

    if len(parts) >= 4 and parts[:3] == ["Agencia_Principal", "contexts", "brands"]:
        if parts[3] not in {"README.md", "_plantilla_marca"}:
            return f"Ruta prohibida (marca privada en contexts/brands): '{norm}'"

    if len(parts) >= 4 and parts[:3] == ["Agencia_Principal", "contexts", "clients"]:
        if parts[3] != "README.md":
            return f"Ruta prohibida (cliente privado en contexts/clients): '{norm}'"

    if len(parts) >= 4 and parts[:3] == ["Agencia_Principal", "contexts", "campaigns"]:
        if parts[3] != "README.md":
            return f"Ruta prohibida (campaña privada en contexts/campaigns): '{norm}'"

    if len(parts) >= 2 and parts[:2] == ["studio-shared", "estilos-privados"]:
        return f"Ruta prohibida (estilos privados): '{norm}'"

    if len(parts) >= 4 and parts[:3] == ["studio-shared", "assets", "brand-private"]:
        if parts[3] != "README.md":
            return f"Ruta prohibida (assets de marca privada): '{norm}'"

    if len(parts) >= 3 and parts[:2] == ["studio-shared", "mis-ideas"]:
        if parts[2] not in {"README.md", ".gitkeep"}:
            return f"Ruta prohibida (notas privadas en mis-ideas): '{norm}'"

    if len(parts) >= 3 and parts[:2] == ["studio-shared", "mis-temas"]:
        if parts[2] not in {"README.md", ".gitkeep"}:
            return f"Ruta prohibida (notas privadas en mis-temas): '{norm}'"

    if "privado" in parts:
        return f"Ruta prohibida (segmento '/privado/'): '{norm}'"

    if any(parts[i] == "skills" and parts[i + 1].startswith("privado-") for i in range(len(parts) - 1)):
        return f"Ruta prohibida (skill privado 'skills/privado-*'): '{norm}'"

    filename = parts[-1]
    if (
        filename == ".env"
        or (filename.startswith(".env.") and filename != ".env.example")
        or filename.endswith((".env", ".key", ".enc", ".pem"))
    ):
        return f"Archivo sensible prohibido ('{filename}'): '{norm}'"

    return None


def _es_linea_ejemplo_o_placeholder(linea: str) -> bool:
    return "EXAMPLE" in linea or "placeholder" in linea.lower()


def auditar_rutas_y_contenido(
    archivos_acmr: list[str],
    diff_por_archivo: dict[str, str],
) -> list[str]:
    """
    Audita rutas añadidas/modificadas (ACMR) y líneas añadidas en diffs.

    Retorna una lista de mensajes de error; lista vacía si todo es seguro.
    """
    errores: list[str] = []

    for ruta in archivos_acmr:
        motivo = _verificar_ruta_prohibida(ruta)
        if motivo:
            errores.append(motivo)

    for ruta, diff_text in diff_por_archivo.items():
        norm = _normalizar_ruta(ruta)
        verificar_home = norm not in HOME_PATH_EXCLUDED_FILES

        for raw_line in diff_text.splitlines():
            if not raw_line.startswith("+") or raw_line.startswith("+++"):
                continue

            added_line = raw_line[1:]

            if not _es_linea_ejemplo_o_placeholder(added_line):
                for label, pattern in SECRET_PATTERNS:
                    if pattern.search(added_line):
                        errores.append(
                            f"Posible secreto literal ({label}) detectado en '{norm}'"
                        )

            if verificar_home:
                for home_pattern in HOME_PATH_PATTERNS:
                    if home_pattern.search(added_line):
                        errores.append(
                            f"Ruta personal de usuario detectada en '{norm}'"
                        )
                        break

                if not _es_linea_ejemplo_o_placeholder(added_line):
                    for label, brand_pattern in PERSONAL_BRAND_PATTERNS:
                        if brand_pattern.search(added_line):
                            errores.append(
                                f"Identificador privado ({label}) detectado en '{norm}'"
                            )
                            break

    return errores


def _obtener_staged_acmr(repo_root: Path) -> list[str]:
    proc = subprocess.run(
        [
            "git",
            "-c",
            "core.quotepath=false",
            "diff",
            "--cached",
            "--name-only",
            "-z",
            "--diff-filter=ACMR",
        ],
        cwd=repo_root,
        capture_output=True,
        check=True,
    )
    raw = proc.stdout.decode("utf-8", errors="replace")
    return [entry for entry in raw.split("\0") if entry]


def _obtener_diff_staged_por_archivo(repo_root: Path) -> dict[str, str]:
    proc = subprocess.run(
        [
            "git",
            "-c",
            "core.quotepath=false",
            "diff",
            "--cached",
            "-U0",
            "--diff-filter=ACMR",
            "--no-color",
        ],
        cwd=repo_root,
        capture_output=True,
        check=True,
    )
    diff_text = proc.stdout.decode("utf-8", errors="replace")
    lines_by_file: dict[str, list[str]] = {}
    current_file: str | None = None
    in_hunk = False

    for line in diff_text.splitlines():
        if line.startswith("diff --git "):
            current_file = None
            in_hunk = False
            continue
        if not in_hunk and line.startswith("+++ b/"):
            current_file = line[6:]
            lines_by_file.setdefault(current_file, [])
            continue
        if line.startswith("@@ "):
            in_hunk = True
            continue
        if in_hunk and current_file is not None and line.startswith("+"):
            lines_by_file[current_file].append(line)

    return {path: "\n".join(lines) for path, lines in lines_by_file.items() if lines}


def instalar_hook(repo_root: Path) -> int:
    hooks_dir = repo_root / ".git" / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    hook_path = hooks_dir / "pre-commit"
    hook_path.write_text(PRE_COMMIT_HOOK_CONTENT, encoding="utf-8")
    os.chmod(hook_path, 0o755)
    print(f"[OK] Hook pre-commit instalado en {hook_path} (chmod 0755).")
    return 0


def ejecutar_auditoria_staged(repo_root: Path) -> int:
    archivos_acmr = _obtener_staged_acmr(repo_root)
    if not archivos_acmr:
        print("[OK] Sin archivos en staging (ACMR) para auditar.")
        return 0

    diff_por_archivo = _obtener_diff_staged_por_archivo(repo_root)
    errores = auditar_rutas_y_contenido(archivos_acmr, diff_por_archivo)

    if errores:
        print("\n" + "=" * 70, file=sys.stderr)
        print("❌ FUGA DE PRIVACIDAD O ARCHIVO PROHIBIDO DETECTADO EN STAGING", file=sys.stderr)
        print("=" * 70, file=sys.stderr)
        for err in errores:
            print(f"  • {err}", file=sys.stderr)
        print("=" * 70 + "\n", file=sys.stderr)
        return 1

    print(
        f"[OK] Auditoría de privacidad aprobada ({len(archivos_acmr)} archivo(s) ACMR en staging)."
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audita archivos en staging para evitar fugas de privacidad, secretos y rutas personales."
    )
    parser.add_argument(
        "--staged",
        action="store_true",
        help="Audita los archivos añadidos/modificados en staging (comportamiento por defecto).",
    )
    parser.add_argument(
        "--instalar-hook",
        action="store_true",
        help="Instala el hook .git/hooks/pre-commit con permisos ejecutables (0755).",
    )
    args = parser.parse_args(argv)

    if args.instalar_hook:
        return instalar_hook(REPO_ROOT)

    return ejecutar_auditoria_staged(REPO_ROOT)


if __name__ == "__main__":
    sys.exit(main())
