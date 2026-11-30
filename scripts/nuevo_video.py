#!/usr/bin/env python3
"""
CLI Canónico de Creación de Proyectos Audiovisuales 2D y 3D en V2-VIDEOS-IA.

Genera la estructura estandarizada y jerárquica por Canal/Empresa y Fecha:
    video-studio-(2d|3d)/projects/<canal-o-empresa>/<YYYY-MM-DD>/<slug>/

Uso:
    python3 scripts/nuevo_video.py --estudio 3d --canal mi-marca --slug misterio-bermudas --titulo "El Misterio de las Bermudas"
"""

import argparse
import datetime
import json
import os
import re
import shutil
import sys
import unicodedata
from pathlib import Path


def slugify_nombre(texto: str) -> str:
    """Convierte texto en un slug limpio URL-friendly en minúsculas."""
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("utf-8")
    texto = re.sub(r"[^\w\s-]", "", texto).strip().lower()
    texto = re.sub(r"[-\s_]+", "-", texto)
    return texto.strip("-")


def generar_project_json(slug: str, canal: str, titulo: str, estudio: str, formato: str, fecha: str) -> dict:
    es_vertical = formato.lower() == "vertical"
    width = 1080 if es_vertical else 1920
    height = 1920 if es_vertical else 1080

    return {
        "id": slug,
        "channel": canal,
        "title": titulo,
        "studio": estudio,
        "format": formato,
        "width": width,
        "height": height,
        "fps": 30,
        "created_at": fecha,
        "version": "2.0.0",
        "status": "draft",
    }


def generar_storyboard_3d(titulo: str, canal: str) -> dict:
    return {
        "title": titulo,
        "channel": canal,
        "duration_estimate_sec": 35,
        "voice": {
            "provider": "elevenlabs",
            "voice_id": "SOYHLrjzK2X1ezoPC6cr",
            "model_id": "eleven_flash_v2_5",
            "rate": "+10%",
        },
        "scenes": [
            {
                "scene_id": "hook_01",
                "beat": "Gancho inicial de alto impacto",
                "dialogue": f"¿Alguna vez te has preguntado el misterio detrás de {titulo}?",
                "visual_style": "DarkLuxuryStudio",
                "camera_rig": "OrbitHero",
                "props": ["CommercialPodium3D", "FloatingCard3D"],
                "lighting": "StudioThreePoint",
                "keyframe_second": 2.0,
            },
            {
                "scene_id": "development_02",
                "beat": "Revelación del dato central",
                "dialogue": "Lo que la ciencia ha descubierto recientemente desafía todo lo que creíamos saber.",
                "visual_style": "TechGrid",
                "camera_rig": "MacroSweep",
                "props": ["FloatingCard3D"],
                "lighting": "CyberpunkNeon",
                "keyframe_second": 12.0,
            },
            {
                "scene_id": "outro_03",
                "beat": "Cierre y llamado a la acción",
                "dialogue": "Síguenos para más revelaciones en un solo minuto.",
                "visual_style": "DarkLuxuryStudio",
                "camera_rig": "OrbitHero",
                "props": ["CommercialPodium3D"],
                "lighting": "StudioThreePoint",
                "keyframe_second": 30.0,
            },
        ],
        "thumbnail": {
            "title_line_1": "EL SECRETO",
            "title_line_2": "DEVELADO",
            "accent_color": "#f59e0b",
        },
    }


def generar_storyboard_2d(titulo: str, canal: str) -> dict:
    return {
        "title": titulo,
        "channel": canal,
        "duration_estimate_sec": 35,
        "voice": {
            "provider": "elevenlabs",
            "voice_id": "SOYHLrjzK2X1ezoPC6cr",
            "model_id": "eleven_flash_v2_5",
            "rate": "+12%",
        },
        "scenes": [
            {
                "scene_id": "hook_01",
                "beat": "Gancho visual con personaje cartoon editorial",
                "dialogue": f"¡Atención! Lo que vas a ver sobre {titulo} cambiará tu perspectiva.",
                "character": "profesor",
                "backdrop": "RadialSunburstBackdrop",
                "hud": "StoryStateHUD",
                "keyframe_second": 2.0,
            },
            {
                "scene_id": "development_02",
                "beat": "Explicación dinámica con recortes y props",
                "dialogue": "Analicemos exactamente qué ocurre detrás de escena.",
                "character": "cientifico",
                "backdrop": "VersusSplitBackdrop",
                "hud": "TearOffCalendar",
                "keyframe_second": 15.0,
            },
        ],
        "thumbnail": {
            "badge": (canal.replace("-", " ").strip().upper() or "DATO CLAVE"),
            "headline": titulo.upper(),
            "expression": "sorprendido",
        },
    }


