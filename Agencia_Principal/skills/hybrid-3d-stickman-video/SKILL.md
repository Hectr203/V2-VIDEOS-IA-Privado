---
name: hybrid-3d-stickman-video
description: Estándar obligatorio de escenas híbridas 2.5D/3D en Remotion + React Three Fiber para video-studio-hybrid. Combina arquitectura modular por 3 capas fotográficas separadas (Fondo, Objetos, Personaje Principal) + sistema progresivo de 6 capas, personajes stickman 2D amigables con principios de animación viva en espacio 3D, psicología del color y colorimetría ACESFilmic, y cámara spline determinista.
---

# Hybrid 3D Stickman Video — Escenas por Capas Fotográficas (OBLIGATORIO en `video-studio-hybrid/`)

## Principio rector: fácil de entender, fácil de implementar
Una escena NO es un solo archivo gigante. Se construye como **3 fotografías apiladas** que comparten la misma cámara y la misma paleta:

| Capa | Archivo | Qué contiene | Profundidad Z | Se puede exportar sola |
| :--- | :--- | :--- | :--- | :--- |
| **1 · Fondo** | `layers/Layer01_FondoScene.tsx` | Cielo, horizonte, montañas, piso, niebla, luz ambiental | `z <= -2.5` + piso `y = 0` | PNG opaco |
| **2 · Objetos** | `layers/Layer02_ObjetosScene.tsx` | Props, luminarias, vegetación, tarjetas/UI 3D | `z ∈ [-2.4, -0.3]` | PNG transparente |
| **3 · Personaje** | `layers/Layer03_PersonajeScene.tsx` | Protagonista 2D amigable + sombra de contacto | `z ≈ +0.45` | PNG transparente |

Las tres se unen en `scenes/SceneComposer.tsx` con interruptores booleanos (`fondo`, `objetos`, `personaje`, `painted`, `lighting`, `cameraMotion`, `colorGrade`). Cambiar una capa **nunca** rompe las otras: cada capa no importa nada de las demás; sólo comparten `config/cameraSpline.ts` y `config/colorPalettes.ts`.

## Sistema progresivo de 6 capas (dentro de las 3 fotográficas)
1. `01-world` — geometría base en arcilla neutra (`#858B94`) para validar silueta y profundidad.
2. `02-paint` — albedo y PBR (`roughness`, `metalness`) desde la paleta emocional.
3. `03-characters` — personaje Canvas2D → `THREE.CanvasTexture` sobre plano con sombra real.
4. `04-light` — luz clave fría (cielo) + luces prácticas cálidas (`pointLight` en faroles/ventanas).
5. `05-camera` — `CatmullRomCurve3` evaluada por `useCurrentFrame()`; nunca estática > 2 s.
6. `06-color` — `ACESFilmicToneMapping` + `ColorGradingOverlay` (viñeta + resplandor). Sin `@react-three/postprocessing` salvo que el proyecto lo instale.

## Flujo de trabajo
1. **Elegir paleta emocional** en [color-psychology.md](references/color-psychology.md) (regla 60-30-10).
2. **Construir Capa 1** en arcilla → pintar → iluminar. Exportar still.
3. **Construir Capa 2** encima; exportar sola en PNG transparente y comprobar alfa.
4. **Construir Capa 3** con el rig de [character-rig.md](references/character-rig.md).
5. **Componer** con [scene-architecture.md](references/scene-architecture.md); validar que el empate de las 3 PNG coincide con el render unificado.
6. **Ritmo:** beats de 1.5–2.5 s; cada beat cambia expresión/gesto, foco de cámara o entrada de prop.
7. **Subtítulos (si hay video):** 2–3 palabras, `bottom: 18%`, Montserrat Black, palabra clave en amarillo `#FFD43B`.

## Personaje amigable + animación viva (obligatorio)
- Ojos con brillo especular, rubor, sonrisa suave, contorno uniforme cálido (`#1A1822`), formas redondeadas.
- Squash & stretch conservando volumen, anticipación + overshoot entre gestos, follow-through en bufanda/accesorios, parpadeo determinista, idle bounce.
- Aplicar `character-animation-engine` y `animation-basics`.

