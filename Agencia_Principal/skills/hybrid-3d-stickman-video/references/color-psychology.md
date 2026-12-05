# Psicología del color y colorimetría por capas

## Regla 60-30-10 aplicada a las capas
- **60 % Fondo:** color dominante y atmosférico; define la emoción base. Saturación media-baja.
- **30 % Objetos:** color secundario; da contexto y calidez. Saturación media.
- **10 % Personaje/UI:** acento de mayor saturación y contraste; el ojo va primero ahí.

## Separación figura-fondo
- Fondo frío ↔ personaje cálido (o al revés). Nunca mismo matiz y valor entre capa 1 y capa 3.
- Diferencia de luminancia mínima ~30 % entre la silueta del personaje y lo que tiene detrás.
- Luz clave fría desde el cielo + luz práctica cálida cerca del personaje = profundidad y cercanía.

## Paletas emocionales
| Paleta | Emoción | Fondo 60 % | Objetos 30 % | Acento 10 % | Key / Práctica |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `curiosidad-calida` | asombro, cercanía | `#18283E` `#2B4F6E` `#E5A477` | piedra `#B9A48C`, terracota `#D96B43`, pino `#2F6B4F` | abrigo `#246A73`, bufanda `#F4B43A` | `#A9CCFF` / `#FFB347` |
| `claridad-editorial` | confianza, orden | `#EAF2F8` `#BFD7EA` `#FFFFFF` | `#94A3B8` `#3B82F6` | `#F97316` | `#FFFFFF` / `#FFE2B8` |
| `energia-creativa` | entusiasmo, juego | `#3B1F5C` `#7A2E8E` `#FF8A5B` | `#2EC4B6` `#FFD166` | `#EF476F` | `#C7B8FF` / `#FFC36B` |
| `misterio-amigable` | intriga sin miedo | `#0E1726` `#1D3557` `#457B9D` | `#4A6B5A` `#A8DADC` | `#F4A261` | `#8FB8FF` / `#FFB86B` |

## Colorimetría
- `gl.toneMapping = ACESFilmicToneMapping`, exposición 0.95–1.1.
- Viñeta 0.35–0.5. El resplandor cálido debe usar un sprite radial local en la posición de la luz práctica; evitar gradientes de pantalla completa descentrados que formen discos visibles.
- Personaje 2D con `toneMapped: false` para que su acento conserve saturación.
