import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

# Se importará la función principal una vez implementado scripts/nuevo_video.py
try:
    from scripts.nuevo_video import crear_nuevo_video, slugify_nombre
except ImportError:
    crear_nuevo_video = None
    slugify_nombre = None


class TestNuevoVideoCLI(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.root_path = Path(self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_import_script(self):
        self.assertIsNotNone(crear_nuevo_video, "crear_nuevo_video debe poder importarse desde scripts.nuevo_video")

    def test_slugify(self):
        if slugify_nombre:
            self.assertEqual(slugify_nombre("Un Dato Más!"), "un-dato-mas")
            self.assertEqual(slugify_nombre("Candidates & Co"), "candidates-co")
            self.assertEqual(slugify_nombre("misterio_triangulo_bermudas"), "misterio-triangulo-bermudas")

    def test_creacion_proyecto_3d(self):
        if not crear_nuevo_video:
            self.fail("Script scripts/nuevo_video.py no disponible")

        ruta_proyecto = crear_nuevo_video(
            estudio="3d",
            canal="un-dato-mas",
            slug="misterio-oro-3d",
            titulo="El Secreto del Oro en 3D",
            formato="vertical",
            fecha="2026-11-25",
            base_dir=self.root_path,
        )

        esperada = self.root_path / "video-studio-3d" / "projects" / "un-dato-mas" / "2026-11-25" / "misterio-oro-3d"
        self.assertEqual(ruta_proyecto, esperada)
        self.assertTrue(ruta_proyecto.exists())

        # Verificar subdirectorios indispensables
        self.assertTrue((ruta_proyecto / "assets").is_dir())
        self.assertTrue((ruta_proyecto / "previews").is_dir())
        self.assertTrue((ruta_proyecto / "renders").is_dir())
        self.assertTrue((ruta_proyecto / "src").is_dir())

        # Verificar archivos de configuración
        project_json_file = ruta_proyecto / "project.json"
        self.assertTrue(project_json_file.is_file())
        with open(project_json_file, encoding="utf-8") as f:
            data = json.load(f)
            self.assertEqual(data["id"], "misterio-oro-3d")
            self.assertEqual(data["channel"], "un-dato-mas")
            self.assertEqual(data["studio"], "3d")
            self.assertEqual(data["width"], 1080)
            self.assertEqual(data["height"], 1920)

        # Verificar storyboard y scripts
        self.assertTrue((ruta_proyecto / "storyboard.json").is_file())
        self.assertTrue((ruta_proyecto / "prepare.py").is_file())
        self.assertTrue((ruta_proyecto / "render.mjs").is_file())
        self.assertTrue((ruta_proyecto / "src" / "index.tsx").is_file())
        self.assertTrue((ruta_proyecto / "src" / "Main.tsx").is_file())
        self.assertTrue((ruta_proyecto / "src" / "Thumbnail.tsx").is_file())

    def test_creacion_proyecto_2d_completo(self):
        if not crear_nuevo_video:
            self.fail("Script scripts/nuevo_video.py no disponible")

        ruta_proyecto = crear_nuevo_video(
            estudio="2d",
            canal="marca-acme",
            slug="secreto-cafe-2d",
            titulo="El Secreto del Café",
            formato="horizontal",
            fecha="2026-11-30",
            base_dir=self.root_path,
        )

        esperada = self.root_path / "video-studio-2d" / "projects" / "marca-acme" / "2026-11-30" / "secreto-cafe-2d"
        self.assertEqual(ruta_proyecto, esperada)
        self.assertTrue(ruta_proyecto.exists())

        index_tsx = (ruta_proyecto / "src" / "index.tsx").read_text(encoding="utf-8")
        self.assertIn("1920", index_tsx)
        self.assertIn("1080", index_tsx)

        main_tsx = (ruta_proyecto / "src" / "Main.tsx").read_text(encoding="utf-8")
        self.assertIn("DynamicCameraRig2D", main_tsx)
        self.assertIn("PersonajeEditorialModular", main_tsx)

        thumbnail_tsx = (ruta_proyecto / "src" / "Thumbnail.tsx").read_text(encoding="utf-8")
        self.assertIn("ThumbnailCover2D", thumbnail_tsx)

        storyboard = json.loads((ruta_proyecto / "storyboard.json").read_text(encoding="utf-8"))
        self.assertEqual(storyboard["thumbnail"]["badge"], "MARCA ACME")
        self.assertNotIn("UN DATO MÁS", json.dumps(storyboard, ensure_ascii=False))

        # Verificar timeline inicial sincronizado y hooks en render/TSX
        self.assertTrue((ruta_proyecto / "timeline.json").is_file())
        self.assertTrue((ruta_proyecto / "src" / "timeline.json").is_file())
        tl = json.loads((ruta_proyecto / "timeline.json").read_text(encoding="utf-8"))
        self.assertEqual(tl["fps"], 30)
        self.assertIsNone(tl["bgm"])
        self.assertGreater(tl["durationInFrames"], 0)
        self.assertEqual(len(tl["scenes"]), len(storyboard["scenes"]))
        self.assertIn("timelineData", index_tsx)
        self.assertIn("staticFile", main_tsx)
        render_mjs = (ruta_proyecto / "render.mjs").read_text(encoding="utf-8")
        self.assertIn("masterizar_audio_video.py", render_mjs)


if __name__ == "__main__":
    unittest.main()
