#!/usr/bin/env python3
"""Build a compact reusable-asset index from Graphify/CodeGraph plus asset metadata."""
from __future__ import annotations

import argparse
import json
import os
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENCY = ROOT / "Agencia_Principal"
GRAPHIFY = ROOT / "graphify-out" / "graph.json"
OUT_JSON = AGENCY / "catalogos" / "activos-reutilizables.json"
OUT_MD = AGENCY / "catalogos" / "activos-reutilizables.md"
ASSET_EXTS = {".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".json", ".ttf", ".otf", ".woff", ".woff2", ".mp3", ".wav", ".mp4", ".webm", ".glb", ".gltf"}
CODE_EXTS = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".py", ".css", ".json"}
SKIP_DIRS = {".git", ".codegraph", "graphify-out", "node_modules", "dist", "build", "renders", "previews", "projects", "proyectos-test", "privado", "__pycache__"}
REUSABLE_DIRS = {"assets", "asset", "shared", "shared-art", "shared-art-3d", "shared-art-hybrid", "illustrated-2d", "cartoon", "dynamism", "icons", "iconos", "stickers", "sticker", "fonts", "fuentes", "props", "personajes", "hand-gestures", "boots", "effects", "sfx", "music", "fuentes-svg"}


def category(path: str) -> str:
    low = path.lower()
    if any(s in low for s in ("sticker", "stickers")): return "Stickers"
    if any(s in low for s in ("icon", "ícono", "icono")): return "Iconos"
    if any(s in low for s in ("font", "fuente")): return "Fuentes"
    if any(s in low for s in ("boot", "bota", "shoe")): return "Calzado"
    if any(s in low for s in ("hand", "mano", "gesture")): return "Gestos"
    if any(s in low for s in ("sfx", "sound", "audio", "music")): return "Audio"
    if any(s in low for s in ("prop", "object", "objeto")): return "Props"
    if "effect" in low or "dynamism" in low: return "Efectos y movimiento"
    if any(s in low for s in ("personaje", "mascot", "lumi")): return "Personajes"
    if path.lower().endswith((".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif")): return "Gráficos"
    return "Componentes y módulos"


def svg_description(path: Path) -> str:
    try:
        root = ET.parse(path).getroot()
        vals = []
        for name in ("title", "desc"):
            node = root.find(f"{{*}}{name}")
            if node is not None and node.text and node.text.strip(): vals.append(node.text.strip())
        return " — ".join(vals)
    except (ET.ParseError, OSError):
        return ""


def graph_assets() -> dict[str, dict]:
    if not GRAPHIFY.is_file():
        raise SystemExit("Falta graphify-out/graph.json; sincroniza primero: python3 Agencia_Principal/scripts/agencia.py grafos")
    data = json.loads(GRAPHIFY.read_text(encoding="utf-8"))
    result: dict[str, dict] = {}
    for node in data.get("nodes", []):
        rel = node.get("source_file")
        if not rel or Path(rel).suffix.lower() not in CODE_EXTS: continue
        parts = set(Path(rel).parts)
        if not parts.intersection(REUSABLE_DIRS) and not any(x in rel.lower() for x in ("shared-art", "studio-shared/assets")): continue
        row = result.setdefault(rel, {"path": rel, "kind": "code", "category": category(rel), "symbols": [], "communities": set()})
        label = node.get("label")
        if label and label not in row["symbols"]: row["symbols"].append(label)
        if node.get("community_name"): row["communities"].add(node["community_name"])
    return result


def filesystem_assets() -> dict[str, dict]:
    found: dict[str, dict] = {}
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        bp = Path(base)
        if not any(part.lower() in REUSABLE_DIRS or "shared-art" in part.lower() for part in bp.relative_to(ROOT).parts):
            continue
        for name in files:
            p = bp / name
            if p.suffix.lower() not in ASSET_EXTS: continue
            rel = p.relative_to(ROOT).as_posix()
            found[rel] = {"path": rel, "kind": "asset", "category": category(rel), "description": svg_description(p) if p.suffix.lower() == ".svg" else ""}
    return found


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--generar", action="store_true", help="Genera JSON y catálogo Markdown desde los grafos actuales.")
    parser.add_argument("--buscar", help="Busca por tema, nombre, etiqueta o símbolo en el catálogo generado.")
    parser.add_argument("--categoria", help="Limita la búsqueda a una categoría del catálogo.")
    parser.add_argument("--limite", type=int, default=30, help="Máximo de resultados de búsqueda (1–200).")
    args = parser.parse_args()
    if args.buscar:
        if not OUT_JSON.is_file(): raise SystemExit("Falta el catálogo; regénéralo con --generar.")
        if not 1 <= args.limite <= 200: parser.error("--limite debe estar entre 1 y 200")
        terms = [t.lower() for t in args.buscar.split()]
        data = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        matches = []
        for item in data["resources"]:
            if args.categoria and item["category"].casefold() != args.categoria.casefold(): continue
            haystack = " ".join([item["path"], item.get("description", ""), *item.get("symbols", []), *item.get("communities", [])]).casefold()
            score = sum(4 if term in Path(item["path"]).stem.casefold() else 1 for term in terms if term in haystack)
            if score: matches.append((score, item))
        matches.sort(key=lambda pair: (-pair[0], pair[1]["path"].casefold()))
        print(json.dumps({"query": args.buscar, "total": len(matches), "results": [item for _, item in matches[:args.limite]]}, ensure_ascii=False, indent=2))
        return 0
    if not args.generar: parser.error("Usa --generar o --buscar <concepto>")
    entries = graph_assets()
    entries.update(filesystem_assets())
    resources = sorted(entries.values(), key=lambda x: (x["category"], x["path"].lower()))
    for row in resources:
        if isinstance(row.get("symbols"), list): row["symbols"] = sorted(row["symbols"])
        if isinstance(row.get("communities"), set): row["communities"] = sorted(row["communities"])
    catalog = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sources": {"codegraph": ".codegraph/codegraph.db", "graphify": "graphify-out/graph.json"},
        "resource_count": len(resources),
        "resources": resources,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    grouped: dict[str, list[dict]] = defaultdict(list)
    for item in resources: grouped[item["category"]].append(item)
    lines = ["# Catálogo dinámico de recursos reutilizables", "", f"Generado: {catalog['generated_at']} · {len(resources)} recursos.", "", "Fuente estructural: CodeGraph + Graphify. El JSON contiene el inventario completo; para buscar sin cargarlo entero ejecuta `python3 Agencia_Principal/scripts/catalogo_activos.py --buscar \"<tema o recurso>\"`. Inspecciona la vista o fuente original solo después de elegir una ruta.", "", "## Inventario", ""]
    for name, items in sorted(grouped.items()):
        lines += [f"### {name} ({len(items)})", ""]
        for item in items[:12]:
            label = item.get("description") or ", ".join(item.get("symbols", [])[:6]) or Path(item["path"]).stem.replace("-", " ").replace("_", " ")
            community = f" · grupo Graphify: {', '.join(item.get('communities', [])[:2])}" if item.get("communities") else ""
            lines.append(f"- `{item['path']}` — {label}{community}")
        if len(items) > 12: lines.append(f"- … {len(items) - 12} recursos más en el índice JSON consultable.")
        lines.append("")
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"Catálogo generado: {len(resources)} recursos → {OUT_JSON.relative_to(ROOT)} y {OUT_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
