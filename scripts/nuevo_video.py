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
import math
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


def generar_project_json(
    slug: str,
    canal: str,
    titulo: str,
    estudio: str,
    formato: str,
    fecha: str,
    source_idea_number: int | None = None,
    source_idea_slug: str | None = None,
) -> dict:
    es_vertical = formato.lower() == "vertical"
    width = 1080 if es_vertical else 1920
    height = 1920 if es_vertical else 1080

    data = {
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
    if source_idea_number is not None:
        data["source_idea_number"] = source_idea_number
    if source_idea_slug:
        data["source_idea_slug"] = source_idea_slug
    return data


def _construir_escena(scene_id: str, beat: str, texto: str, extra: dict) -> dict:
    return {
        "scene_id": scene_id,
        "beat": beat,
        "dialogue": texto,
        "text": texto,
        **extra,
    }


def generar_storyboard_3d(
    titulo: str,
    canal: str,
    gancho_inicial: str | None = None,
    portada_texto: str | None = None,
) -> dict:
    hook = gancho_inicial or f"¿Sabías el secreto oculto detrás de {titulo} que nadie imagina en 10 segundos?"
    dev = (
        f"Parece magia o mito, pero en realidad y sin embargo el verdadero detalle detrás de {titulo} "
        "provoca asombro y revela una verdad extrema."
    )
    outro = (
        "En shock ante este misterio y paradoja, ¿te esperabas este truco increíble? "
        "Cuéntanos y comenta qué objeto exploramos ahora."
    )
    portada_badge = (portada_texto or "SECRETO 3D").strip().upper()
    return {
        "title": titulo,
        "channel": canal,
        "duration_estimate_sec": 30,
        "voice": {
            "provider": "elevenlabs",
            "voice_id": "IKne3meq5aSn9XLyUdCD",
            "model_id": "eleven_flash_v2_5",
            "rate": "+10%",
        },
        "scenes": [
            _construir_escena(
                "hook_01",
                "Gancho inicial de alto impacto",
                hook,
                {
                    "visual_style": "DarkLuxuryStudio",
                    "palette": "obsidian_gold",
                    "camera_rig": "OrbitHero",
                    "props": ["CommercialPodium3D", "FloatingCard3D"],
                    "lighting": "StudioThreePoint",
                    "keyframe_second": 2.0,
                },
            ),
            _construir_escena(
                "development_02",
                "Revelación del mecanismo o evidencia",
                dev,
                {
                    "visual_style": "TechGrid",
                    "palette": "cyan_lab",
                    "camera_rig": "MacroSweep",
                    "props": ["FloatingCard3D"],
                    "lighting": "CyberpunkNeon",
                    "keyframe_second": 12.0,
                },
            ),
            _construir_escena(
                "outro_03",
                "Cierre participativo y llamado a la acción",
                outro,
                {
                    "visual_style": "MicroCutaway3D",
                    "palette": "emerald_outro",
                    "camera_rig": "OrbitHero",
                    "props": ["CommercialPodium3D"],
                    "lighting": "StudioThreePoint",
                    "keyframe_second": 24.0,
                },
            ),
        ],
        "thumbnail": {
            "badge": portada_badge,
            "title_line_1": portada_badge,
            "title_line_2": titulo.upper(),
            "accent_color": "#f59e0b",
        },
    }


def generar_storyboard_2d(
    titulo: str,
    canal: str,
    gancho_inicial: str | None = None,
    portada_texto: str | None = None,
) -> dict:
    hook = gancho_inicial or f"¿Sabías la verdad oculta detrás de {titulo} que casi nadie conoce hoy?"
    dev = (
        f"Parece un mito increíble, pero en realidad existen 10 datos de asombro, shock, "
        f"magia y miedo detrás de {titulo}. ¿Te esperabas este secreto oculto? Comenta abajo."
    )
    badge = (portada_texto or canal.replace("-", " ").strip().upper() or "DATO CLAVE").upper()
    return {
        "title": titulo,
        "channel": canal,
        "duration_estimate_sec": 25,
        "voice": {
            "provider": "elevenlabs",
            "voice_id": "IKne3meq5aSn9XLyUdCD",
            "model_id": "eleven_flash_v2_5",
            "rate": "+12%",
        },
        "scenes": [
            _construir_escena(
                "hook_01",
                "Gancho visual con personaje cartoon editorial",
                hook,
                {
                    "character": "profesor",
                    "backdrop": "RadialSunburstBackdrop",
                    "palette": "amber_burst",
                    "hud": "StoryStateHUD",
                    "keyframe_second": 2.0,
                },
            ),
            _construir_escena(
                "development_02",
                "Explicación dinámica con re-gancho y cierre participativo",
                dev,
                {
                    "character": "cientifico",
                    "backdrop": "VersusSplitBackdrop",
                    "palette": "cyan_versus",
                    "hud": "TearOffCalendar",
                    "keyframe_second": 15.0,
                },
            ),
        ],
        "thumbnail": {
            "badge": badge,
            "headline": titulo.upper(),
            "expression": "sorprendido",
        },
    }


def generar_render_mjs(slug: str, estudio: str) -> str:
    return f"""import {{createRequire}} from 'node:module';
import {{fileURLToPath}} from 'node:url';
import {{execFileSync}} from 'node:child_process';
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

const projectMetaPath = path.join(here, 'project.json');
const projectMeta = fsSync.existsSync(projectMetaPath)
  ? JSON.parse(fsSync.readFileSync(projectMetaPath, 'utf-8'))
  : {{format: 'vertical'}};
const projectEsHorizontal = String(projectMeta.format || '').toLowerCase() === 'horizontal';

const isStillOnly = process.argv.includes('--stills') || process.argv.includes('--preview');
const isThumbnailOnly = process.argv.includes('--thumbnail');
const isBoth = process.argv.includes('--both') || process.argv.includes('--aspect=both');
const isHorizontalFlag = process.argv.includes('--horizontal');

const wantsHorizontal = isBoth || isHorizontalFlag || projectEsHorizontal;
const wantsVertical = isBoth || (!isHorizontalFlag && !projectEsHorizontal);

const chromiumOptions = {{gl: 'angle'}};

console.log('📦 [Proyecto {slug}] Empaquetando composición Remotion...');
const serveUrl = await bundle({{
  entryPoint: path.join(here, 'src', 'index.tsx'),
  publicDir: path.join(here, 'public'),
  webpackOverride: (config) => {{
    const repoRoot = path.resolve(studio, '..');
    config.resolve.modules = [path.join(remotion, 'node_modules'), 'node_modules'];
    config.resolve.alias = {{
      ...(config.resolve.alias || {{}}),
      'shared-art-hybrid': path.join(repoRoot, 'video-studio-hybrid', 'shared-art-hybrid'),
      'shared-art-3d': path.join(repoRoot, 'video-studio-3d', 'shared-art-3d'),
      'shared-art': path.join(repoRoot, 'video-studio-2d', 'shared-art'),
      'brand-private': path.join(repoRoot, 'studio-shared', 'assets', 'brand-private'),
    }};
    return config;
  }},
}});

async function renderThumbnails() {{
  let defaultThumb = null;
  if (wantsVertical) {{
    const compV = await selectComposition({{serveUrl, id: 'ThumbnailVertical', chromiumOptions}});
    const outV = path.join(rendersDir, 'miniatura-vertical.png');
    await renderStill({{serveUrl, composition: compV, output: outV, frame: 0, imageFormat: 'png', chromiumOptions}});
    defaultThumb = outV;
    console.log('✅ Miniatura vertical generada en:', outV);
  }}
  if (wantsHorizontal) {{
    const compH = await selectComposition({{serveUrl, id: 'ThumbnailHorizontal', chromiumOptions}});
    const outH = path.join(rendersDir, 'miniatura-horizontal.png');
    await renderStill({{serveUrl, composition: compH, output: outH, frame: 0, imageFormat: 'png', chromiumOptions}});
    if (!defaultThumb) defaultThumb = outH;
    console.log('✅ Miniatura horizontal generada en:', outH);
  }}
  if (defaultThumb) {{
    const aliasThumb = path.join(rendersDir, 'thumbnail.png');
    await fs.copyFile(defaultThumb, aliasThumb);
  }}
}}

if (isThumbnailOnly) {{
  console.log('🖼️ Renderizando miniatura(s) oficial(es)...');
  await renderThumbnails();
}} else if (isStillOnly) {{
  console.log('📸 Renderizando capturas de previsualización (stills + contact-sheet)...');
  const mainId = wantsVertical ? 'MainVertical' : 'MainHorizontal';
  const comp = await selectComposition({{serveUrl, id: mainId, chromiumOptions}});

  let frames = [30, 90, 180, Math.max(210, comp.durationInFrames - 30)];
  const tlPath = path.join(here, 'src', 'timeline.json');
  if (fsSync.existsSync(tlPath)) {{
    const tl = JSON.parse(fsSync.readFileSync(tlPath, 'utf-8'));
    if (Array.isArray(tl.scenes) && tl.scenes.length > 0) {{
      frames = tl.scenes.map((sc) => Math.max(0, Math.round((sc.start || 0) + (sc.frames || 60) * 0.5)));
    }}
  }}

  const stillPaths = [];
  for (let i = 0; i < frames.length; i++) {{
    const f = Math.min(frames[i], Math.max(0, comp.durationInFrames - 1));
    const stillPath = path.join(previewsDir, `preview_beat_${{i + 1}}.png`);
    await renderStill({{
      serveUrl,
      composition: comp,
      output: stillPath,
      frame: f,
      imageFormat: 'png',
      chromiumOptions,
    }});
    stillPaths.push(stillPath);
    console.log(`✅ Preview frame ${{f}} -> ${{stillPath}}`);
  }}

  if (stillPaths.length > 0) {{
    const cols = stillPaths.length <= 2 ? stillPaths.length : 2;
    const rows = Math.ceil(stillPaths.length / cols);
    const contactPath = path.join(rendersDir, 'contact-sheet.jpg');
    try {{
      const args = ['-y'];
      for (const p of stillPaths) args.push('-i', p);
      const scaleChains = stillPaths.map((_, idx) => `[${{idx}}:v]scale=540:-1[v${{idx}}]`).join(';');
      const concatInputs = stillPaths.map((_, idx) => `[v${{idx}}]`).join('');
      const filter =
        stillPaths.length === 1
          ? '[0:v]scale=720:-1[out]'
          : `${{scaleChains}};${{concatInputs}}concat=n=${{stillPaths.length}}:v=1:a=0,tile=${{cols}}x${{rows}}[out]`;
      args.push('-filter_complex', filter, '-map', '[out]', '-q:v', '3', contactPath);
      execFileSync('ffmpeg', args, {{stdio: 'inherit'}});
      console.log('✅ Hoja de contactos generada en:', contactPath);
    }} catch (err) {{
      console.warn('⚠️ No se pudo ensamblar contact-sheet.jpg con ffmpeg:', err.message);
    }}
  }}

  await renderThumbnails();
}} else {{
  console.log('🎬 Renderizando Video Completo Master...');
  const masterPath = path.resolve(studio, '../scripts/masterizar_audio_video.py');

  async function renderAndMaster(compId, outVideoPath, qaJsonPath) {{
    const comp = await selectComposition({{serveUrl, id: compId, chromiumOptions}});
    await renderMedia({{
      serveUrl,
      composition: comp,
      outputLocation: outVideoPath,
      codec: 'h264',
      crf: 18,
      chromiumOptions,
    }});
    console.log('✅ Video final completado en:', outVideoPath);
    if (fsSync.existsSync(masterPath)) {{
      console.log('🔊 Ejecutando masterización EBU R128 y QA de audio...');
      execFileSync('python3', [masterPath, '--video', outVideoPath, '--reporte', qaJsonPath], {{stdio: 'inherit'}});
    }}
  }}

  if (wantsVertical) {{
    await renderAndMaster(
      'MainVertical',
      path.join(rendersDir, '{slug}.mp4'),
      path.join(rendersDir, 'qa_audio.json'),
    );
  }}
  if (wantsHorizontal) {{
    const horizName = wantsVertical ? '{slug}-horizontal.mp4' : '{slug}.mp4';
    const horizQa = wantsVertical ? 'qa_audio_horizontal.json' : 'qa_audio.json';
    await renderAndMaster(
      'MainHorizontal',
      path.join(rendersDir, horizName),
      path.join(rendersDir, horizQa),
    );
  }}

  await renderThumbnails();
}}
"""


def generar_main_3d_tsx(titulo: str) -> str:
    return """import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {
  AmbientEnvironment3D,
  CommercialPodium3D,
  PresenterCharacter3D,
  StudioStage3D,
  getDynamicAtmosphere3D,
} from 'shared-art-3d';
import timelineData from './timeline.json';

type TimelineWord = {
  word: string;
  start: number;
  end: number;
};

type TimelineScene = {
  scene_id?: string;
  id?: string;
  beat?: string;
  dialogue?: string;
  start: number;
  frames: number;
  words?: TimelineWord[];
  audio?: string | null;
};

type TimelineDoc = {
  title?: string;
  fps?: number;
  durationInFrames?: number;
  bgm?: string | null;
  scenes?: TimelineScene[];
};

const timeline = timelineData as TimelineDoc;

const KineticSubtitles3D: React.FC<{
  words: TimelineWord[];
  width: number;
  height: number;
}> = ({ words, width, height }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!words || words.length === 0) return null;

  const time = f / fps;
  let activeIdx = words.findIndex((w) => time >= w.start && time < w.end);
  if (activeIdx < 0) {
    const nextIdx = words.findIndex((w) => w.start > time);
    activeIdx = nextIdx < 0 ? words.length - 1 : Math.max(0, nextIdx - 1);
  }

  const groupSize = 4;
  const groupIdx = Math.floor(activeIdx / groupSize);
  const slice = words.slice(groupIdx * groupSize, (groupIdx + 1) * groupSize);
  const isVertical = height >= width;

  return (
    <div
      style={{
        position: 'absolute',
        top: isVertical ? '14%' : '10%',
        left: '8%',
        right: '8%',
        display: 'flex',
        justifyContent: 'center',
        flexWrap: 'wrap',
        gap: '12px',
        pointerEvents: 'none',
        textAlign: 'center',
        zIndex: 20,
      }}
    >
      {slice.map((item, idx) => {
        const globalIdx = groupIdx * groupSize + idx;
        const isCurrent = globalIdx === activeIdx;
        return (
          <span
            key={`${item.word}-${globalIdx}`}
            style={{
              fontFamily: 'system-ui, -apple-system, sans-serif',
              fontSize: isVertical ? 48 : 44,
              fontWeight: isCurrent ? 900 : 600,
              color: isCurrent ? '#fbbf24' : 'rgba(241, 245, 249, 0.78)',
              textShadow: isCurrent
                ? '0 4px 24px rgba(251, 191, 36, 0.4), 0 4px 12px rgba(0, 0, 0, 0.9)'
                : '0 3px 12px rgba(0, 0, 0, 0.85)',
              transform: isCurrent ? 'scale(1.06)' : 'scale(1)',
              letterSpacing: '-0.02em',
              display: 'inline-block',
            }}
          >
            {item.word}
          </span>
        );
      })}
    </div>
  );
};

export const MainContent: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const atmo = getDynamicAtmosphere3D('science', 'hook');
  const scenes: TimelineScene[] = timeline.scenes || [];

  const activeScene = scenes.find(
    (sc) => frame >= sc.start && frame < sc.start + sc.frames,
  );
  const localFrame = activeScene ? frame - activeScene.start : frame;
  const activeWords = activeScene?.words || [];
  const isSpeaking =
    activeWords.length > 0
      ? activeWords.some((w) => {
          const sec = localFrame / fps;
          return sec >= w.start && sec <= w.end;
        })
      : frame >= 45;

  const bgmVolume = (gf: number): number => {
    const sc = scenes.find((s) => gf >= s.start && gf < s.start + s.frames);
    if (!sc || !sc.words || sc.words.length === 0) return 0.34;
    const sec = (gf - sc.start) / fps;
    const speaking = sc.words.some((w) => sec >= w.start && sec <= w.end);
    return speaking ? 0.20 : 0.34;
  };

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
          pose={isSpeaking ? 'talk' : 'idle'}
          mood="curious"
        />
      </StudioStage3D>

      {scenes.map((sc, idx) => (
        <Sequence
          key={sc.scene_id || sc.id || `scene-${idx}`}
          from={sc.start}
          durationInFrames={Math.max(1, sc.frames)}
        >
          {sc.audio ? <Audio src={staticFile(sc.audio)} volume={0.96} /> : null}
          <KineticSubtitles3D words={sc.words || []} width={width} height={height} />
        </Sequence>
      ))}

      {timeline.bgm ? (
        <Audio src={staticFile(timeline.bgm)} volume={bgmVolume} />
      ) : null}
    </AbsoluteFill>
  );
};
"""


def generar_thumbnail_3d_tsx(titulo: str, portada_texto: str | None = None) -> str:
    badge_json = json.dumps((portada_texto or "SECRETO 3D").strip().upper(), ensure_ascii=False)
    titulo_json = json.dumps(titulo.upper(), ensure_ascii=False)
    return f"""import React from 'react';
import {{ AbsoluteFill, useVideoConfig }} from 'remotion';
import {{ StudioStage3D, CommercialPodium3D, PresenterCharacter3D }} from 'shared-art-3d';

export const ThumbnailContent: React.FC = () => {{
  const {{ width, height }} = useVideoConfig();
  const isHorizontal = width > height;

  return (
    <AbsoluteFill style={{{{ width: '100%', height: '100%', position: 'relative', backgroundColor: '#0b0d14' }}}}>
      <StudioStage3D width={{width}} height={{height}} cameraPosition={{isHorizontal ? [0.9, 1.3, 4.9] : [0, 1.4, 4.6]}}>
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
          top: isHorizontal ? 96 : 140,
          left: isHorizontal ? 80 : 60,
          right: isHorizontal ? '42%' : 60,
          display: 'flex',
          flexDirection: 'column',
          alignItems: isHorizontal ? 'flex-start' : 'center',
          textAlign: isHorizontal ? 'left' : 'center',
          fontFamily: 'system-ui, -apple-system, sans-serif',
          zIndex: 10,
        }}}}
      >
        <span
          style={{{{
            backgroundColor: '#f59e0b',
            color: '#000',
            fontWeight: 900,
            fontSize: isHorizontal ? 38 : 42,
            padding: '8px 24px',
            borderRadius: 8,
            letterSpacing: 2,
            textTransform: 'uppercase',
          }}}}
        >
          {{{badge_json}}}
        </span>
        <h1
          style={{{{
            color: '#fff',
            fontSize: isHorizontal ? 64 : 72,
            fontWeight: 900,
            marginTop: 20,
            textShadow: '0 8px 32px rgba(0,0,0,0.8)',
            lineHeight: 1.1,
          }}}}
        >
          {{{titulo_json}}}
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
import timelineData from './timeline.json';

export const Root: React.FC = () => {{
  const durationInFrames = Math.max(
    90,
    Number((timelineData as {{durationInFrames?: number}}).durationInFrames || 450),
  );

  return (
    <>
      <Composition
        id="Main"
        component={{MainContent}}
        durationInFrames={{durationInFrames}}
        fps={{30}}
        width={{{width}}}
        height={{{height}}}
      />
      <Composition
        id="MainVertical"
        component={{MainContent}}
        durationInFrames={{durationInFrames}}
        fps={{30}}
        width={{1080}}
        height={{1920}}
      />
      <Composition
        id="MainHorizontal"
        component={{MainContent}}
        durationInFrames={{durationInFrames}}
        fps={{30}}
        width={{1920}}
        height={{1080}}
      />
      <Composition
        id="Thumbnail"
        component={{ThumbnailContent}}
        durationInFrames={{1}}
        fps={{30}}
        width={{{width}}}
        height={{{height}}}
      />
      <Composition
        id="ThumbnailVertical"
        component={{ThumbnailContent}}
        durationInFrames={{1}}
        fps={{30}}
        width={{1080}}
        height={{1920}}
      />
      <Composition
        id="ThumbnailHorizontal"
        component={{ThumbnailContent}}
        durationInFrames={{1}}
        fps={{30}}
        width={{1920}}
        height={{1080}}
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
import {{
  AbsoluteFill,
  Audio,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
}} from 'remotion';
import {{
  DynamicCameraRig2D,
  RadialSunburstBackdrop,
  StoryStateHUD,
  PersonajeEditorialModular,
  KiwiProgressBar,
  mouthOpenness,
}} from 'shared-art';
import timelineData from './timeline.json';

type TimelineWord = {{
  word: string;
  start: number;
  end: number;
}};

type TimelineScene = {{
  scene_id?: string;
  id?: string;
  beat?: string;
  dialogue?: string;
  start: number;
  frames: number;
  words?: TimelineWord[];
  audio?: string | null;
}};

type TimelineDoc = {{
  title?: string;
  fps?: number;
  durationInFrames?: number;
  bgm?: string | null;
  scenes?: TimelineScene[];
}};

const timeline = timelineData as TimelineDoc;

const KineticSubtitles2D: React.FC<{{
  words: TimelineWord[];
  width: number;
  height: number;
}}> = ({{ words, width, height }}) => {{
  const f = useCurrentFrame();
  const {{ fps }} = useVideoConfig();
  if (!words || words.length === 0) return null;

  const time = f / fps;
  let activeIdx = words.findIndex((w) => time >= w.start && time < w.end);
  if (activeIdx < 0) {{
    const nextIdx = words.findIndex((w) => w.start > time);
    activeIdx = nextIdx < 0 ? words.length - 1 : Math.max(0, nextIdx - 1);
  }}

  const groupSize = 4;
  const groupIdx = Math.floor(activeIdx / groupSize);
  const slice = words.slice(groupIdx * groupSize, (groupIdx + 1) * groupSize);
  const isVertical = height >= width;

  return (
    <div
      style={{{{
        position: 'absolute',
        bottom: isVertical ? '14%' : '10%',
        left: '7%',
        right: '7%',
        display: 'flex',
        justifyContent: 'center',
        flexWrap: 'wrap',
        gap: '12px',
        pointerEvents: 'none',
        textAlign: 'center',
        zIndex: 30,
      }}}}
    >
      {{slice.map((item, idx) => {{
        const globalIdx = groupIdx * groupSize + idx;
        const isCurrent = globalIdx === activeIdx;
        return (
          <span
            key={{`${{item.word}}-${{globalIdx}}`}}
            style={{{{
              fontFamily: 'system-ui, -apple-system, sans-serif',
              fontSize: isVertical ? 50 : 46,
              fontWeight: 900,
              color: isCurrent ? '#facc15' : '#ffffff',
              backgroundColor: isCurrent ? 'rgba(11, 13, 16, 0.86)' : 'rgba(11, 13, 16, 0.56)',
              padding: '6px 14px',
              borderRadius: 12,
              border: isCurrent ? '3px solid #0b0d10' : '2px solid rgba(11, 13, 16, 0.7)',
              textShadow: '0 3px 8px rgba(0, 0, 0, 0.75)',
              transform: isCurrent ? 'scale(1.07)' : 'scale(1)',
              display: 'inline-block',
            }}}}
          >
            {{item.word}}
          </span>
        );
      }})}}
    </div>
  );
}};

export const MainContent: React.FC = () => {{
  const frame = useCurrentFrame();
  const {{ fps, width, height, durationInFrames }} = useVideoConfig();
  const scenes: TimelineScene[] = timeline.scenes || [];

  const activeScene = scenes.find(
    (sc) => frame >= sc.start && frame < sc.start + sc.frames,
  );
  const localFrame = activeScene ? frame - activeScene.start : frame;
  const activeWords = activeScene?.words || [];
  const mouthOpen =
    activeWords.length > 0
      ? mouthOpenness(localFrame, fps, activeWords)
      : Math.abs(Math.sin(frame * 0.32)) * 0.75;

  const bgmVolume = (gf: number): number => {{
    const sc = scenes.find((s) => gf >= s.start && gf < s.start + s.frames);
    if (!sc || !sc.words || sc.words.length === 0) return 0.34;
    const sec = (gf - sc.start) / fps;
    const speaking = sc.words.some((w) => sec >= w.start && sec <= w.end);
    return speaking ? 0.20 : 0.34;
  }};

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
            mouthOpen={{mouthOpen}}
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

      {{scenes.map((sc, idx) => (
        <Sequence
          key={{sc.scene_id || sc.id || `scene-${{idx}}`}}
          from={{sc.start}}
          durationInFrames={{Math.max(1, sc.frames)}}
        >
          {{sc.audio ? <Audio src={{staticFile(sc.audio)}} volume={{0.96}} /> : null}}
          <KineticSubtitles2D words={{sc.words || []}} width={{width}} height={{height}} />
        </Sequence>
      ))}}

      {{timeline.bgm ? (
        <Audio src={{staticFile(timeline.bgm)}} volume={{bgmVolume}} />
      ) : null}}
    </AbsoluteFill>
  );
}};
"""


def generar_thumbnail_2d_tsx(titulo: str, canal: str, portada_texto: str | None = None) -> str:
    canal_badge = json.dumps(
        (portada_texto or canal.replace("-", " ").strip().upper() or "DATO CLAVE").upper(),
        ensure_ascii=False,
    )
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


def generar_prepare_py(slug: str, estudio: str = "2d") -> str:
    template = r'''#!/usr/bin/env python3
"""
Motor autónomo de voz, timeline y música para __SLUG__ (estudio __ESTUDIO__).

Soporta:
  - ElevenLabs vía backend/services/elevenlabs_gateway.py (con caché SHA-256 y failover a Edge-TTS)
  - Edge-TTS con WordBoundary (con fallback limpio a síntesis offline)
  - Audio externo / NotebookLM (--audio-externo <ruta>) segmentado por escena
  - Modo offline determinista (--sin-red) con wave/ffmpeg
  - Curación musical anti-repetición (buscar_audio.py) o pad procedural en score.wav
"""

from __future__ import annotations

import argparse
import asyncio
import glob
import hashlib
import json
import math
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDIO = HERE.parents[3] if len(HERE.parents) > 3 else HERE.parent
REPO_ROOT = STUDIO.parent
STORYBOARD = HERE / "storyboard.json"
ASSETS = HERE / "assets"
PUBLIC = HERE / "public"
SOURCE = HERE / "src"
CACHE_DIR = HERE / "audio_cache"
FPS = 30
SLUG = __SLUG_JSON__
ESTUDIO = __ESTUDIO_JSON__

for _d in (ASSETS, PUBLIC, SOURCE, CACHE_DIR):
    _d.mkdir(parents=True, exist_ok=True)


def has_ffmpeg() -> bool:
    return shutil.which("ffmpeg") is not None


def has_ffprobe() -> bool:
    return shutil.which("ffprobe") is not None


def get_duration(path: Path) -> float:
    if has_ffprobe():
        try:
            out = subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "csv=p=0",
                    str(path),
                ],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
            if out:
                return max(0.0, float(out))
        except Exception:
            pass
    if path.suffix.lower() == ".wav" and path.is_file():
        try:
            with wave.open(str(path), "rb") as w:
                fr = w.getframerate() or 24000
                return w.getnframes() / float(fr)
        except Exception:
            pass
    return 0.0


def proportional_words(text: str, total_dur: float) -> list[dict]:
    tokens = [t for t in (text or "").split() if t.strip()]
    if not tokens or total_dur <= 0:
        return []
    weights = [max(1, len(t)) for t in tokens]
    total_w = float(sum(weights))
    cursor = 0.0
    words: list[dict] = []
    for tok, w in zip(tokens, weights):
        dur_w = total_dur * (w / total_w)
        start = round(cursor, 3)
        end = round(min(total_dur, cursor + dur_w), 3)
        if end <= start:
            end = round(start + 0.05, 3)
        words.append({"word": tok, "start": start, "end": end})
        cursor += dur_w
    return words


def _write_synthetic_speech_wav(wav_path: Path, duration_sec: float, sr: int = 24000) -> None:
    total_samples = max(1, int(math.ceil(duration_sec * sr)))
    fade_samples = min(int(0.03 * sr), total_samples // 4)
    buf = bytearray()
    for i in range(total_samples):
        t = i / sr
        env = 0.28 + 0.22 * math.sin(2.0 * math.pi * 3.5 * t)
        if fade_samples > 0:
            if i < fade_samples:
                env *= i / fade_samples
            elif i > total_samples - fade_samples:
                env *= (total_samples - i) / fade_samples
        sample = env * (
            0.55 * math.sin(2.0 * math.pi * 185.0 * t)
            + 0.30 * math.sin(2.0 * math.pi * 370.0 * t)
        )
        pcm = max(-32767, min(32767, int(sample * 32767)))
        buf.extend(struct.pack("<h", pcm))

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(buf))


def synthesize_offline(scene_id: str, text: str) -> dict:
    tokens = [t for t in (text or "").split() if t.strip()]
    target_dur = max(2.5, (len(tokens) / 2.6) if tokens else 2.5)

    if has_ffmpeg():
        target_mp3 = PUBLIC / f"{scene_id}.mp3"
        tmp_wav = PUBLIC / f"{scene_id}.tmp_offline.wav"
        _write_synthetic_speech_wav(tmp_wav, target_dur, sr=24000)
        try:
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(tmp_wav),
                    "-acodec",
                    "libmp3lame",
                    "-ar",
                    "44100",
                    "-ac",
                    "2",
                    "-b:a",
                    "192k",
                    str(target_mp3),
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )
            actual_dur = get_duration(target_mp3) or target_dur
            audio_name = target_mp3.name
        finally:
            tmp_wav.unlink(missing_ok=True)
    else:
        target_wav = PUBLIC / f"{scene_id}.wav"
        _write_synthetic_speech_wav(target_wav, target_dur, sr=24000)
        actual_dur = get_duration(target_wav) or target_dur
        audio_name = target_wav.name

    words = proportional_words(text, actual_dur)
    return {
        "duration": round(actual_dur, 3),
        "words": words,
        "audio": audio_name,
        "provider": "offline",
    }


def _alignment_to_words(alignment: dict, text: str, duration: float) -> list[dict]:
    chars = alignment.get("characters") or []
    starts = alignment.get("character_start_times_seconds") or []
    ends = alignment.get("character_end_times_seconds") or []
    words: list[dict] = []
    cur_w: list[str] = []
    w_start: float | None = None
    prev_e = 0.0
    for ch, s, e in zip(chars, starts, ends):
        if str(ch).isspace():
            if cur_w:
                words.append(
                    {
                        "word": "".join(cur_w),
                        "start": round(float(w_start or 0.0), 3),
                        "end": round(float(prev_e), 3),
                    }
                )
                cur_w, w_start = [], None
        else:
            if w_start is None:
                w_start = float(s)
            cur_w.append(str(ch))
            prev_e = float(e)
    if cur_w:
        words.append(
            {
                "word": "".join(cur_w),
                "start": round(float(w_start or 0.0), 3),
                "end": round(float(prev_e), 3),
            }
        )
    if not words and duration > 0:
        return proportional_words(text, duration)
    return words


def synthesize_elevenlabs(scene_id: str, text: str, voice_cfg: dict) -> dict | None:
    backend_dir = str(STUDIO / "backend")
    if backend_dir not in sys.path:
        sys.path.insert(0, backend_dir)
    try:
        from services.elevenlabs_gateway import get_elevenlabs_gateway
    except Exception as exc:
        print(f"⚠️ No se pudo importar elevenlabs_gateway ({exc}); fallback a edge-tts.")
        return None

    gw = get_elevenlabs_gateway()
    if not gw.has_keys():
        print("⚠️ Sin claves de ElevenLabs configuradas; fallback a edge-tts.")
        return None

    voice_id = str(voice_cfg.get("voice_id") or gw.default_voice_id)
    model_id = str(voice_cfg.get("model_id") or gw.default_model)
    rate = str(voice_cfg.get("rate") or "+10%")
    key = hashlib.sha256(
        json.dumps([text, "elevenlabs", voice_id, model_id, rate], sort_keys=True).encode("utf-8")
    ).hexdigest()

    target = PUBLIC / f"{scene_id}.mp3"
    cache_file = CACHE_DIR / f"{scene_id}.json"
    if target.exists() and cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if cached.get("key") == key and target.stat().st_size > 1000:
                cached["audio"] = target.name
                return cached
        except Exception:
            pass

    partial = target.with_suffix(".partial.mp3")
    try:
        res = gw.synthesize_with_failover(text, voice_id, model_id)
        partial.write_bytes(res["audio_bytes"])
        seconds = get_duration(partial)
        if seconds <= 0:
            raise RuntimeError("Audio ElevenLabs con duración 0")
        words = _alignment_to_words(res.get("alignment") or {}, text, seconds)
        partial.replace(target)
        data = {
            "key": key,
            "duration": round(seconds, 3),
            "words": words,
            "audio": target.name,
            "provider": "elevenlabs",
            "account_used": res.get("account_used"),
        }
        cache_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return data
    except Exception as exc:
        partial.unlink(missing_ok=True)
        print(f"⚠️ ElevenLabs falló en '{scene_id}' ({exc}); fallback a edge-tts.")
        return None


def _import_edge_tts():
    try:
        import edge_tts  # type: ignore
        return edge_tts
    except ImportError:
        for site_dir in glob.glob(str(STUDIO / "backend/.venv/lib/python*/site-packages")):
            if site_dir not in sys.path:
                sys.path.insert(0, site_dir)
        try:
            import edge_tts  # type: ignore
            return edge_tts
        except ImportError:
            return None


async def _run_edge_tts_stream(edge_tts_mod, text: str, voice: str, rate: str, out_path: Path) -> list[dict]:
    words: list[dict] = []
    tts = edge_tts_mod.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    with out_path.open("wb") as stream:
        async for chunk in tts.stream():
            ctype = chunk.get("type")
            if ctype == "audio" and chunk.get("data"):
                stream.write(chunk["data"])
            elif ctype == "WordBoundary":
                ctext = (chunk.get("text") or "").strip()
                coffset = float(chunk.get("offset") or 0.0)
                cduration = float(chunk.get("duration") or 0.0)
                if ctext:
                    words.append(
                        {
                            "word": ctext,
                            "start": round(coffset / 1e7, 3),
                            "end": round((coffset + cduration) / 1e7, 3),
                        }
                    )
    return words


def synthesize_edge_tts(scene_id: str, text: str, voice_cfg: dict) -> dict:
    edge_tts_mod = _import_edge_tts()
    if edge_tts_mod is None:
        print(f"⚠️ edge_tts no está disponible para '{scene_id}'; usando síntesis offline.")
        return synthesize_offline(scene_id, text)

    raw_voice = str(voice_cfg.get("voice") or voice_cfg.get("voice_id") or "")
    base_voice = raw_voice if raw_voice.startswith("es-") else "es-ES-AlvaroNeural"
    rate = str(voice_cfg.get("rate") or "+10%")
    key = hashlib.sha256(
        json.dumps([text, "edge-tts", base_voice, rate], sort_keys=True).encode("utf-8")
    ).hexdigest()

    target = PUBLIC / f"{scene_id}.mp3"
    cache_file = CACHE_DIR / f"{scene_id}.json"
    if target.exists() and cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if cached.get("key") == key and target.stat().st_size > 1000:
                cached["audio"] = target.name
                return cached
        except Exception:
            pass

    partial = target.with_suffix(".partial.mp3")
    try:
        words = asyncio.run(_run_edge_tts_stream(edge_tts_mod, text, base_voice, rate, partial))
        seconds = get_duration(partial)
        if seconds <= 0 or not partial.exists() or partial.stat().st_size == 0:
            raise RuntimeError("Audio Edge-TTS vacío o sin duración")
        if not words:
            words = proportional_words(text, seconds)
        partial.replace(target)
        data = {
            "key": key,
            "duration": round(seconds, 3),
            "words": words,
            "audio": target.name,
            "provider": "edge-tts",
        }
        cache_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return data
    except Exception as exc:
        partial.unlink(missing_ok=True)
        print(f"⚠️ Edge-TTS falló en '{scene_id}' ({exc}); usando síntesis offline.")
        return synthesize_offline(scene_id, text)


def _try_whisper_words(audio_path: Path) -> list[dict] | None:
    if not shutil.which("whisper"):
        return None
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            subprocess.run(
                [
                    "whisper",
                    str(audio_path),
                    "--model",
                    "base",
                    "--language",
                    "es",
                    "--word_timestamps",
                    "True",
                    "--output_format",
                    "json",
                    "--output_dir",
                    tmpdir,
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
                timeout=120,
            )
            json_out = Path(tmpdir) / f"{audio_path.stem}.json"
            if not json_out.is_file():
                return None
            payload = json.loads(json_out.read_text(encoding="utf-8"))
            words: list[dict] = []
            for seg in payload.get("segments", []):
                for w in seg.get("words", []):
                    tok = str(w.get("word") or "").strip()
                    if tok:
                        words.append(
                            {
                                "word": tok,
                                "start": round(float(w.get("start", 0.0)), 3),
                                "end": round(float(w.get("end", 0.0)), 3),
                            }
                        )
            return words or None
    except Exception:
        return None


def _allocate_external_durations(dialogues: list[str], total_dur: float) -> list[float]:
    n = len(dialogues)
    if n == 0:
        return []
    weights = [max(1, len(d.strip())) for d in dialogues]
    total_w = float(sum(weights))
    if total_dur >= n * 2.5:
        durs = [total_dur * (w / total_w) for w in weights]
        fixed = [False] * n
        while True:
            changed = False
            for i, d in enumerate(durs):
                if not fixed[i] and d < 2.5:
                    durs[i] = 2.5
                    fixed[i] = True
                    changed = True
            if not changed:
                break
            rem_dur = max(0.0, total_dur - sum(d for i, d in enumerate(durs) if fixed[i]))
            rem_w = float(sum(w for i, w in enumerate(weights) if not fixed[i]))
            if rem_w > 0:
                for i in range(n):
                    if not fixed[i]:
                        durs[i] = rem_dur * (weights[i] / rem_w)
        return durs
    return [total_dur * (w / total_w) for w in weights]


def process_external_audio(external_path: Path, scenes: list[dict]) -> list[dict]:
    if not external_path.is_file():
        raise FileNotFoundError(f"Audio externo no encontrado: {external_path}")
    if not has_ffmpeg():
        raise RuntimeError("ffmpeg es obligatorio para procesar --audio-externo")

    master_mp3 = PUBLIC / "notebooklm_master.mp3"
    norm_cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(external_path),
        "-vn",
        "-acodec",
        "libmp3lame",
        "-ar",
        "44100",
        "-ac",
        "2",
        "-b:a",
        "192k",
        "-af",
        "loudnorm=I=-16:TP=-1.5:LRA=11",
        str(master_mp3),
    ]
    proc = subprocess.run(norm_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if proc.returncode != 0 or not master_mp3.exists():
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(external_path),
                "-vn",
                "-acodec",
                "libmp3lame",
                "-ar",
                "44100",
                "-ac",
                "2",
                "-b:a",
                "192k",
                str(master_mp3),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )

    total_dur = get_duration(master_mp3)
    if total_dur <= 0:
        raise RuntimeError(f"Duración inválida en audio maestro: {master_mp3}")

    dialogues = [str(sc.get("dialogue") or sc.get("text") or "") for sc in scenes]
    slice_durs = _allocate_external_durations(dialogues, total_dur)

    results: list[dict] = []
    offset = 0.0
    for idx, (sc, dialogue, slice_dur) in enumerate(zip(scenes, dialogues, slice_durs)):
        scene_id = str(sc.get("scene_id") or sc.get("id") or f"scene_{idx:02d}")
        scene_mp3 = PUBLIC / f"{scene_id}.mp3"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-ss",
                f"{offset:.3f}",
                "-t",
                f"{max(0.1, slice_dur):.3f}",
                "-i",
                str(master_mp3),
                "-acodec",
                "libmp3lame",
                "-ar",
                "44100",
                "-ac",
                "2",
                "-b:a",
                "192k",
                str(scene_mp3),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        actual_dur = get_duration(scene_mp3) or slice_dur
        words = _try_whisper_words(scene_mp3) or proportional_words(dialogue, actual_dur)
        results.append(
            {
                "duration": round(actual_dur, 3),
                "words": words,
                "audio": scene_mp3.name,
                "provider": "external",
            }
        )
        offset += slice_dur
    return results


def _generate_procedural_pad(out_wav: Path, total_seconds: float, sr: int = 32000) -> None:
    dur = max(2.5, total_seconds)
    count = int(math.ceil(dur * sr))
    fade_samples = min(int(0.5 * sr), count // 4)
    buf = bytearray()
    for i in range(count):
        t = i / sr
        env = 1.0
        if fade_samples > 0:
            if i < fade_samples:
                env = i / fade_samples
            elif i > count - fade_samples:
                env = (count - i) / fade_samples
        val = env * (
            0.018 * math.sin(2.0 * math.pi * 110.0 * t)
            + 0.012 * math.sin(2.0 * math.pi * 164.81 * t)
            + 0.008 * math.sin(2.0 * math.pi * 220.0 * t)
        )
        pcm = max(-32767, min(32767, int(val * 32767)))
        buf.extend(struct.pack("<hh", pcm, pcm))

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(buf))


def prepare_bgm(titulo: str, dialogues: list[str], total_seconds: float) -> str | None:
    buscar_script = STUDIO / "scripts" / "buscar_audio.py"
    historia = f"{titulo}. " + " ".join(d for d in dialogues if d)
    if buscar_script.is_file():
        try:
            proc = subprocess.run(
                [
                    sys.executable,
                    str(buscar_script),
                    "--historia",
                    historia,
                    "--evitar-recientes",
                    "--json",
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                payload = json.loads(proc.stdout)
                tracks = payload.get("musica_recomendada_fresca") or []
                if tracks:
                    rel_file = str(tracks[0].get("file") or "")
                    if rel_file:
                        candidates = [
                            STUDIO / "assets" / rel_file,
                            STUDIO.parent / "studio-shared" / "assets" / rel_file,
                        ]
                        for cand in candidates:
                            if cand.is_file():
                                dest = PUBLIC / "score.mp3"
                                if cand.suffix.lower() == ".mp3" or not has_ffmpeg():
                                    shutil.copy2(cand, dest)
                                else:
                                    subprocess.run(
                                        [
                                            "ffmpeg",
                                            "-y",
                                            "-i",
                                            str(cand),
                                            "-acodec",
                                            "libmp3lame",
                                            "-ar",
                                            "44100",
                                            "-ac",
                                            "2",
                                            "-b:a",
                                            "192k",
                                            str(dest),
                                        ],
                                        stdout=subprocess.DEVNULL,
                                        stderr=subprocess.DEVNULL,
                                        check=True,
                                    )
                                return "score.mp3"
        except Exception as exc:
            print(f"⚠️ Curador musical falló ({exc}); usando pad procedural.")

    score_wav = PUBLIC / "score.wav"
    _generate_procedural_pad(score_wav, total_seconds)
    return "score.wav"


def _fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hours = ms_total // 3_600_000
    minutes = (ms_total % 3_600_000) // 60_000
    secs = (ms_total % 60_000) // 1_000
    ms = ms_total % 1_000
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def write_subtitles_srt(scenes_tl: list[dict], srt_path: Path) -> None:
    blocks: list[str] = []
    cue_idx = 1
    for sc in scenes_tl:
        scene_offset = float(sc.get("start", 0)) / FPS
        words = sc.get("words") or []
        if words:
            chunk_size = 4
            for i in range(0, len(words), chunk_size):
                chunk = words[i : i + chunk_size]
                t_start = scene_offset + float(chunk[0].get("start", 0.0))
                t_end = scene_offset + float(chunk[-1].get("end", 0.0))
                if t_end <= t_start:
                    t_end = t_start + 0.5
                text_line = " ".join(str(w.get("word", "")).strip() for w in chunk if str(w.get("word", "")).strip())
                if text_line:
                    blocks.append(f"{cue_idx}\n{_fmt_srt_time(t_start)} --> {_fmt_srt_time(t_end)}\n{text_line}\n")
                    cue_idx += 1
        else:
            dialogue = str(sc.get("dialogue") or sc.get("text") or "").strip()
            if dialogue:
                t_start = scene_offset
                t_end = scene_offset + max(0.5, float(sc.get("frames", 75)) / FPS)
                blocks.append(f"{cue_idx}\n{_fmt_srt_time(t_start)} --> {_fmt_srt_time(t_end)}\n{dialogue}\n")
                cue_idx += 1

    srt_path.write_text("\n".join(blocks), encoding="utf-8")


def _find_applio_root() -> Path | None:
    for candidate in (REPO_ROOT / "Applio", REPO_ROOT / "studio-shared" / "tools" / "Applio"):
        if (candidate / "core.py").is_file():
            return candidate
    return None


def list_applio_models() -> dict[str, dict[str, str]]:
    """Descubre dinámicamente modelos RVC v2 locales (.pth + .index) sin hardcodear voces privadas."""
    root = _find_applio_root()
    if root is None:
        return {}
    logs_dir = root / "logs"
    if not logs_dir.is_dir():
        return {}
    found: dict[str, dict[str, str]] = {}
    for entry in sorted(logs_dir.iterdir()):
        if not entry.is_dir():
            continue
        pths = [
            p for p in sorted(entry.glob("*.pth"))
            if not re.match(r"^[GD]_\d+\.pth$", p.name)
        ]
        if not pths:
            continue
        best_pth = pths[-1]
        idxs = sorted(entry.glob("*.index"))
        found[entry.name] = {
            "pth": str(best_pth),
            "index": str(idxs[-1]) if idxs else "",
            "dir": str(entry),
        }
    return found


def synthesize_applio(
    scene_id: str,
    text: str,
    voice_cfg: dict,
    model_name: str | None = None,
    pitch: int = 0,
    index_rate: float = 0.35,
    protect: float = 0.48,
    volume_envelope: float = 0.25,
    f0_method: str = "fcpe",
    formant_timbre: float | None = None,
) -> dict | None:
    """Genera voz base gratuita con Edge-TTS (con marcas por palabra) y convierte el timbre localmente con Applio RVC v2."""
    applio_root = _find_applio_root()
    models = list_applio_models()
    if applio_root is None or not models:
        print(f"⚠️ Applio o modelos locales no encontrados para '{scene_id}'; fallback a edge-tts.")
        return None

    chosen = (model_name or str(voice_cfg.get("applio_model") or "")).strip()
    if chosen not in models:
        if chosen:
            print(f"⚠️ Modelo Applio '{chosen}' no encontrado (disponibles: {', '.join(models.keys())}).")
        chosen = next(iter(models.keys()))

    model_info = models[chosen]
    base_cfg = dict(voice_cfg)
    base_cfg.setdefault("edge_voice", "es-CL-LorenzoNeural")
    base_cfg.setdefault("rate", "+12%")
    base_nar = synthesize_edge_tts(scene_id, text, base_cfg)
    if not base_nar or not base_nar.get("audio"):
        return base_nar

    base_audio = PUBLIC / str(base_nar["audio"])
    py_bin = applio_root / ".venv" / "bin" / "python"
    if not py_bin.is_file():
        py_bin = Path(sys.executable)

    # Pre-acondicionamiento anti-saturación + de-esser antes de Applio (evita siseo en las S)
    pre_clean = PUBLIC / f"{scene_id}_pre_applio.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(base_audio),
        "-ar", "40000", "-ac", "1",
        "-af", (
            "highpass=f=85,"
            "equalizer=f=6800:width_type=q:width=1.4:g=-6,"
            "equalizer=f=8500:width_type=q:width=1.5:g=-5,"
            "lowpass=f=11500,"
            "acompressor=threshold=-20dB:ratio=2.2:attack=10:release=120,"
            "volume=-6dB,alimiter=limit=-6.0dB:attack=5:release=50"
        ),
        str(pre_clean),
    ], check=False)
    infer_input = pre_clean if pre_clean.is_file() and pre_clean.stat().st_size > 512 else base_audio

    out_converted = PUBLIC / f"{scene_id}_applio_raw.wav"
    cmd = [
        str(py_bin),
        str(applio_root / "core.py"),
        "infer",
        "--input-path", str(infer_input),
        "--output-path", str(out_converted),
        "--pth-path", model_info["pth"],
        "--index-path", model_info["index"],
        "--pitch", str(pitch),
        "--index-rate", str(index_rate),
        "--protect", str(protect),
        "--volume-envelope", str(volume_envelope),
        "--f0-method", str(f0_method),
        "--embedder-model", "contentvec",
        "--export-format", "WAV",
    ]
    if formant_timbre is not None:
        cmd += ["--formant-shifting", "--formant-qfrency", "1.0", "--formant-timbre", str(formant_timbre)]
    res = subprocess.run(cmd, cwd=str(applio_root), capture_output=True, text=True)
    if pre_clean.is_file():
        pre_clean.unlink(missing_ok=True)
    if res.returncode != 0 or not out_converted.is_file() or out_converted.stat().st_size < 512:
        print(f"⚠️ Applio falló en '{scene_id}': {(res.stderr or res.stdout)[-240:]}")
        return base_nar

    # Post-pulido suave (presencia cálida + de-esser ligero + normalización limpia sin saturación)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(out_converted),
        "-af", "equalizer=f=3200:width_type=q:width=1.2:g=1.5,equalizer=f=6800:width_type=q:width=1.5:g=-3,loudnorm=I=-18.5:TP=-2.0:LRA=8",
        "-c:a", "libmp3lame", "-q:a", "2",
        str(base_audio),
    ], check=True)
    out_converted.unlink(missing_ok=True)
    dur = get_duration(base_audio) or float(base_nar.get("duration") or 0.0)
    return {
        **base_nar,
        "duration": round(dur, 3),
        "provider": f"applio:{chosen}",
    }


def synthesize_cartesia(scene_id: str, text: str, voice_cfg: dict) -> dict | None:
    """Sintetiza vía CartesiaGateway (Sonic) con rotación multi-cuenta y caché."""
    try:
        sys.path.insert(0, str(REPO_ROOT / "video-studio-2d"))
        from backend.services.cartesia_gateway import CartesiaGateway
    except Exception as exc:
        print(f"⚠️ No se pudo importar CartesiaGateway ({exc}); fallback a edge-tts.")
        return None
    gw = CartesiaGateway()
    if not gw.has_keys:
        print("⚠️ Sin claves CARTESIA_API_KEY_* configuradas; fallback a edge-tts.")
        return None
    try:
        res = gw.synthesize_with_failover(
            text=text,
            voice_id=voice_cfg.get("cartesia_voice_id") or voice_cfg.get("voice_id") or None,
            model_id=voice_cfg.get("cartesia_model_id") or None,
            language=str(voice_cfg.get("language") or "es"),
        )
        out_mp3 = PUBLIC / f"{scene_id}.mp3"
        out_mp3.write_bytes(res["audio_bytes"])
        dur = get_duration(out_mp3) or max(2.5, len(text.split()) / 2.6)
        return {
            "audio": out_mp3.name,
            "duration": round(dur, 3),
            "words": proportional_words(text, dur),
            "provider": f"cartesia:{res['account']}",
        }
    except Exception as exc:
        print(f"⚠️ Cartesia falló en '{scene_id}' ({exc}); fallback a edge-tts.")
        return None


def synthesize_hume(scene_id: str, text: str, voice_cfg: dict) -> dict | None:
    """Sintetiza vía HumeGateway (Octave TTS) con rotación multi-cuenta y dirección emocional."""
    try:
        sys.path.insert(0, str(REPO_ROOT / "video-studio-2d"))
        from backend.services.hume_gateway import HumeGateway
    except Exception as exc:
        print(f"⚠️ No se pudo importar HumeGateway ({exc}); fallback a edge-tts.")
        return None
    gw = HumeGateway()
    if not gw.has_keys:
        print("⚠️ Sin claves HUME_API_KEY_* configuradas; fallback a edge-tts.")
        return None
    try:
        res = gw.synthesize_with_failover(
            text=text,
            voice_id=voice_cfg.get("hume_voice_id") or None,
            description=voice_cfg.get("style_prompt") or None,
        )
        out_mp3 = PUBLIC / f"{scene_id}.mp3"
        out_mp3.write_bytes(res["audio_bytes"])
        dur = get_duration(out_mp3) or max(2.5, len(text.split()) / 2.6)
        return {
            "audio": out_mp3.name,
            "duration": round(dur, 3),
            "words": proportional_words(text, dur),
            "provider": f"hume:{res['account']}",
        }
    except Exception as exc:
        print(f"⚠️ Hume AI falló en '{scene_id}' ({exc}); fallback a edge-tts.")
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description=f"Preparar voz, timeline y música para {SLUG} ({ESTUDIO}).")
    parser.add_argument(
        "--proveedor",
        choices=["auto", "elevenlabs", "cartesia", "hume", "edge-tts", "applio"],
        default="auto",
        help="Proveedor de voz TTS (default: auto desde storyboard.json)",
    )
    parser.add_argument(
        "--modelo-applio",
        default=None,
        help="Nombre de carpeta del modelo RVC v2 local dentro de Applio/logs/",
    )
    parser.add_argument(
        "--pitch-applio",
        type=int,
        default=0,
        help="Ajuste de tono en semitonos para Applio (-24 a 24, default: 0)",
    )
    parser.add_argument(
        "--index-rate",
        type=float,
        default=0.35,
        help="Influencia del archivo .index en Applio (0.0 a 1.0, default: 0.35)",
    )
    parser.add_argument(
        "--formant-timbre",
        type=float,
        default=None,
        help="Ajuste opcional de formante/timbre en Applio (ej. 1.06 para tono alegre/enérgico)",
    )
    parser.add_argument(
        "--listar-modelos-applio",
        action="store_true",
        help="Lista los modelos locales de Applio detectados en esta máquina y sale",
    )
    parser.add_argument(
        "--audio-externo",
        default=None,
        help="Ruta a archivo de audio externo (NotebookLM / locución externa)",
    )
    parser.add_argument(
        "--sin-red",
        action="store_true",
        help="Generar audio sintético determinista offline sin red",
    )
    args = parser.parse_args()

    if args.listar_modelos_applio:
        models = list_applio_models()
        if not models:
            print("No se detectaron modelos RVC v2 locales en Applio/logs/.")
        else:
            print("=== MODELOS LOCALES APPLIO DETECTADOS ===")
            for name, info in models.items():
                print(f"  - {name} | pth={Path(info['pth']).name} | index={Path(info['index']).name if info['index'] else 'N/A'}")
        return

    if not STORYBOARD.is_file():
        raise FileNotFoundError(f"No existe storyboard.json en {STORYBOARD}")

    storyboard = json.loads(STORYBOARD.read_text(encoding="utf-8"))
    titulo = str(storyboard.get("title") or SLUG)
    voice_cfg = storyboard.get("voice") or {}
    scenes = storyboard.get("scenes") or []

    provider = args.proveedor
    if provider == "auto":
        sb_prov = str(voice_cfg.get("provider") or "elevenlabs").strip().lower()
        provider = sb_prov if sb_prov in ("elevenlabs", "cartesia", "hume", "edge-tts", "applio") else "elevenlabs"

    print(f"🎙️ Preparando audio y timeline para {SLUG} ({ESTUDIO}) [proveedor={provider}]...")
    if args.audio_externo:
        narrations = process_external_audio(Path(args.audio_externo).expanduser().resolve(), scenes)
    elif args.sin_red:
        narrations = [
            synthesize_offline(
                str(sc.get("scene_id") or sc.get("id") or f"scene_{idx:02d}"),
                str(sc.get("dialogue") or sc.get("text") or ""),
            )
            for idx, sc in enumerate(scenes)
        ]
    else:
        narrations = []
        for idx, sc in enumerate(scenes):
            scene_id = str(sc.get("scene_id") or sc.get("id") or f"scene_{idx:02d}")
            dialogue = str(sc.get("dialogue") or sc.get("text") or "")
            nar = None
            if provider == "applio":
                nar = synthesize_applio(
                    scene_id,
                    dialogue,
                    voice_cfg,
                    model_name=args.modelo_applio,
                    pitch=args.pitch_applio,
                    index_rate=args.index_rate,
                    formant_timbre=args.formant_timbre,
                )
            elif provider == "cartesia":
                nar = synthesize_cartesia(scene_id, dialogue, voice_cfg)
            elif provider == "hume":
                nar = synthesize_hume(scene_id, dialogue, voice_cfg)
            elif provider == "elevenlabs":
                nar = synthesize_elevenlabs(scene_id, dialogue, voice_cfg)
            if nar is None:
                nar = synthesize_edge_tts(scene_id, dialogue, voice_cfg)
            narrations.append(nar)

    timeline_scenes: list[dict] = []
    current_frame = 0
    for idx, (sc, nar) in enumerate(zip(scenes, narrations)):
        scene_id = str(sc.get("scene_id") or sc.get("id") or f"scene_{idx:02d}")
        dur = float(nar.get("duration") or 0.0)
        frames = math.ceil(max(2.5, dur + 0.05) * FPS)
        timeline_scenes.append(
            {
                **sc,
                "scene_id": scene_id,
                "start": current_frame,
                "frames": frames,
                "words": nar.get("words") or [],
                "audio": nar.get("audio"),
            }
        )
        current_frame += frames

    dialogues = [str(sc.get("dialogue") or sc.get("text") or "") for sc in scenes]
    bgm_file = prepare_bgm(titulo, dialogues, current_frame / FPS)

    timeline_payload = {
        "title": titulo,
        "fps": FPS,
        "durationInFrames": current_frame,
        "bgm": bgm_file,
        "scenes": timeline_scenes,
    }
    txt = json.dumps(timeline_payload, ensure_ascii=False, indent=2) + "\n"
    (HERE / "timeline.json").write_text(txt, encoding="utf-8")
    (SOURCE / "timeline.json").write_text(txt, encoding="utf-8")
    write_subtitles_srt(timeline_scenes, HERE / "subtitles.srt")

    print(
        f"✅ Timeline listo: {len(timeline_scenes)} escenas, {current_frame} frames "
        f"({current_frame / FPS:.2f}s), bgm={bgm_file}"
    )


if __name__ == "__main__":
    main()
'''
    return (
        template.replace("__SLUG_JSON__", json.dumps(slug, ensure_ascii=False))
        .replace("__ESTUDIO_JSON__", json.dumps(estudio, ensure_ascii=False))
        .replace("__SLUG__", slug)
        .replace("__ESTUDIO__", estudio)
    )


def generar_timeline_inicial(storyboard_data: dict, titulo: str) -> dict:
    fps = 30
    scenes_out = []
    current_frame = 0
    for idx, sc in enumerate(storyboard_data.get("scenes", [])):
        scene_id = sc.get("scene_id") or sc.get("id") or f"scene_{idx:02d}"
        dialogue = str(sc.get("dialogue") or sc.get("text") or "")
        est_sec = max(5.0, len(dialogue.split()) / 2.6 + 0.05)
        frames = math.ceil(est_sec * fps)
        scenes_out.append(
            {
                **sc,
                "scene_id": scene_id,
                "start": current_frame,
                "frames": frames,
                "words": [],
                "audio": None,
            }
        )
        current_frame += frames

    return {
        "title": storyboard_data.get("title", titulo),
        "fps": fps,
        "durationInFrames": current_frame,
        "bgm": None,
        "scenes": scenes_out,
    }


def resolver_idea_recomendada(canal: str, numero_idea: int, base_dir: Path) -> dict:
    """Resuelve los metadatos de una idea recomendada (#N) desde las auditorías de la marca."""
    canal_slug = slugify_nombre(canal)
    auditorias_dir = base_dir / "Agencia_Principal" / "contexts" / "brands" / canal_slug / "auditorias"
    if not auditorias_dir.is_dir():
        raise FileNotFoundError(f"No existe el directorio de auditorías para la marca '{canal_slug}': {auditorias_dir}")

    auditor_script = (
        base_dir
        / "Agencia_Principal"
        / "skills"
        / "monetizacion-multiplataforma-canales"
        / "scripts"
        / "auditar_monetizacion.py"
    )
    if not auditor_script.is_file():
        auditor_script = (
            Path(__file__).resolve().parents[1]
            / "Agencia_Principal"
            / "skills"
            / "monetizacion-multiplataforma-canales"
            / "scripts"
            / "auditar_monetizacion.py"
        )

    import importlib.util

    spec = importlib.util.spec_from_file_location("auditar_monetizacion", auditor_script)
    if spec is None or spec.loader is None:
        raise ImportError(f"No se pudo cargar auditar_monetizacion desde {auditor_script}")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)

    ideas = modulo.extraer_ideas_recomendadas(auditorias_dir, marca_slug=canal_slug, repo_root=base_dir)
    for item in ideas:
        if item.get("numero") == numero_idea:
            return item
    raise ValueError(f"No se encontró la Idea #{numero_idea} en {auditorias_dir}")


