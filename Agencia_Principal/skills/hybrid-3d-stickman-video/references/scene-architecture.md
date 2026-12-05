# Arquitectura de escena por 3 capas fotográficas

## Estructura
```text
src/
  config/
    colorPalettes.ts      # paletas de psicología del color (60-30-10)
    cameraSpline.ts       # cámara CatmullRom determinista compartida
  layers/
    Layer01_FondoScene.tsx
    Layer02_ObjetosScene.tsx
    Layer03_PersonajeScene.tsx
  components/
    FriendlyStickmanRig.tsx
    ColorGradingOverlay.tsx
  scenes/
    SoloLayerStage.tsx    # exporta UNA capa (alfa real en 2 y 3)
    SceneComposer.tsx     # une las capas con interruptores
  index.tsx               # Capa01Fondo, Capa02Objetos, Capa03Personaje, EscenaCompleta, EscenaRevealCapas
```

## Contrato de cada capa
```tsx
interface LayerProps {
  palette: ColorPsychologyPalette;
  frame: number;
  fps: number;
  painted?: boolean;   // false = arcilla 01-world
  lighting?: boolean;  // luces propias de la capa
}
```
- Una capa **no importa** otra capa.
- Respeta su franja Z para que el empate 2D (PNG sobre PNG) y el render 3D unificado coincidan.
- Las luces prácticas (faroles) viven en la capa que las contiene.

## Cámara compartida
```tsx
const {camera} = useThree();
const s = getSceneCameraState(frame, total, enabled); // CatmullRomCurve3.getPointAt(easeInOutCubic(t))
camera.position.set(...s.pos); camera.fov = s.fov; camera.lookAt(...s.look);
camera.updateProjectionMatrix();
```

## Compositor
```tsx
<SceneComposer controls={{fondo: true, objetos: true, personaje: true,
  painted: true, lighting: true, cameraMotion: true, colorGrade: true}} />
```
`EscenaRevealCapas` recorre: arcilla → pintado → +objetos → +personaje → luz+cámara+color.

## Flujo de diseño y revisión visual
1. Antes de dibujar, leer la identidad de la marca activa y su ficha de personaje. Si no existe un personaje aprobado, crear una propuesta con paleta, silueta, vestuario, expresiones y props distintivos; mantenerla separada de la dirección ambiental de cada video.
2. Aprobar la lectura del personaje en una hoja de poses antes de pulir la escena: avatar, cuerpo entero, saludo, acción narrativa y reacción. Revisar la hoja también a tamaño pequeño.
3. Definir para cada beat qué mira el personaje, qué hace la mano y cuál es el objeto objetivo. El encuadre debe mostrar juntos personaje, gesto y objetivo con margen interior; no confiar en que un gesto sea comprensible solo por el nombre de la pose en el código.
4. Renderizar el contacto de capas independientes y la composición unificada con la misma cámara y el mismo fotograma. Comparar al menos inicio, beat de acción y final.
5. Comprobar límites del lienzo, alfa de las placas 2/3, oclusiones, recortes de manos/cara/props y halos de luces en cada beat. Corregir y repetir la hoja visual antes del render de clip.
6. Renderizar el clip tras pasar la revisión de stills; inspeccionar transiciones de gesto, continuidad de identidad y lectura del objetivo en movimiento.

## Placas solitarias
`SoloLayerStage layer="objetos" | "personaje"` usa canvas con alfa, sin fondo, y la misma luz base de la paleta. Se apilan con `ffmpeg -filter_complex overlay`.
