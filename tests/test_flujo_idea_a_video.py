"""Pruebas integradas del puente Idea Recomendada -> Video 2D/3D + Evaluador de Guion + Formatos."""
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.nuevo_video import crear_nuevo_video

REPO_ROOT = Path(__file__).resolve().parent.parent


def _cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


AUDITAR_MOD = _cargar_modulo(
    "auditar_monetizacion",
    REPO_ROOT
    / "Agencia_Principal"
    / "skills"
    / "monetizacion-multiplataforma-canales"
    / "scripts"
    / "auditar_monetizacion.py",
)
EVALUAR_MOD = _cargar_modulo(
    "evaluar_guion",
    REPO_ROOT
    / "Agencia_Principal"
    / "skills"
    / "estrategia-narrativa-ganchos-retencion"
    / "scripts"
    / "evaluar_guion.py",
)


AUDITORIA_MUESTRA = """# Plan de 2 Ideas de Prueba

| # | Idea y Pilar | Tipo | Técnica | `evaluar_guion` | Título YT/Portada (`title.py`) | Duración Óptima |
|---:|---|---|:---:|:---:|---|---|
| **1** | **Cómo un termo guarda tu café 12 horas usando literalmente NADA** | Buscable | **3D PBR** | **98/100 VERDE** | `Tu termo guarda calor usando NADA` / `FÍSICA EN 3D` (`98/100`) | 55s |
| **2** | **El secreto detrás de la voz latina de un héroe animado** | Compartible | **2D** | **94/100 VERDE** | `Casi rechaza ser la voz icónica` / `DIJO QUE NO` (`94/100`) | 60s |

1. **Termo al vacío (3D PBR):** *Verbal:* "¿Sabías que cuando compras un termo caro en realidad estás pagando por una pared llena de literalmente nada?" · *Visual:* Corte en 3D · *Pantalla:* `FÍSICA EN 3D`
2. **Voz latina icónica (2D):** *Verbal:* "¿Sabías que el actor más famoso de tu infancia casi rechaza su papel porque no le veía futuro?" · *Visual:* Cabina 2D · *Pantalla:* `DIJO QUE NO`
"""


class TestFlujoIdeaAVideo(unittest.TestCase):
    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp())
        self.marca = "marca-demo"
        self.auditorias_dir = (
            self.temp_dir / "Agencia_Principal" / "contexts" / "brands" / self.marca / "auditorias"
        )
        self.auditorias_dir.mkdir(parents=True, exist_ok=True)
        (self.auditorias_dir / "2026-11-29-plan-ideas.md").write_text(AUDITORIA_MUESTRA, encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_extraer_ideas_y_marcar_producida_vs_pendiente(self):
        ideas_iniciales = AUDITAR_MOD.extraer_ideas_recomendadas(
            self.auditorias_dir, marca_slug=self.marca, repo_root=self.temp_dir
        )
        self.assertEqual(len(ideas_iniciales), 2)
        self.assertEqual(ideas_iniciales[0]["estudio_sugerido"], "3d")
        self.assertEqual(ideas_iniciales[0]["portada_texto"], "FÍSICA EN 3D")
        self.assertEqual(ideas_iniciales[0]["estado"], "pendiente")
        self.assertEqual(ideas_iniciales[1]["estudio_sugerido"], "2d")
        self.assertEqual(ideas_iniciales[1]["estado"], "pendiente")

        # Crear proyecto desde la Idea #1 (3D)
        proj = crear_nuevo_video(
            canal=self.marca,
            formato="horizontal",
            fecha="2026-11-30",
            base_dir=self.temp_dir,
            desde_idea=1,
        )
        self.assertTrue((proj / "project.json").is_file())
        pjson = json.loads((proj / "project.json").read_text(encoding="utf-8"))
        self.assertEqual(pjson["studio"], "3d")
        self.assertEqual(pjson["source_idea_number"], 1)

        storyboard = json.loads((proj / "storyboard.json").read_text(encoding="utf-8"))
        self.assertEqual(storyboard["thumbnail"]["badge"], "FÍSICA EN 3D")
        for sc in storyboard["scenes"]:
            self.assertEqual(sc["text"], sc["dialogue"])

        # evaluar_guion.py debe funcionar directamente y aprobar VERDE (>= 80)
        evaluacion = EVALUAR_MOD.evaluar_storyboard(proj / "storyboard.json")
        self.assertGreaterEqual(evaluacion["puntajes"]["global"], 80)

        # Ahora auditar nuevamente debe marcar la Idea #1 como producida y la #2 como pendiente
        ideas_despues = AUDITAR_MOD.extraer_ideas_recomendadas(
            self.auditorias_dir, marca_slug=self.marca, repo_root=self.temp_dir
        )
        self.assertEqual(ideas_despues[0]["estado"], "producida")
        self.assertIn("video-studio-3d/projects/marca-demo", ideas_despues[0]["ruta_proyecto"])
        self.assertEqual(ideas_despues[1]["estado"], "pendiente")

    def test_composiciones_multiformato_y_contact_sheet_en_render(self):
        proj_2d = crear_nuevo_video(
            estudio="2d",
            canal=self.marca,
            slug="demo-formatos",
            titulo="Demo Formatos",
            formato="vertical",
            fecha="2026-11-30",
            base_dir=self.temp_dir,
        )
        index_tsx = (proj_2d / "src" / "index.tsx").read_text(encoding="utf-8")
        for comp_id in ("Main", "MainVertical", "MainHorizontal", "Thumbnail", "ThumbnailVertical", "ThumbnailHorizontal"):
            self.assertIn(comp_id, index_tsx)

        render_mjs = (proj_2d / "render.mjs").read_text(encoding="utf-8")
        for marcador in ("miniatura-vertical.png", "miniatura-horizontal.png", "contact-sheet.jpg", "--both", "--horizontal"):
            self.assertIn(marcador, render_mjs)

        eval_2d = EVALUAR_MOD.evaluar_storyboard(proj_2d / "storyboard.json")
        self.assertGreaterEqual(eval_2d["puntajes"]["global"], 80)


if __name__ == "__main__":
    unittest.main()