def crear_nuevo_video(
    estudio: str | None = None,
    canal: str = "",
    slug: str | None = None,
    titulo: str | None = None,
    formato: str = "vertical",
    fecha: str | None = None,
    base_dir: Path | None = None,
    desde_idea: int | None = None,
    gancho_inicial: str | None = None,
    portada_texto: str | None = None,
) -> Path:
    if base_dir is None:
        base_dir = Path(__file__).resolve().parents[1]

    source_idea_number: int | None = None
    source_idea_slug: str | None = None

    if desde_idea is not None:
        if not canal:
            raise ValueError("Debes indicar --canal cuando utilizas --desde-idea.")
        idea = resolver_idea_recomendada(canal, desde_idea, base_dir)
        source_idea_number = int(desde_idea)
        source_idea_slug = str(idea.get("slug_sugerido") or "")
        estudio = estudio or idea.get("estudio_sugerido") or "2d"
        slug = slug or source_idea_slug
        titulo = titulo or str(idea.get("titulo_yt") or idea.get("titulo") or f"Idea {desde_idea}")
        gancho_inicial = gancho_inicial or (idea.get("gancho_verbal") or None)
        portada_texto = portada_texto or (idea.get("portada_texto") or None)

    if not estudio or not canal or not slug or not titulo:
        raise ValueError("Debes proporcionar --estudio, --canal, --slug y --titulo (o usar --desde-idea con --canal).")

    estudio = estudio.lower()
    if estudio not in ("2d", "3d", "hybrid"):
        raise ValueError("El parámetro --estudio debe ser '2d', '3d' o 'hybrid'.")

    if not fecha:
        fecha = datetime.date.today().isoformat()

    canal_slug = slugify_nombre(canal)
    video_slug = slugify_nombre(slug)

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
    project_data = generar_project_json(
        video_slug,
        canal_slug,
        titulo,
        estudio,
        formato,
        fecha,
        source_idea_number=source_idea_number,
        source_idea_slug=source_idea_slug,
    )
    with open(project_dir / "project.json", "w", encoding="utf-8") as f:
        json.dump(project_data, f, indent=2, ensure_ascii=False)

    # 2. storyboard.json
    storyboard_data = (
        generar_storyboard_3d(titulo, canal_slug, gancho_inicial=gancho_inicial, portada_texto=portada_texto)
        if estudio in ("3d", "hybrid")
        else generar_storyboard_2d(titulo, canal_slug, gancho_inicial=gancho_inicial, portada_texto=portada_texto)
    )
    with open(project_dir / "storyboard.json", "w", encoding="utf-8") as f:
        json.dump(storyboard_data, f, indent=2, ensure_ascii=False)

    # 3. timeline.json y src/timeline.json iniciales válidos
    initial_timeline = generar_timeline_inicial(storyboard_data, titulo)
    timeline_txt = json.dumps(initial_timeline, indent=2, ensure_ascii=False) + "\n"
    (project_dir / "timeline.json").write_text(timeline_txt, encoding="utf-8")
    (src_dir / "timeline.json").write_text(timeline_txt, encoding="utf-8")

    # 4. prepare.py
    with open(project_dir / "prepare.py", "w", encoding="utf-8") as f:
        f.write(generar_prepare_py(video_slug, estudio))
    os.chmod(project_dir / "prepare.py", 0o755)

    # 5. render.mjs
    with open(project_dir / "render.mjs", "w", encoding="utf-8") as f:
        f.write(generar_render_mjs(video_slug, estudio))

    # 6. src components
    if estudio in ("3d", "hybrid"):
        with open(src_dir / "index.tsx", "w", encoding="utf-8") as f:
            f.write(generar_index_3d_ts(video_slug, formato))
        with open(src_dir / "Main.tsx", "w", encoding="utf-8") as f:
            f.write(generar_main_3d_tsx(titulo))
        with open(src_dir / "Thumbnail.tsx", "w", encoding="utf-8") as f:
            f.write(generar_thumbnail_3d_tsx(titulo, portada_texto=portada_texto))
    else:
        with open(src_dir / "index.tsx", "w", encoding="utf-8") as f:
            f.write(generar_index_3d_ts(video_slug, formato))
        with open(src_dir / "Main.tsx", "w", encoding="utf-8") as f:
            f.write(generar_main_2d_tsx(titulo, canal_slug))
        with open(src_dir / "Thumbnail.tsx", "w", encoding="utf-8") as f:
            f.write(generar_thumbnail_2d_tsx(titulo, canal_slug, portada_texto=portada_texto))

    return project_dir


