import json
import math
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

from scripts.nuevo_video import crear_nuevo_video


def crear_wav_sintetico(ruta: Path, duracion_seg: float = 9.0, sr: int = 24000) -> Path:
    """Genera un archivo WAV estéreo sintético determinista para pruebas."""
    total = int(duracion_seg * sr)
    buf = bytearray()
    for i in range(total):
        t = i / sr
        val = 0.25 * math.sin(2.0 * math.pi * 220.0 * t)
        pcm = int(val * 32767)
        buf.extend(struct.pack("<h", pcm))
    with wave.open(str(ruta), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(buf))
    return ruta


class TestPrepareVozTimeline(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.root_path = Path(self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _assert_timeline_inicial_valido(self, proj_dir: Path):
        tl_root = proj_dir / "timeline.json"
        tl_src = proj_dir / "src" / "timeline.json"
        self.assertTrue(tl_root.is_file(), "Debe existir timeline.json en la raíz del proyecto")
        self.assertTrue(tl_src.is_file(), "Debe existir src/timeline.json")

        data_root = json.loads(tl_root.read_text(encoding="utf-8"))
        data_src = json.loads(tl_src.read_text(encoding="utf-8"))
        self.assertEqual(data_root, data_src)

        storyboard = json.loads((proj_dir / "storyboard.json").read_text(encoding="utf-8"))
        self.assertEqual(data_root["fps"], 30)
        self.assertIsNone(data_root["bgm"])
        self.assertGreater(data_root["durationInFrames"], 0)
        self.assertEqual(len(data_root["scenes"]), len(storyboard["scenes"]))

        cursor = 0
        for sc in data_root["scenes"]:
            self.assertEqual(sc["start"], cursor)
            self.assertGreaterEqual(sc["frames"], 75)
            self.assertEqual(sc["words"], [])
            self.assertIsNone(sc["audio"])
            cursor += sc["frames"]
        self.assertEqual(data_root["durationInFrames"], cursor)

    def test_creacion_2d_y_3d_timeline_inicial_valido(self):
        proj_2d = crear_nuevo_video(
            estudio="2d",
            canal="canal-prueba",
            slug="video-inicial-2d",
            titulo="Video Inicial 2D",
            formato="vertical",
            fecha="2026-11-30",
            base_dir=self.root_path,
        )
        proj_3d = crear_nuevo_video(
            estudio="3d",
            canal="canal-prueba",
            slug="video-inicial-3d",
            titulo="Video Inicial 3D",
            formato="horizontal",
            fecha="2026-11-30",
            base_dir=self.root_path,
        )

        self._assert_timeline_inicial_valido(proj_2d)
        self._assert_timeline_inicial_valido(proj_3d)

        for proj in (proj_2d, proj_3d):
            index_tsx = (proj / "src" / "index.tsx").read_text(encoding="utf-8")
            main_tsx = (proj / "src" / "Main.tsx").read_text(encoding="utf-8")
            self.assertIn("timelineData", index_tsx)
            self.assertIn("Audio", main_tsx)
            self.assertIn("Sequence", main_tsx)
            self.assertIn("staticFile", main_tsx)
            self.assertIn("0.20", main_tsx)
            self.assertIn("0.34", main_tsx)

    def test_prepare_sin_red_2d_y_3d(self):
        for estudio in ("2d", "3d"):
            proj = crear_nuevo_video(
                estudio=estudio,
                canal="canal-offline",
                slug=f"demo-sin-red-{estudio}",
                titulo=f"Demo Sin Red {estudio.upper()}",
                formato="vertical",
                fecha="2026-11-30",
                base_dir=self.root_path,
            )

            proc = subprocess.run(
                [sys.executable, str(proj / "prepare.py"), "--sin-red"],
                cwd=str(proj),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, f"STDERR: {proc.stderr}\nSTDOUT: {proc.stdout}")

            tl = json.loads((proj / "timeline.json").read_text(encoding="utf-8"))
            tl_src = json.loads((proj / "src" / "timeline.json").read_text(encoding="utf-8"))
            self.assertEqual(tl, tl_src)
            self.assertEqual(tl["fps"], 30)
            self.assertIn(tl["bgm"], ("score.mp3", "score.wav"))
            self.assertTrue((proj / "public" / tl["bgm"]).is_file())

            cursor = 0
            for sc in tl["scenes"]:
                self.assertEqual(sc["start"], cursor)
                self.assertGreaterEqual(sc["frames"], 75)
                self.assertTrue(sc["audio"])
                self.assertTrue(sc["audio"].endswith(".mp3"))
                audio_file = proj / "public" / sc["audio"]
                self.assertTrue(audio_file.is_file(), f"Falta {audio_file}")
                self.assertGreater(audio_file.stat().st_size, 100)
                self.assertGreater(len(sc["words"]), 0)
                for w in sc["words"]:
                    self.assertIn("word", w)
                    self.assertLessEqual(w["start"], w["end"])
                cursor += sc["frames"]

            self.assertEqual(tl["durationInFrames"], cursor)
            srt = proj / "subtitles.srt"
            self.assertTrue(srt.is_file())
            srt_txt = srt.read_text(encoding="utf-8")
            self.assertIn("-->", srt_txt)

    def test_prepare_audio_externo_notebooklm(self):
        proj = crear_nuevo_video(
            estudio="3d",
            canal="canal-notebooklm",
            slug="episodio-externo",
            titulo="Episodio NotebookLM",
            formato="horizontal",
            fecha="2026-11-30",
            base_dir=self.root_path,
        )
        wav_ext = crear_wav_sintetico(self.root_path / "notebooklm_input.wav", duracion_seg=9.0)

        proc = subprocess.run(
            [sys.executable, str(proj / "prepare.py"), "--audio-externo", str(wav_ext)],
            cwd=str(proj),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"STDERR: {proc.stderr}\nSTDOUT: {proc.stdout}")

        master_mp3 = proj / "public" / "notebooklm_master.mp3"
        self.assertTrue(master_mp3.is_file())
        self.assertGreater(master_mp3.stat().st_size, 1000)

        tl = json.loads((proj / "timeline.json").read_text(encoding="utf-8"))
        tl_src = json.loads((proj / "src" / "timeline.json").read_text(encoding="utf-8"))
        self.assertEqual(tl, tl_src)
        self.assertEqual(len(tl["scenes"]), 3)

        for sc in tl["scenes"]:
            scene_audio = proj / "public" / sc["audio"]
            self.assertTrue(scene_audio.is_file())
            self.assertTrue(sc["audio"].endswith(".mp3"))
            self.assertGreaterEqual(sc["frames"], 75)
            self.assertGreater(len(sc["words"]), 0)

        srt = proj / "subtitles.srt"
        self.assertTrue(srt.is_file())
        self.assertIn("-->", srt.read_text(encoding="utf-8"))

    def test_prepare_musica_fresca_catalogo_mock(self):
        studio_dir = self.root_path / "video-studio-2d"
        (studio_dir / "scripts").mkdir(parents=True, exist_ok=True)
        (studio_dir / "assets" / "music").mkdir(parents=True, exist_ok=True)
        track_wav = crear_wav_sintetico(studio_dir / "assets" / "music" / "pista_fresca.wav", duracion_seg=3.0)
        self.assertTrue(track_wav.is_file())

        buscar_mock = studio_dir / "scripts" / "buscar_audio.py"
        buscar_mock.write_text(
            'import json\n'
            'print(json.dumps({"musica_recomendada_fresca": [{"file": "music/pista_fresca.wav"}]}))\n',
            encoding="utf-8",
        )

        proj = crear_nuevo_video(
            estudio="2d",
            canal="canal-musica",
            slug="video-con-catalogo",
            titulo="Video Con Catálogo",
            formato="vertical",
            fecha="2026-11-30",
            base_dir=self.root_path,
        )
        proc = subprocess.run(
            [sys.executable, str(proj / "prepare.py"), "--sin-red"],
            cwd=str(proj),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"STDERR: {proc.stderr}\nSTDOUT: {proc.stdout}")

        tl = json.loads((proj / "timeline.json").read_text(encoding="utf-8"))
        self.assertEqual(tl["bgm"], "score.mp3")
        self.assertTrue((proj / "public" / "score.mp3").is_file())

    def test_prepare_fallback_elevenlabs_edge_offline(self):
        proj = crear_nuevo_video(
            estudio="2d",
            canal="canal-fallback",
            slug="video-fallback",
            titulo="Video Fallback",
            formato="vertical",
            fecha="2026-11-30",
            base_dir=self.root_path,
        )
        # Bloquea edge_tts mediante un paquete sombra en temp para no depender de red
        shadow_pkg = self.root_path / "shadow_pkgs"
        shadow_pkg.mkdir(parents=True, exist_ok=True)
        (shadow_pkg / "edge_tts.py").write_text(
            "raise ImportError('edge_tts bloqueado en prueba offline')\n",
            encoding="utf-8",
        )
        env = {
            "PATH": "/usr/local/bin:/usr/bin:/bin",
            "PYTHONPATH": str(shadow_pkg),
        }
        proc = subprocess.run(
            [sys.executable, str(proj / "prepare.py"), "--proveedor", "elevenlabs"],
            cwd=str(proj),
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"STDERR: {proc.stderr}\nSTDOUT: {proc.stdout}")
        tl = json.loads((proj / "timeline.json").read_text(encoding="utf-8"))
        self.assertEqual(len(tl["scenes"]), 2)
        for sc in tl["scenes"]:
            self.assertTrue((proj / "public" / sc["audio"]).is_file())
            self.assertGreater(len(sc["words"]), 0)
        self.assertTrue((proj / "subtitles.srt").is_file())


if __name__ == "__main__":
    unittest.main()
