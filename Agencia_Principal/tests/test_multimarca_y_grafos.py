"""Pruebas para descubrimiento dinámico multimarca, separación público/privado y bootstrap de grafos."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

RAIZ_AGENCIA = Path(__file__).resolve().parents[1]
RAIZ_REPO = RAIZ_AGENCIA.parent
sys.path.insert(0, str(RAIZ_AGENCIA / "scripts"))

import agencia_mcp
import grafos
import marcas


class MultimarcaYGrafosTests(unittest.TestCase):
    def test_marcas_descubre_dinamicamente_e_ignora_plantillas(self):
        with tempfile.TemporaryDirectory() as tmp:
            ag = Path(tmp) / "Agencia_Principal"
            plantilla = ag / "contexts" / "brands" / "_plantilla_marca"
            plantilla.mkdir(parents=True)
            (plantilla / "voz_y_tono.md").write_text("# <Nombre de la Marca> (`<slug-marca>`)\n", encoding="utf-8")
            (plantilla / "identidad_visual.md").write_text("# ID <slug-marca>\n", encoding="utf-8")
            (plantilla / "ejemplos_dorados.md").write_text("# Ejemplos <Nombre de la Marca>\n", encoding="utf-8")
            (plantilla / "registro_fuentes_y_estado.md").write_text("# Registro `<slug-marca>` `propio` | `cliente`\n", encoding="utf-8")

            self.assertEqual(marcas.listar_marcas(ag, Path(tmp)), [])

            creada = marcas.crear_marca("marca-demo", nombre="Marca Demo", tipo="cliente", raiz_agencia=ag)
            self.assertTrue((creada / "voz_y_tono.md").is_file())
            self.assertTrue((creada / "registro_fuentes_y_estado.md").is_file())
            self.assertIn("`cliente`", (creada / "registro_fuentes_y_estado.md").read_text(encoding="utf-8"))

            encontradas = marcas.listar_marcas(ag, Path(tmp))
            self.assertEqual([m["slug"] for m in encontradas], ["marca-demo"])
            self.assertTrue(encontradas[0]["tiene_registro_fuentes"])

    def test_marcas_rechaza_slug_invalido_o_plantilla(self):
        with tempfile.TemporaryDirectory() as tmp:
            ag = Path(tmp) / "Agencia_Principal"
            for malo in ("_plantilla_marca", "../escape", "Mayusculas", ""):
                with self.assertRaises(ValueError):
                    marcas.crear_marca(malo, raiz_agencia=ag)

    def test_gitignore_separa_publico_de_privado_y_grafos(self):
        ignorados = [
            ".codegraph/codegraph.db",
            "graphify-out/graph.json",
            "Agencia_Principal/contexts/brands/marca-privada-x/voz_y_tono.md",
            "video-studio-2d/shared-art/privado/estilo.tsx",
            "video-studio-3d/shared-art-3d/privado/estilo3d.tsx",
            "studio-shared/estilos-privados/mi-estilo.md",
        ]
        for ruta in ignorados:
            res = subprocess.run(
                ["git", "check-ignore", "-q", ruta],
                cwd=str(RAIZ_REPO),
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, f"Debió ignorarse en Git: {ruta}")

        publicos = [
            "Agencia_Principal/contexts/brands/README.md",
            "Agencia_Principal/contexts/brands/_plantilla_marca/voz_y_tono.md",
        ]
        for ruta in publicos:
            res = subprocess.run(
                ["git", "check-ignore", "-q", ruta],
                cwd=str(RAIZ_REPO),
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res.returncode, 0, f"NO debió ignorarse en Git: {ruta}")

    def test_grafos_estado_no_modifica_directorio_vacio(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            est = grafos.estado_grafos(repo)
            self.assertFalse(est["codegraph"]["inicializado"])
            self.assertFalse(est["graphify"]["inicializado"])
            self.assertFalse((repo / ".codegraph").exists())
            self.assertFalse((repo / "graphify-out").exists())

    def test_mcp_expone_herramientas_marcas_y_grafos(self):
        nombres = {tool["name"] for tool in agencia_mcp.TOOLS_DEFINITIONS}
        self.assertIn("agencia_marcas", nombres)
        self.assertIn("agencia_grafos", nombres)

    def test_mcp_agencia_marcas_listar_crear_y_error_sin_slug(self):
        with tempfile.TemporaryDirectory() as tmp:
            ag = Path(tmp) / "Agencia_Principal"
            plantilla = ag / "contexts" / "brands" / "_plantilla_marca"
            plantilla.mkdir(parents=True)
            (plantilla / "voz_y_tono.md").write_text("# <Nombre de la Marca> (`<slug-marca>`)\n", encoding="utf-8")
            (plantilla / "registro_fuentes_y_estado.md").write_text(
                "# Registro `<slug-marca>` `propio` | `cliente`\n", encoding="utf-8"
            )

            with patch.object(agencia_mcp, "RAIZ", ag):
                salida_vacia, err_vacia = agencia_mcp.ejecutar_herramienta("agencia_marcas", {"accion": "listar"})
                self.assertFalse(err_vacia)
                self.assertEqual(json.loads(salida_vacia), {"marcas": []})

                salida_err, is_err = agencia_mcp.ejecutar_herramienta("agencia_marcas", {"accion": "crear"})
                self.assertTrue(is_err)
                self.assertIn("slug es obligatorio", salida_err)

                salida_crear, err_crear = agencia_mcp.ejecutar_herramienta(
                    "agencia_marcas",
                    {"accion": "crear", "slug": "marca-mcp", "nombre": "Marca MCP", "tipo": "cliente"},
                )
                self.assertFalse(err_crear)
                datos_crear = json.loads(salida_crear)
                self.assertEqual(datos_crear["creada"], "marca-mcp")
                self.assertTrue(Path(datos_crear["ruta"]).is_dir())

                salida_lista, err_lista = agencia_mcp.ejecutar_herramienta("agencia_marcas", {})
                self.assertFalse(err_lista)
                datos_lista = json.loads(salida_lista)
                self.assertEqual([m["slug"] for m in datos_lista["marcas"]], ["marca-mcp"])

    def test_mcp_agencia_grafos_estado_no_modifica_disco(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            ag = repo / "Agencia_Principal"
            ag.mkdir(parents=True)

            with patch.object(agencia_mcp, "RAIZ", ag):
                salida, is_err = agencia_mcp.ejecutar_herramienta("agencia_grafos", {"modo": "estado"})
                self.assertFalse(is_err)
                datos = json.loads(salida)
                self.assertEqual(datos["raiz_repo"], str(repo))
                self.assertFalse(datos["codegraph"]["inicializado"])
                self.assertFalse(datos["graphify"]["inicializado"])
                self.assertFalse((repo / ".codegraph").exists())
                self.assertFalse((repo / "graphify-out").exists())


if __name__ == "__main__":
    unittest.main()