def main():
    parser = argparse.ArgumentParser(description="Crear nuevo proyecto de video 2D o 3D con jerarquía estandarizada.")
    parser.add_argument("--estudio", "-e", choices=["2d", "3d", "hybrid"], default=None, help="Estudio objetivo (2d, 3d o hybrid; automático si usas --desde-idea)")
    parser.add_argument("--canal", "-c", required=True, help="Canal, empresa o marca (ej. mi-canal, mi-empresa)")
    parser.add_argument("--slug", "-s", default=None, help="Slug del video (automático si usas --desde-idea)")
    parser.add_argument("--titulo", "-t", default=None, help="Título legible del video (automático si usas --desde-idea)")
    parser.add_argument("--formato", "-f", choices=["vertical", "horizontal"], default="vertical", help="Orientación del video")
    parser.add_argument("--fecha", "-d", default=None, help="Fecha en formato YYYY-MM-DD (por defecto hoy)")
    parser.add_argument("--desde-idea", type=int, default=None, help="Número de idea recomendada en Agencia_Principal/contexts/brands/<canal>/auditorias")

    args = parser.parse_args()
    if args.desde_idea is None and (not args.estudio or not args.slug or not args.titulo):
        parser.error("Si no usas --desde-idea, debes especificar --estudio, --slug y --titulo.")

    ruta = crear_nuevo_video(
        estudio=args.estudio,
        canal=args.canal,
        slug=args.slug,
        titulo=args.titulo,
        formato=args.formato,
        fecha=args.fecha,
        desde_idea=args.desde_idea,
    )

    print(f"✨ Proyecto creado con éxito en:\n{ruta}")


if __name__ == "__main__":
    main()
