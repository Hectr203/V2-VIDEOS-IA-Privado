---
name: estilo-hibrido-2d-3d-dinamico
description: Estándar híbrido Open-Core de producción audiovisual para video-studio-hybrid. Combina escenarios, iluminación PBR, cámaras orbitales, vehículos, vegetación y tipografía extruida en 3D (@remotion/three) con personajes 2D ilustrados tipo Cutout Stick-Hero proyectados en el espacio tridimensional con sombras reales, mezcla de audio 3-bus a bajo volumen y curaduría musical segura para YouTube.
---

# Estándar Híbrido 2D + 3D Dinámico (`estilo-hibrido-2d-3d-dinamico`)

## Objetivo y alcance
Integrar la profundidad cinematográfica del motor tridimensional PBR (`@remotion/three`) con el carisma expresivo de personajes 2D ilustrados tipo *Cutout Stick-Hero* proyectados directamente sobre la escena 3D con sombras en suelo (`THREE.CanvasTexture` síncrono en `512×640`).

Opera bajo arquitectura **Open-Core** (`modular y editable`):
- **Capa Pública (versionada en Git):** `video-studio-hybrid/shared-art-hybrid/` (`HybridStage3D`, `CutoutHeroPublic2DIn3D`, `HybridWorldProps3D`).
- **Capa Propietaria Local (ignorada en Git):** `video-studio-hybrid/shared-art-hybrid/privado/pro-hybrid-pack/` (si existe en la máquina del autor, activa tubos flexibles en S, dedos articulados, bufandas con hilos sueltos y FX de impacto).

---

> **Arquitectura obligatoria de escena:** aplicar siempre `hybrid-3d-stickman-video` (3 capas fotográficas independientes Fondo/Objetos/Personaje, 6 capas progresivas, psicología del color 60-30-10 y personaje stickman amigable). Ver `skills/hybrid-3d-stickman-video/SKILL.md`.

## Procedimiento Obligatorio
1. **Crear proyecto oficial:** `python3 scripts/nuevo_video.py --estudio hybrid --canal <marca-activa> --slug <slug> --titulo "<Título>"`.
2. **Escenario PBR + Mundo 3D (`HybridStage3D` + `HybridArchStreet3D`):** iluminación balanceada (`lightScale: 0.46`, `environmentIntensity: 0.36`, `exposure: 0.92`), arcos de piedra 3D, árboles ramificados 3D, fluidos parabólicos y bloques extruidos gigantes (`GiantExtrudedStat3D`).
3. **Personajes 2D en Espacio 3D:** usar la silueta pública Stick-Hero sobre plano `THREE.CanvasTexture`, en `y = 0` y con sombra en `y = 0.018`. Como referencia para presentadores explicativos: torso esbelto con cintura sutil, cabeza circular o levemente ovalada, cabello alineado con el cráneo, ojos pequeños ovalados sin brillos grandes, y brazos flexibles animados con curvas Bézier deterministas. En tomas frontales, ambas botas deben mirar al espectador y conectarse visualmente con las piernas. Las gafas pueden usar cristal translúcido y reflejos discretos. Mantener piel, pelo, ropa y accesorios en una paleta emocional propia, neutral respecto a la marca del canal; no tomar sus colores del logotipo. No añadir orejas externas salvo petición expresa. Ajustar el tamaño del presentador para que el producto o mecanismo explicado conserve el protagonismo. Reservar los colores originales de la marca para logotipo, tipografía de marca y tarjeta oficial. Las mascotas aprobadas conservan únicamente su perfil visual autorizado.
4. **Cinematografía 3D Fluida:** 3 sub-planos por escena (~2.2–2.8 s/plano) con interpolación `easeInOutCubic` en 14 frames.
5. **Música Inteligente Libre de Copyright (YouTube Audio Library) + Mezcla 3-Bus:**
   - Curar con `python3 scripts/curar_musica_youtube_safe.py --historia "<tema y emoción>" --proyecto <slug> --preparar-destino <proyecto>/public/score.mp3`.
   - Volumen respetuoso: Bus 1 Voz (`1.0`), Bus 2 SFX (`0.16–0.23`), Bus 3 BGM (`0.09–0.11` con voz / `0.20–0.24` en pausas).
6. **Validación:** `node render.mjs --stills && node render.mjs --thumbnail`, inspección visual de `contact-sheet.jpg` y `qa_audio.json` en `EBU R128 QA: PASS`.

---

## Mantenimiento
Si se modifica esta skill, ejecutar `python3 Agencia_Principal/scripts/catalogo_skills.py --generar && python3 Agencia_Principal/scripts/agencia.py verificar && python3 Agencia_Principal/scripts/agencia.py comprobar`.
