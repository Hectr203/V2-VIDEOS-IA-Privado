# Estudio Híbrido 2D + 3D (`video-studio-hybrid/shared-art-hybrid`) — Edición Pública Open-Core

Motor híbrido que combina **mundos, iluminación HDRI PBR, cámaras orbitales, vehículos y tipografía extruida en 3D (`@remotion/three`)** con **personajes 2D ilustrados tipo *Cutout Stick-Hero*** integrados mediante `THREE.CanvasTexture` síncrono y sombras reales proyectadas en el suelo.

## Módulos Públicos (Versionados en Git)
- **`HybridStage3D.tsx`:** Escenario PBR con iluminación direccional de 3 puntos sin lavado de color y helpers suaves de cámara (`easeInOutCubic`, `lerp3`).
- **`CutoutHeroPublic2DIn3D.tsx`:** Rig público base de personaje 2D dibujado síncronamente en Canvas2D y proyectado en espacio tridimensional.
- **`HybridWorldProps3D.tsx`:** Escenografía urbana con arco monumental de piedra, árboles 3D naturalistas, bloques gigantes extruidos y conos viales.

## Capa Privada / Comercial (`shared-art-hybrid/privado/` — Ignorada en Git)
Los tubos flexibles *Rubber-Hose* en S, dedos tubulares articulados, bufandas con ondas viajeras e hilos sueltos, efectos ópticos de impacto y cierres privados de marca residen aislados bajo `.gitignore` en `shared-art-hybrid/privado/pro-hybrid-pack/`.