def generar_render_mjs(slug: str, estudio: str) -> str:
    return f"""import {{createRequire}} from 'node:module';
import {{fileURLToPath}} from 'node:url';
import path from 'node:path';
import fs from 'node:fs/promises';
import fsSync from 'node:fs';

const here = path.dirname(fileURLToPath(import.meta.url));

function findStudio(dir) {{
  let curr = dir;
  while (curr !== path.dirname(curr)) {{
    if (fsSync.existsSync(path.join(curr, 'remotion/package.json'))) return curr;
    curr = path.dirname(curr);
  }}
  return path.resolve(dir, '../../..');
}}

const studio = findStudio(here);
const remotion = path.join(studio, 'remotion');
const require = createRequire(path.join(remotion, 'package.json'));
const {{bundle}} = require('@remotion/bundler');
const {{selectComposition, renderMedia, renderStill}} = require('@remotion/renderer');

const rendersDir = path.join(here, 'renders');
const previewsDir = path.join(here, 'previews');
await fs.mkdir(rendersDir, {{recursive: true}});
await fs.mkdir(previewsDir, {{recursive: true}});

const isStillOnly = process.argv.includes('--stills') || process.argv.includes('--preview');
const isThumbnailOnly = process.argv.includes('--thumbnail');

const chromiumOptions = {{gl: 'angle'}};

console.log('📦 [Proyecto {slug}] Empaquetando composición Remotion...');
const serveUrl = await bundle({{
  entryPoint: path.join(here, 'src', 'index.tsx'),
  publicDir: path.join(here, 'public'),
  webpackOverride: (config) => {{
    config.resolve.modules = [path.join(remotion, 'node_modules'), 'node_modules'];
    config.resolve.alias = {{
      ...(config.resolve.alias || {{}}),
      'shared-art-3d': path.join(studio, 'shared-art-3d'),
      'shared-art': path.join(studio, 'shared-art'),
    }};
    return config;
  }},
}});

if (isThumbnailOnly) {{
  console.log('🖼️ Renderizando miniatura oficial...');
  const comp = await selectComposition({{serveUrl, id: 'Thumbnail', chromiumOptions}});
  const thumbPath = path.join(rendersDir, 'thumbnail.png');
  await renderStill({{
    serveUrl,
    composition: comp,
    output: thumbPath,
    frame: 0,
    imageFormat: 'png',
    chromiumOptions,
  }});
  console.log('✅ Miniatura final generada en:', thumbPath);
}} else if (isStillOnly) {{
  console.log('📸 Renderizando capturas de previsualización (stills)...');
  const comp = await selectComposition({{serveUrl, id: 'Main', chromiumOptions}});
  const frames = [30, 90, 180];
  for (let i = 0; i < frames.length; i++) {{
    const f = Math.min(frames[i], comp.durationInFrames - 1);
    const stillPath = path.join(previewsDir, `preview_beat_${{i + 1}}.png`);
    await renderStill({{
      serveUrl,
      composition: comp,
      output: stillPath,
      frame: f,
      imageFormat: 'png',
      chromiumOptions,
    }});
    console.log(`✅ Preview frame ${{f}} -> ${{stillPath}}`);
  }}
}} else {{
  console.log('🎬 Renderizando Video Completo Master...');
  const comp = await selectComposition({{serveUrl, id: 'Main', chromiumOptions}});
  const videoPath = path.join(rendersDir, '{slug}.mp4');
  await renderMedia({{
    serveUrl,
    composition: comp,
    outputLocation: videoPath,
    codec: 'h264',
    crf: 18,
    chromiumOptions,
  }});
  console.log('✅ Video final completado en:', videoPath);

  // Renderizar miniatura automáticamente al completar el video
  const thumbComp = await selectComposition({{serveUrl, id: 'Thumbnail', chromiumOptions}});
  const thumbPath = path.join(rendersDir, 'thumbnail.png');
  await renderStill({{
    serveUrl,
    composition: thumbComp,
    output: thumbPath,
    frame: 0,
    imageFormat: 'png',
    chromiumOptions,
  }});
  console.log('✅ Miniatura complementaria generada en:', thumbPath);
}}
"""


