# AGENTS.md — Punto de Entrada Universal de la Agencia Audiovisual (2D · 3D · Híbrido 2D+3D)

Cualquier inteligencia artificial (Antigravity, Claude Code, Cursor, Codex, OpenCode, Gemini CLI o chat) que trabaje en este repositorio debe leer este archivo primero y seguir el contrato operativo de [Agencia_Principal/asistente-principal.md](Agencia_Principal/asistente-principal.md), las reglas comunes en [Agencia_Principal/AGENTS.md](Agencia_Principal/AGENTS.md) y el manual maestro en [README.md](README.md).

---

## 1. Mapa Rápido del Repositorio

| Carpeta / Archivo | Función |
| :--- | :--- |
| `Agencia_Principal/` | Cerebro operativo: reglas, agentes, 178+ skills canónicos, stacks y CLI `scripts/agencia.py`. |
| `Agencia_Principal/stacks/estandar/audiovisual-2d-3d-hibrido.md` | **Stack canónico audiovisual**: convivencia 2D/3D/Híbrido, agentes, skills y flujo completo para cualquier nueva empresa. |
| `video-studio-2d/` | Estudio 2D ilustrado + arquitectura 2.5D (`shared-art/` público + `privado/` ignorado en Git). |
| `video-studio-3d/` | Estudio 3D PBR dinámico y producto en micras (`shared-art-3d/` público + `privado/` ignorado en Git). |
| `video-studio-hybrid/` | Estudio Híbrido 2D+3D: escenarios/cámaras 3D PBR + personajes 2D cutout con sombras reales (`shared-art-hybrid/` público + `privado/` ignorado en Git). |
| `studio-shared/` | Activos compartidos (`assets/` para fuentes, SFX y catálogo musical) y `estilos-privados/` (ignorado en Git). |
| `scripts/` | CLI unificado: `nuevo_video.py`, `curar_musica_youtube_safe.py`, `masterizar_audio_video.py`, `previsualizar.py` y `verificar_fugas_privacidad.py`. |

---

## 2. Protocolo Obligatorio al Iniciar Sesión (Multimarca / Nueva Empresa X)

1. **Grafos locales (sin exploración manual):** ejecuta `python3 Agencia_Principal/scripts/agencia.py grafos` (inicializa CodeGraph/Graphify una sola vez si faltan; si ya existen, solo sincroniza).
2. **Descubrimiento dinámico de marcas/empresas:** ejecuta siempre `python3 Agencia_Principal/scripts/agencia.py marcas listar` y pregunta al usuario en cuál trabajar (nunca asumas una marca por defecto ni mezcles contextos).
3. **Crear carpeta para una empresa nueva (`empresa-x`):**
   ```bash
   python3 Agencia_Principal/scripts/agencia.py marcas crear <slug-empresa> --nombre "<Nombre Empresa>" --tipo <propio|cliente>
   ```
   Esto crea `Agencia_Principal/contexts/brands/<slug-empresa>/` (aislado e ignorado en Git) con `voz_y_tono.md`, `identidad_visual.md`, `ejemplos_dorados.md`, `registro_fuentes_y_estado.md`, `auditorias/` y `activos/`.

---

## 3. Cómo Pedir Videos a los Agentes y Skills (2D, 3D e Híbrido)

| Modalidad | Estudio | Agente a invocar | Skill estándar | Comando de creación |
| :--- | :--- | :--- | :--- | :--- |
| **2D** | `video-studio-2d/` | `Agencia_Principal/agentes/agente-animador-2d.md` | `estilo-ilustrado-2d-dinamico` | `python3 scripts/nuevo_video.py --estudio 2d --canal <slug> --slug <video> --titulo "<Título>" --formato <vertical\|horizontal>` |
| **3D PBR** | `video-studio-3d/` | `Agencia_Principal/agentes/agente-animador-3d.md` | `estilo-cartoon-3d-pbr-dinamico` / `estilo-estudio-3d-pbr` | `python3 scripts/nuevo_video.py --estudio 3d --canal <slug> --slug <video> --titulo "<Título>" --formato <vertical\|horizontal>` |
| **Híbrido 2D+3D** | `video-studio-hybrid/` | `Agencia_Principal/agentes/agente-animador-hibrido.md` | `hybrid-3d-stickman-video` (obligatoria, capas Fondo/Objetos/Personaje) + `estilo-hibrido-2d-3d-dinamico` | `python3 scripts/nuevo_video.py --estudio hybrid --canal <slug> --slug <video> --titulo "<Título>" --formato <vertical\|horizontal>` |

- **Dirección y coordinación:** `Agencia_Principal/agentes/agente-director-audiovisual.md` (ritmo, cámara y sonido en los 3 estudios) y `Agencia_Principal/agentes/agente-estratega-narrativo.md` (guion `>= 80/100` con `evaluar_guion.py`).
- **Gateways TTS multi-cuenta y conversión vocal local (Applio):** consultar estado y voces reales con `python3 scripts/tts_gateways_cli.py estado` (Cartesia `sonic-latest`, ElevenLabs y Hume AI Octave desde `studio-shared/.env`, ignorado en Git). Tras generar la voz base, preguntar siempre si se convierte con un modelo local en `Applio/logs/` mediante `python3 scripts/applio_cli.py listar` y `python3 scripts/applio_cli.py convertir`.
- **Música libre de copyright (YouTube-safe) y audio 3-bus:** usar `python3 scripts/curar_musica_youtube_safe.py --tema "<tema>" --tono "<tono>" --salida <proyecto>/public/score.mp3` (auto-ducking bajo voz, SFX sincronizados y masterización EBU R128 vía `render.mjs` → `renders/qa_audio.json`).
- **Previsualización obligatoria antes del render master:** inspeccionar `node <proyecto>/render.mjs --stills` y `node <proyecto>/render.mjs --thumbnail` antes de ejecutar `node <proyecto>/render.mjs`.

---

## 4. Privacidad, Open-Core y Validación

- **Nunca subas a Git** archivos `.env` (`video-studio-2d/backend/.env`, `studio-shared/.env`), modelos/audios locales de `Applio/`, carpetas de marcas reales (`Agencia_Principal/contexts/brands/<marca>/`), proyectos renderizados (`video-studio-*/projects/*/`), packs privados (`*/privado/`, `studio-shared/estilos-privados/`), skills privados (`skills/privado-*/`) ni rutas personales `/home/<usuario>/`.
- Antes de cualquier commit, ejecuta:
  ```bash
  python3 Agencia_Principal/scripts/catalogo_skills.py --generar
  python3 Agencia_Principal/scripts/agencia.py verificar
  python3 Agencia_Principal/scripts/agencia.py comprobar
  python3 scripts/verificar_fugas_privacidad.py --staged
  ```
