import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = REPO_ROOT / "scripts" / "masterizar_audio_video.py"


class TestMasterizarAudioVideo(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = Path(tempfile.mkdtemp(prefix="test_master_r128_"))

    def tearDown(self) -> None:
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _crear_mp4_tono_fuerte(self, destino: Path) -> None:
        """Genera un MP4 sintético de 3s con un tono senoidal fuerte a -6 dB."""
        cmd = [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=c=black:s=320x240:r=25:d=3",
            "-f",
            "lavfi",
            "-i",
            "aevalsrc=0.5*sin(2*PI*440*t):s=48000:d=3",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(destino),
        ]
        subprocess.run(cmd, check=True)

    def _crear_mp4_sin_audio(self, destino: Path) -> None:
        """Genera un MP4 sintético de 3s sin pista de audio (-an)."""
        cmd = [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=c=navy:s=320x240:r=25:d=3",
            "-an",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(destino),
        ]
        subprocess.run(cmd, check=True)

    def _inspeccionar_ffprobe(self, video_path: Path) -> dict:
        cmd = [
            "ffprobe",
            "-v",
            "error",
            "-show_streams",
            "-show_format",
            "-of",
            "json",
            str(video_path),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return json.loads(res.stdout)

    def test_help_codigo_cero(self) -> None:
        res = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0)
        self.assertIn("--video", res.stdout)
        self.assertIn("--solo-medir", res.stdout)

    def test_masteriza_tono_fuerte_a_ebu_r128(self) -> None:
        video_path = self.temp_dir / "tono_fuerte.mp4"
        reporte_path = self.temp_dir / "reporte_tono.json"
        self._crear_mp4_tono_fuerte(video_path)

        res = subprocess.run(
            [
                sys.executable,
                str(SCRIPT_PATH),
                "--video",
                str(video_path),
                "--reporte",
                str(reporte_path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            res.returncode,
            0,
            msg=f"Falló script:\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}",
        )
        self.assertTrue(reporte_path.is_file())

        reporte = json.loads(reporte_path.read_text(encoding="utf-8"))
        self.assertTrue(reporte["has_audio"])
        self.assertGreater(reporte["input_i"], -16.5)
        self.assertGreaterEqual(reporte["output_i"], -20.5)
        self.assertLessEqual(reporte["output_i"], -16.5)
        self.assertLessEqual(reporte["output_tp"], -1.0)
        self.assertIs(reporte["ebu_r128_pass"], True)

        # No debe quedar el archivo temporal
        self.assertFalse(
            (self.temp_dir / f"{video_path.stem}.master.tmp.mp4").exists()
        )

        # Verificar con ffprobe que el video sigue siendo válido y tiene 48kHz AAC + video H264
        probe = self._inspeccionar_ffprobe(video_path)
        streams = probe.get("streams", [])
        codec_types = {s.get("codec_type"): s for s in streams}
        self.assertIn("video", codec_types)
        self.assertIn("audio", codec_types)
        self.assertEqual(codec_types["audio"].get("codec_name"), "aac")
        self.assertEqual(codec_types["audio"].get("sample_rate"), "48000")
        duracion = float(probe["format"]["duration"])
        self.assertGreaterEqual(duracion, 2.5)

    def test_solo_medir_no_modifica_video_y_usa_reporte_default(self) -> None:
        video_path = self.temp_dir / "solo_medir.mp4"
        self._crear_mp4_tono_fuerte(video_path)
        bytes_antes = video_path.read_bytes()

        res = subprocess.run(
            [
                sys.executable,
                str(SCRIPT_PATH),
                "--video",
                str(video_path),
                "--solo-medir",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertEqual(video_path.read_bytes(), bytes_antes)

        default_reporte = self.temp_dir / "qa_audio.json"
        self.assertTrue(default_reporte.is_file())
        reporte = json.loads(default_reporte.read_text(encoding="utf-8"))
        self.assertTrue(reporte["has_audio"])
        self.assertIs(reporte["solo_medir"], True)
        self.assertIs(reporte["ebu_r128_pass"], False)

    def test_video_sin_audio(self) -> None:
        video_path = self.temp_dir / "sin_audio.mp4"
        reporte_path = self.temp_dir / "qa_sin_audio.json"
        self._crear_mp4_sin_audio(video_path)

        res = subprocess.run(
            [
                sys.executable,
                str(SCRIPT_PATH),
                "--video",
                str(video_path),
                "--reporte",
                str(reporte_path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertTrue(reporte_path.is_file())

        reporte = json.loads(reporte_path.read_text(encoding="utf-8"))
        self.assertIs(reporte["has_audio"], False)
        self.assertIs(reporte["ebu_r128_pass"], False)
        self.assertEqual(reporte["note"], "sin pista de audio")


if __name__ == "__main__":
    unittest.main()