def generar_main_3d_tsx(titulo: str) -> str:
    return """import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import {
  AmbientEnvironment3D,
  CommercialPodium3D,
  PresenterCharacter3D,
  StudioStage3D,
  getDynamicAtmosphere3D,
} from 'shared-art-3d';

export const MainContent: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const atmo = getDynamicAtmosphere3D('science', 'hook');

  return (
    <AbsoluteFill style={{ backgroundColor: atmo.bgBottomColor }}>
      <StudioStage3D
        width={width}
        height={height}
        cameraPosition={[0, 1.3, 6.8]}
        cameraLookAt={[0, 0.8, 0]}
        fov={41}
        bgTopColor={atmo.bgTopColor}
        bgBottomColor={atmo.bgBottomColor}
        bgGlowColor={atmo.bgGlowColor}
        bgGlowOpacity={atmo.bgGlowOpacity}
        fogColor={atmo.fogColor}
        lightScale={atmo.lightScale}
        exposure={0.95}
        environmentIntensity={0.78}
      >
        <AmbientEnvironment3D theme="science" f={frame} fps={fps} />
        <CommercialPodium3D position={[0, -1.2, 0]} accentColor="#f59e0b" />
        <PresenterCharacter3D
          f={frame}
          position={[0, -0.85, 0]}
          scale={0.74}
          pose={frame < 45 ? 'idle' : 'talk'}
          mood="curious"
        />
      </StudioStage3D>
    </AbsoluteFill>
  );
};
"""


def generar_thumbnail_3d_tsx(titulo: str) -> str:
    escaped_title = titulo.upper()
    return f"""import React from 'react';
import {{ AbsoluteFill, useVideoConfig }} from 'remotion';
import {{ StudioStage3D, CommercialPodium3D, PresenterCharacter3D }} from 'shared-art-3d';

export const ThumbnailContent: React.FC = () => {{
  const {{ width, height }} = useVideoConfig();

  return (
    <AbsoluteFill style={{{{ width: '100%', height: '100%', position: 'relative', backgroundColor: '#0b0d14' }}}}>
      <StudioStage3D width={{width}} height={{height}} cameraPosition={{[0, 1.4, 4.6]}}>
        <CommercialPodium3D position={{[0, -1.2, 0]}} accentColor="#f59e0b" />
        <PresenterCharacter3D
          f={{15}}
          position={{[0, -0.6, 0]}}
          scale={{1.05}}
          pose="present"
          mood="happy"
        />
      </StudioStage3D>

      <div
        style={{{{
          position: 'absolute',
          top: 140,
          left: 60,
          right: 60,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          textAlign: 'center',
          fontFamily: 'system-ui, -apple-system, sans-serif',
          zIndex: 10,
        }}}}
      >
        <span
          style={{{{
            backgroundColor: '#f59e0b',
            color: '#000',
            fontWeight: 900,
            fontSize: 42,
            padding: '8px 24px',
            borderRadius: 8,
            letterSpacing: 2,
            textTransform: 'uppercase',
          }}}}
        >
          SECRETO REVELADO
        </span>
        <h1
          style={{{{
            color: '#fff',
            fontSize: 72,
            fontWeight: 900,
            marginTop: 20,
            textShadow: '0 8px 32px rgba(0,0,0,0.8)',
            lineHeight: 1.1,
          }}}}
        >
          {escaped_title}
        </h1>
      </div>
    </AbsoluteFill>
  );
}};
"""


def generar_index_3d_ts(slug: str, formato: str = "vertical") -> str:
    es_vertical = formato.lower() == "vertical"
    width = 1080 if es_vertical else 1920
    height = 1920 if es_vertical else 1080
    return f"""import React from 'react';
import {{ registerRoot, Composition }} from 'remotion';
import {{ MainContent }} from './Main';
import {{ ThumbnailContent }} from './Thumbnail';

export const Root: React.FC = () => {{
  return (
    <>
      <Composition
        id="Main"
        component={{MainContent}}
        durationInFrames={{450}}
        fps={{30}}
        width={{{width}}}
        height={{{height}}}
      />
      <Composition
        id="Thumbnail"
        component={{ThumbnailContent}}
        durationInFrames={{1}}
        fps={{30}}
        width={{{width}}}
        height={{{height}}}
      />
    </>
  );
}};

registerRoot(Root);
"""


