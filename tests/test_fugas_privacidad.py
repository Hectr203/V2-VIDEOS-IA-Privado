import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.verificar_fugas_privacidad import (
    _obtener_staged_acmr,
    auditar_rutas_y_contenido,
)


def _cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestFugasPrivacidad(unittest.TestCase):
    def test_bloquea_rutas_prohibidas(self):
        rutas_prohibidas = [
            ".codegraph/codegraph.db",
            "subcarpeta/.codegraph/index.sqlite",
            "graphify-out/graph.json",
            "Agencia_Principal/contexts/brands/mi-marca/voz_y_tono.md",
            "Agencia_Principal/contexts/clients/cliente-x/brief.md",
            "Agencia_Principal/contexts/campaigns/q4/plan.md",
            "studio-shared/estilos-privados/mi-estilo.json",
            "studio-shared/assets/brand-private/logo.png",
            "studio-shared/mis-ideas/idea-secreta.md",
            "studio-shared/mis-temas/tema-privado.md",
            "video-studio-2d/shared-art/privado/logo.tsx",
            ".agents/skills/privado-mi-skill/SKILL.md",
            ".env",
            "backend/prod.env",
            "certs/server.key",
            "secrets/vault.enc",
            "certs/cert.pem",
        ]
        for ruta in rutas_prohibidas:
            with self.subTest(ruta=ruta):
                errores = auditar_rutas_y_contenido([ruta], {})
                self.assertTrue(errores, f"Debió bloquear la ruta prohibida: {ruta}")

    def test_admite_plantillas_readme_y_env_example(self):
        rutas_permitidas = [
            "Agencia_Principal/contexts/brands/_plantilla_marca/voz_y_tono.md",
            "Agencia_Principal/contexts/brands/README.md",
            "Agencia_Principal/contexts/clients/README.md",
            "Agencia_Principal/contexts/campaigns/README.md",
            "studio-shared/assets/brand-private/README.md",
            "studio-shared/mis-ideas/README.md",
            "studio-shared/mis-ideas/.gitkeep",
            "studio-shared/mis-temas/README.md",
            "studio-shared/mis-temas/.gitkeep",
            "video-studio-2d/backend/.env.example",
            "scripts/nuevo_video.py",
        ]
        errores = auditar_rutas_y_contenido(rutas_permitidas, {})
        self.assertEqual(errores, [])

    def test_permite_eliminaciones_d_en_git_index(self):
        temp_dir = Path(tempfile.mkdtemp())
        try:
            subprocess.run(["git", "init"], cwd=temp_dir, check=True, capture_output=True)
            subprocess.run(
                ["git", "config", "user.email", "test@example.com"],
                cwd=temp_dir,
                check=True,
                capture_output=True,
            )
            subprocess.run(
                ["git", "config", "user.name", "Test User"],
                cwd=temp_dir,
                check=True,
                capture_output=True,
            )

            archivo_marca = temp_dir / "Agencia_Principal" / "contexts" / "brands" / "mi-marca" / "voz_y_tono.md"
            archivo_marca.parent.mkdir(parents=True, exist_ok=True)
            archivo_marca.write_text("tono privado\n", encoding="utf-8")

            subprocess.run(["git", "add", "."], cwd=temp_dir, check=True, capture_output=True)
            subprocess.run(
                ["git", "commit", "-m", "commit inicial"],
                cwd=temp_dir,
                check=True,
                capture_output=True,
            )

            # Eliminar del índice (estado D en git diff --cached)
            subprocess.run(
                ["git", "rm", str(archivo_marca.relative_to(temp_dir))],
                cwd=temp_dir,
                check=True,
                capture_output=True,
            )

            acmr = _obtener_staged_acmr(temp_dir)
            self.assertEqual(acmr, [])
            self.assertEqual(auditar_rutas_y_contenido(acmr, {}), [])
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def test_bloquea_claves_y_rutas_home_en_lineas_anadidas(self):
        fake_sk = "sk_" + "AbCdEfGhIjKlMnOpQrStUvWx"
        fake_aiza = "AIza" + "SyDummyKey1234567890_ABCDEFGHIJKLMN"
        fake_home = "/" + "home/" + "usuario/proyectos/secreto.txt"
        fake_users = "/" + "Users/" + "usuario/Desktop/nota.txt"

        diff_sk = "@@ -0,0 +1 @@\n+API_KEY=" + fake_sk + "\n"
        diff_aiza = "@@ -0,0 +1 @@\n+GOOGLE_KEY=" + fake_aiza + "\n"
        diff_home = "@@ -0,0 +1 @@\n+PATH=" + fake_home + "\n"
        diff_users = "@@ -0,0 +1 @@\n+PATH=" + fake_users + "\n"

        self.assertTrue(auditar_rutas_y_contenido(["src/config.py"], {"src/config.py": diff_sk}))
        self.assertTrue(auditar_rutas_y_contenido(["src/config.py"], {"src/config.py": diff_aiza}))
        self.assertTrue(auditar_rutas_y_contenido(["src/config.py"], {"src/config.py": diff_home}))
        self.assertTrue(auditar_rutas_y_contenido(["src/config.py"], {"src/config.py": diff_users}))

        # Excepciones: EXAMPLE / placeholder para claves, y archivos propios del guardia para rutas home
        diff_example = "@@ -0,0 +1 @@\n+API_KEY=" + fake_sk + "_EXAMPLE\n"
        diff_placeholder = "@@ -0,0 +1 @@\n+GOOGLE_KEY=" + fake_aiza + " # placeholder\n"
        self.assertEqual(
            auditar_rutas_y_contenido(["docs/setup.md"], {"docs/setup.md": diff_example}),
            [],
        )
        self.assertEqual(
            auditar_rutas_y_contenido(["docs/setup.md"], {"docs/setup.md": diff_placeholder}),
            [],
        )
        self.assertEqual(
            auditar_rutas_y_contenido(
                ["tests/test_fugas_privacidad.py"],
                {"tests/test_fugas_privacidad.py": diff_home},
            ),
            [],
        )

    def test_bloquea_identificadores_marcas_personales_en_publico(self):
        fake_brand = "Un " + "Dato Más"
        fake_comp = "Brand" + "UnDatoMasCard"
        diff_brand = "@@ -0,0 +1 @@\n+TITULO='" + fake_brand + "'\n"
        diff_comp = "@@ -0,0 +1 @@\n+import {" + fake_comp + "} from './BrandCard';\n"
        self.assertTrue(auditar_rutas_y_contenido(["README.md"], {"README.md": diff_brand}))
        self.assertTrue(auditar_rutas_y_contenido(["Agencia_Principal/agentes/redes-sociales.md"], {"Agencia_Principal/agentes/redes-sociales.md": diff_comp}))


