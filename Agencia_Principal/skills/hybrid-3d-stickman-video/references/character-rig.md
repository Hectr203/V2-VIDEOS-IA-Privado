# Rig del personaje stickman amigable (2D en espacio 3D)

## Lienzo
Canvas2D `768×960` → `THREE.CanvasTexture` (`SRGBColorSpace`, `LinearFilter`, sin mipmaps), plano con `transparent`, `alphaTest: 0.08`, `toneMapped: false` para que el color de la paleta no se lave.

## Tokens visuales (por defecto, editables desde la paleta)
- Contorno: `#1A1822`, grosor uniforme 7–9 px, `lineCap/lineJoin: round`.
- Cabeza: una forma circular o apenas ovalada en vertical, porcelana cálida `#FFFDF7` con degradado radial suave; rubor `#F4978E` al 45 %. Hacer que el cabello encuentre el borde del cráneo sin dejar una línea desfasada. No añadir orejas externas salvo petición explícita o necesidad de especie.
- Ojos: dos puntos negros pequeños y ligeramente ovalados, de tamaño parejo y sin brillos grandes; cejas gruesas redondeadas.
- Ropa y accesorios usan una paleta emocional propia del tema (por ejemplo, abrigo azul petróleo, acentos ámbar y botas grafito). No derivar vestuario, piel, pelo ni accesorios del logotipo o la paleta de marca del canal.
- Brazos: palitos rectos de tinta oscura, sin mangas, puños ni manos en el rig estándar. La dirección del trazo comunica el gesto; animar el extremo arriba y abajo de forma suave y determinista. Evitar bolitas en codos y rodillas.
- Cabeza y torso se tocan apenas, sin cuello visible ni una superposición grande del torso sobre el círculo de la cabeza.
- En cámara frontal, las dos botas miran al espectador. Usar la geometría reutilizable `shared-art-hybrid/boots/front-combat-boot.svg` (y su helper Canvas `BootAssets.ts`), integrada con el extremo de la pierna, con puntera frontal simétrica, suela y agujetas; no espejar botas de perfil. Girar el calzado solo con una pose de perfil.
- Para presentadores de explicaciones técnicas, preferir un torso más alto y delgado, rectangular con cintura sutil. Las gafas de taller pueden llevar cristal translúcido, un tinte tenue y pocos reflejos finos para que los ojos sigan legibles.
- Los brazos estándar son segmentos rectos; animar su posición angular y oscilación vertical desde `frame`, sin aleatoriedad ni estado no determinista. El movimiento flexible en S queda como variante opcional fuera de este rig.
- En planos de producto o ingeniería, mantener al presentador como apoyo visual y ajustar su escala para que el objeto explicado siga dominando la composición.
- Para un acabado de cómic, usar tinta casi negra con contorno consistente y trama de semitono/rayado recortada a cada material (ropa, botas, pelo y piel). Variar el tamaño y la densidad por material; comprobar que la trama todavía se lea al tamaño final sin ensuciar ojos, boca ni rótulos.

## Expresiones
`friendly_neutral`, `warm_wave`, `curious`, `focused`, `surprised`, `enthusiastic` (sonrisa D con dientes, ojos `^ ^`).

## Fórmulas deterministas
```ts
const breath = Math.sin(frame * 0.12);
const sy = 1 + breath * 0.025 + hop * 0.08;  // squash & stretch
const sx = 1 / Math.sqrt(sy);                // conserva volumen
const blink = ((frame % 96) > 90 || (frame % 96) < 2) ? 0.12 : 1;
const g = easeOutBack(clamp((frame - beatStart) / 12)); // anticipación + overshoot
const scarf = Math.sin(frame * 0.18 - 0.9) * 14;        // follow-through con desfase
```

## Gestos
`waveHello`, `pointAtTarget`, `explainOpen`, `handsOnHips`, `excitedRaise`. Interpolar entre la pose anterior y la nueva con `g` (sale con ligera anticipación hacia atrás).

## Lectura de pose para producción
- Una acción de señalar debe tener mano direccional visible (índice extendido), brazo orientado al objetivo y ojos/cabeza mirando al mismo punto. La palma redonda por sí sola se lee como saludo o brazo levantado.
- Separar poses en puntos de revisión antes de animar: saludo, pose narrativa/acción y reacción. Conservar la silueta del personaje entre expresiones.
- Para una mascota de marca, fijar colores, prendas y marcas distintivas en un perfil reutilizable; la paleta emocional de la escena controla luz y entorno, no recolorea la identidad sin aprobación.
- Para un presentador genérico, mantener la paleta del personaje separada de la marca. El logotipo, la tipografía editorial y la tarjeta oficial pueden conservar su identidad en elementos independientes.
- Revisar manos, lentes, rostro y accesorios sobre transparencia a escala reducida. Si se mezclan o desaparecen, simplificar antes de sumar detalle.

## Biblioteca de manos por gesto
`neutral.svg` es la mano estándar para reposo y fallback. Las demás poses se seleccionan por nombre y sentido en `video-studio-hybrid/shared-art-hybrid/hand-gestures/gesture-catalog.json`: paz, cuernos/rock, pulgares, puños y señal OK. `middle-finger-offensive.svg` representa el dedo medio, es obscena y nunca se interpreta como señalamiento ni pose predeterminada. Mantener el color emoji amarillo, contorno de tinta, textura y pliegues al integrarla al brazo.
## Sombra de contacto
Disco radial degradado en `y = 0.016`, opacidad 0.35–0.45, que se encoge cuando el personaje salta.