def generar_main_2d_tsx(titulo: str, canal: str) -> str:
    safe_title = titulo.replace("\r", " ").replace("\n", " ")
    canal_label = json.dumps(canal.replace("-", " ").strip().upper() or "DATO CLAVE", ensure_ascii=False)
    return f"""// 2D Main Composition para {safe_title}
import React from 'react';
import {{ AbsoluteFill, useCurrentFrame, useVideoConfig }} from 'remotion';
import {{
  DynamicCameraRig2D,
  RadialSunburstBackdrop,
  StoryStateHUD,
  PersonajeEditorialModular,
  KiwiProgressBar,
}} from 'shared-art';

export const MainContent: React.FC = () => {{
  const frame = useCurrentFrame();
  const {{ fps, width, height, durationInFrames }} = useVideoConfig();

  return (
    <AbsoluteFill style={{{{ backgroundColor: '#0c4a6e' }}}}>
      <DynamicCameraRig2D
        f={{frame}}
        fps={{fps}}
        width={{width}}
        height={{height}}
        beats={{[
          {{ fromSec: 0, mode: 'wide' }},
          {{ fromSec: 1.8, mode: 'closeup' }},
          {{ fromSec: 3.6, mode: 'punch' }},
          {{ fromSec: 5.4, mode: 'whip-right' }},
          {{ fromSec: 7.2, mode: 'wide' }},
        ]}}
      >
        <RadialSunburstBackdrop f={{frame}} width={{width}} height={{height}} palette="cyan" />
        <svg
          width={{width}}
          height={{height}}
          viewBox={{`0 0 ${{width}} ${{height}}`}}
          style={{{{ position: 'absolute', inset: 0 }}}}
        >
          <rect
            x={{0}}
            y={{height * 0.72}}
            width={{width}}
            height={{height * 0.28}}
            fill="#ebe6de"
            stroke="#0b0d10"
            strokeWidth={{4.4}}
          />
          <PersonajeEditorialModular
            x={{width * 0.5}}
            y={{height * 0.72}}
            scale={{width > height ? 1.45 : 1.55}}
            frame={{frame}}
            pose={{frame < 45 ? 'celebrando' : 'explicando'}}
            mood="feliz"
            mouthOpen={{Math.abs(Math.sin(frame * 0.32)) * 0.75}}
          />
        </svg>
      </DynamicCameraRig2D>
      <StoryStateHUD x={{28}} y={{32}} stageLabel={canal_label} f={{frame}} />
      <KiwiProgressBar
        globalFrame={{frame}}
        durationInFrames={{durationInFrames}}
        width={{width}}
        height={{height}}
      />
    </AbsoluteFill>
  );
}};
"""


def generar_thumbnail_2d_tsx(titulo: str, canal: str) -> str:
    canal_badge = json.dumps(canal.replace("-", " ").strip().upper() or "DATO CLAVE", ensure_ascii=False)
    titulo_upper = json.dumps(titulo.upper(), ensure_ascii=False)
    return f"""import React from 'react';
import {{ useVideoConfig }} from 'remotion';
import {{ ThumbnailCover2D, PersonajeEditorialModular }} from 'shared-art';

export const ThumbnailContent: React.FC = () => {{
  const {{ width, height }} = useVideoConfig();

  return (
    <ThumbnailCover2D
      aspectRatio={{width > height ? '16:9' : '9:16'}}
      badge={canal_badge}
      headline={titulo_upper}
    >
      <svg width={{width}} height={{height}} viewBox={{`0 0 ${{width}} ${{height}}`}}>
        <PersonajeEditorialModular
          x={{width > height ? width * 0.74 : width * 0.5}}
          y={{width > height ? height * 0.88 : height * 0.86}}
          scale={{width > height ? 1.65 : 1.85}}
          frame={{0}}
          animated={{false}}
          pose="celebrando"
          mood="sorpresa"
        />
      </svg>
    </ThumbnailCover2D>
  );
}};
"""


def generar_prepare_py(slug: str) -> str:
    return f"""#!/usr/bin/env python3
\"\"\"
Generador de audio y preparación de assets para {slug}.
\"\"\"
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STORYBOARD = HERE / "storyboard.json"
ASSETS = HERE / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

def main():
    print("🎙️ Preparando assets y audio para {slug}...")
    if STORYBOARD.exists():
        with open(STORYBOARD, encoding="utf-8") as f:
            data = json.load(f)
            print(f"  Título: {{data.get('title')}}")
            print(f"  Escenas: {{len(data.get('scenes', []))}}")
    print("✅ Assets listos en assets/")

if __name__ == "__main__":
    main()
"""