class TestValidarEstructuraProjects(unittest.TestCase):
    def test_validar_estructura_real_2d_y_3d(self):
        validador_2d = _cargar_modulo(
            "validar_estructura_2d",
            REPO_ROOT / "video-studio-2d" / "scripts" / "validar_estructura_projects.py",
        )
        validador_3d = _cargar_modulo(
            "validar_estructura_3d",
            REPO_ROOT / "video-studio-3d" / "scripts" / "validar_estructura_projects.py",
        )

        self.assertTrue(validador_2d.validar_estructura())
        self.assertTrue(validador_3d.validar_estructura())

    def test_validar_estructura_canal_fecha_slug(self):
        validador_3d = _cargar_modulo(
            "validar_estructura_3d_tmp",
            REPO_ROOT / "video-studio-3d" / "scripts" / "validar_estructura_projects.py",
        )
        temp_dir = Path(tempfile.mkdtemp())
        try:
            # Estructura válida con canal y fecha ISO + fecha en español
            (temp_dir / "un-dato-mas" / "2026-11-25" / "mi-video-3d").mkdir(parents=True)
            (temp_dir / "25 de noviembre de 2026" / "otro-video").mkdir(parents=True)
            (temp_dir / ".gitkeep").touch()

            with patch.object(validador_3d, "PROJECTS_DIR", temp_dir):
                self.assertTrue(validador_3d.validar_estructura())

            # Subcarpeta no-fecha dentro de canal debe fallar
            (temp_dir / "un-dato-mas" / "carpeta-invalida").mkdir()
            with patch.object(validador_3d, "PROJECTS_DIR", temp_dir):
                self.assertFalse(validador_3d.validar_estructura())
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