### Separación entre personaje y marca del canal
- Para protagonistas genéricos o presentadores, usar la silueta pública **Stick-Hero**: cabeza circular, torso compacto y brazos de palito recto sin mangas ni manos. El ángulo del palito comunica la dirección del gesto; animar el extremo con oscilación vertical suave.
- En el Stick-Hero, dejar cabeza y torso apenas en contacto, sin cuello y sin que el torso tape una parte grande del círculo. No dibujar bolitas en codos, rodillas ni extremos de brazos.
- En tomas frontales, dibujar ambas botas mirando al espectador. Integrar cada bota con la pierna en una silueta continua, con puntera simétrica, suela y agujetas legibles; no reflejar una bota de perfil para el otro pie. Girarlas solo cuando el personaje esté de perfil.
- Para presentadores como el prototipo de motor, usar torso más alto y delgado con cintura sutil; mantener la cabeza apenas ovalada en vertical. Ojos negros pequeños, limpios y ligeramente ovalados, sin reflejos grandes que los hagan parecer saltones.
- Si el personaje lleva pelo, hacer coincidir el borde del cabello con el contorno de la cabeza y cubrir la línea superior donde el peinado lo requiera. Las gafas de taller pueden tener lentes translúcidas, tinte suave y reflejos finos; conservar la expresión legible detrás del cristal.
- Los brazos del rig estándar son palitos rectos sin mangas ni manos: variar su ángulo para señalar y hacer que suban y bajen suavemente. Toda oscilación debe depender de `frame` para que stills y render final coincidan. Al componer una explicación técnica, mantener al presentador subordinado al objeto principal y ajustar su escala si compite con el motor o producto.
- Si la dirección pide acabado de cómic, usar contornos de tinta casi negra, con grosor uniforme, y trama de puntos o rayado recortada dentro de ropa, calzado, cabello y piel. Mantener el patrón fino y con densidad distinta por material para que sobrevivan las formas, expresiones y rótulos al reducir el personaje.
- El banco SVG de manos se conserva como biblioteca opcional de recursos; no se monta en el rig estándar salvo que una dirección creativa lo pida expresamente.
- Usar `neutral.svg` como pose predeterminada en reposo. Elegir otras SVG por nombre y sentido desde `hand-gestures/gesture-catalog.json`; `middle-finger-offensive.svg` es un gesto obsceno, nunca señalar ni servir como fallback. Conservar el estilo emoji amarillo, textura de puntos, contorno oscuro y dedos definidos.
- No dibujar orejas externas por defecto. Añadirlas solo si el usuario las pide o si son necesarias para una especie/personaje concreto.
- La ropa, piel, pelo y accesorios del personaje deben llevar una **paleta propia y neutral respecto a la marca del canal**. No tomar sus colores del logotipo, paleta corporativa o tarjeta de cierre.
- Elegir la paleta emocional según tema, escenario y contraste; mantenerla consistente entre vestuario, objetos y fondo. La tipografía puede seguir la identidad editorial si se solicita.
- Solo una mascota de marca aprobada puede heredar colores o rasgos distintivos de esa marca. La tarjeta oficial y el logotipo conservan sus colores originales en sus propios elementos.
- Para la edición pública, preferir `CutoutHeroPublic2DIn3D` y personalizar rol/pose; no clonar su rig en un componente ad hoc sin necesidad.

## Gotchas
- **Sticker plano:** siempre sombra de contacto + parallax de cámara.
- **Cámara estática:** prohibida > 2 s.
- **Determinismo:** cero `useFrame` para animar; todo desde `frame`.
- **GPU:** `tex.dispose()` al desmontar; `shadow-mapSize <= 1024`.
- **Transparencia:** en placas solitarias usar `gl={{alpha: true}}`, `setClearColor(0x000000, 0)`, `scene.background = null` y `renderStill({imageFormat: 'png'})`.
- **Rostros:** 4–6 bocas nítidas y cejas expresivas; nada de lip-sync realista.