def crear_nuevo_video(
    estudio: str,
    canal: str,
    slug: str,
    titulo: str,
    formato: str = "vertical",
    fecha: str | None = None,
    base_dir: Path | None = None,
) -> Path:
    estudio = estudio.lower()
    if estudio not in ("2d", "3d"):
        raise ValueError("El parámetro --estudio debe ser '2d' o '3d'.")

    if not fecha:
        fecha = datetime.date.today().isoformat()

    canal_slug = slugify_nombre(canal)
    video_slug = slugify_nombre(slug)

    if base_dir is None:
        base_dir = Path(__file__).resolve().parents[1]

    studio_folder = f"video-studio-{estudio}"
    project_dir = base_dir / studio_folder / "projects" / canal_slug / fecha / video_slug

    # Crear jerarquía de carpetas
    assets_dir = project_dir / "assets"
    previews_dir = project_dir / "previews"
    renders_dir = project_dir / "renders"
    src_dir = project_dir / "src"
    public_dir = project_dir / "public"

    for d in (assets_dir, previews_dir, renders_dir, src_dir, public_dir):
        d.mkdir(parents=True, exist_ok=True)

    # 1. project.json
    project_data = generar_project_json(video_slug, canal_slug, titulo, estudio, formato, fecha)
    with open(project_dir / "project.json", "w", encoding="utf-8") as f:
        json.dump(project_data, f, indent=2, ensure_ascii=False)

    # 2. storyboard.json
    storyboard_data = (
        generar_storyboard_3d(titulo, canal_slug)
        if estudio == "3d"
        else generar_storyboard_2d(titulo, canal_slug)
    )
    with open(project_dir / "storyboard.json", "w", encoding="utf-8") as f:
        json.dump(storyboard_data, f, indent=2, ensure_ascii=False)

    # 3. timeline.json
    with open(project_dir / "timeline.json", "w", encoding="utf-8") as f:
        json.dump({"words": [], "markers": []}, f, indent=2)

    # 4. prepare.py
    with open(project_dir / "prepare.py", "w", encoding="utf-8") as f:
        f.write(generar_prepare_py(video_slug))
    os.chmod(project_dir / "prepare.py", 0o755)

    # 5. render.mjs
    with open(project_dir / "render.mjs", "w", encoding="utf-8") as f:
        f.write(generar_render_mjs(video_slug, estudio))

    # 6. src components
    if estudio == "3d":
        with open(src_dir / "index.tsx", "w", encoding="utf-8") as f:
            f.write(generar_index_3d_ts(video_slug, formato))
        with open(src_dir / "Main.tsx", "w", encoding="utf-8") as f:
            f.write(generar_main_3d_tsx(titulo))
        with open(src_dir / "Thumbnail.tsx", "w", encoding="utf-8") as f:
            f.write(generar_thumbnail_3d_tsx(titulo))
    else:
        with open(src_dir / "index.tsx", "w", encoding="utf-8") as f:
            f.write(generar_index_3d_ts(video_slug, formato))
        with open(src_dir / "Main.tsx", "w", encoding="utf-8") as f:
            f.write(generar_main_2d_tsx(titulo, canal_slug))
        with open(src_dir / "Thumbnail.tsx", "w", encoding="utf-8") as f:
            f.write(generar_thumbnail_2d_tsx(titulo, canal_slug))

    return project_dir


def main():
    parser = argparse.ArgumentParser(description="Crear nuevo proyecto de video 2D o 3D con jerarquía estandarizada.")
    parser.add_argument("--estudio", "-e", choices=["2d", "3d"], required=True, help="Estudio objetivo (2d o 3d)")
    parser.add_argument("--canal", "-c", required=True, help="Canal, empresa o marca (ej. mi-canal, mi-empresa)")
    parser.add_argument("--slug", "-s", required=True, help="Slug del video (ej. misterio-triangulo-bermudas)")
    parser.add_argument("--titulo", "-t", required=True, help="Título legible del video")
    parser.add_argument("--formato", "-f", choices=["vertical", "horizontal"], default="vertical", help="Orientación del video")
    parser.add_argument("--fecha", "-d", default=None, help="Fecha en formato YYYY-MM-DD (por defecto hoy)")

    args = parser.parse_args()

    ruta = crear_nuevo_video(
        estudio=args.estudio,
        canal=args.canal,
        slug=args.slug,
        titulo=args.titulo,
        formato=args.formato,
        fecha=args.fecha,
    )

    print(f"✨ Proyecto creado con éxito en:\n{ruta}")


if __name__ == "__main__":
    main()
