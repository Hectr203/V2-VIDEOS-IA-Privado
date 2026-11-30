# Estándar de Producción y Diseño 3D PBR en `video-studio-3d`

Aplicar la [precedencia](precedencia.md) y el [contrato común](../agentes/contrato-agente.md).

## 1. Aislamiento Estricto de Estudios y Referencia Metodológica (`video-studio-3d` vs `video-studio-2d`)
- **Separación total de entornos:** Toda producción tridimensional con mallas, materiales físicos PBR, cámaras orbitales WebGL y simulaciones atómicas/de capas reside exclusivamente en **`video-studio-3d/`** (Backend FastAPI en puerto `8010`, sin frontend web). Jamás mezclar proyectos 3D dentro de `video-studio-2d/`.
- **Referencia metodológica e identidad consolidada (Estilo Teo 3D):** Todo nuevo proyecto 3D toma como estándar arquitectónico y visual el canon establecido en Teo (`video-studio-3d/shared-art-3d/Teo3D.tsx` y `ModularCharacter3D.tsx`), erradicando piezas de prueba obsoletas y asegurando que los personajes 3D compartan la misma identidad, proporciones y acabados PBR para cada nuevo tema o comercial.
- **Organización cronológica obligatoria por canal/empresa:**
  - Producciones oficiales: `video-studio-3d/projects/<canal-o-empresa>/<YYYY-MM-DD>/<slug>/` (creado exclusivamente mediante `python3 scripts/nuevo_video.py`).
  - Prototipos y pruebas: `video-studio-3d/proyectos-test/<slug>/` (protegido por hook).
  - Cada proyecto aloja sus assets en `assets/`, previsualizaciones en `previews/` y entregables finales en `renders/` (`renders/<slug>.mp4` y `renders/thumbnail.png`).
- **Activos globales compartidos sin duplicidad:** Ambos estudios comparten `studio-shared/assets/` para el catálogo de audios e historial anti-repetición, manteniendo contextos e ideas por marca aislados en `Agencia_Principal/contexts/brands/<marca>/`.

## 2. Motor Técnico 3D (`@remotion/three` + Three.js PBR)
- **100 % Determinista por Fotograma:** Todo giro, traslación de cámara, crecimiento de capa, oxidación, despiece (*exploded view*) o depósito atómico debe calcularse en función de `useCurrentFrame()` (cero `useFrame` impuro basado en reloj delta en tiempo real), variando ángulo/escala cada `2–4 s` de manera motivada por la narración.
- **Dirección visual y ritmo de referencia:** Aplicar [PRODUCTO PBR EDITORIAL / MATERIA EN MACRO](../contexts/projects/video-creator-studio/direccion-dinamismo-referencias.md): objeto héroe específico, negro de estudio, reflejos PBR controlados, órbita/dolly macro, revelaciones por escala y anotaciones concisas. Sustituye geometrías placeholder, pantallas/callouts dominantes y adornos repetitivos cuando contradigan la referencia.
- **Iluminación HDRI Procedural Local (`StudioStage3D`):** Emplear softbox dome procedural + `THREE.PMREMGenerator` y `ACESFilmicToneMapping` desde `video-studio-3d/shared-art-3d/` para obtener reflejos metálicos realistas sin depender de archivos `.hdr` remotos, renderizando con `chromiumOptions = {gl: 'angle'}`.
- **Geometría Procedural Original + Soporte `.glb` Opcional:** Construir piezas técnicas a medida (cortes microscópicos `MicroLayerStack3D`, podios de producto `CommercialPodium3D`, tanques transparentes `ElectrolysisTank3D`, mallas atómicas `AtomicLattice3D` con `InstancedMesh` o productos nuevos de comerciales) directamente en TypeScript; usar `useGLTF` solo cuando se requiera un modelo orgánico complejo. Prohibido reutilizar elementos de anillos.

## 3. Voz Predeterminada, Comerciales y Estándar Acústico
- **ElevenLabs Voz Principal:** Brian `nPczCjzI2devNBz1zQrb` (`ELEVENLABS_DEFAULT_VOICE_ID=nPczCjzI2devNBz1zQrb`), secundaria Charlie `IKne3meq5aSn9XLyUdCD` (`ELEVENLABS_SECONDARY_VOICE_ID=IKne3meq5aSn9XLyUdCD`), modelo por defecto `eleven_flash_v2_5`, a través del Gateway Multi-Cuenta.
- **Resolución mínima:** `1080×1920` (`9:16`), `1920×1080` (`16:9`) o `1:1`/`4:5` comercial.
- **Puerta de Calidad Pre-Render:** Generar e inspeccionar obligatoriamente `render.mjs --stills` (`renders/contact-sheet.jpg`), validar compilación TypeScript (`tsc --noEmit`) y comprobar niveles EBU R128 (`-18` a `-19 LUFS`, True Peak `< -1.0 dBFS`) antes de entregar.
