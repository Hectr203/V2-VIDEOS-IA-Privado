/**
 * Vocabulario público y neutro de gestos de mano para el rig híbrido.
 * La pose neutral es el fallback del personaje. Los gestos con significado
 * cultural sensible quedan nombrados de forma explícita en el catálogo SVG.
 */
export type HandGestureId =
  | 'neutral'
  | 'peace'
  | 'horns'
  | 'thumbs-up-side'
  | 'middle-finger-offensive'
  | 'fist-front'
  | 'ok-sign'
  | 'thumbs-up'
  | 'horns-tilted'
  | 'thumbs-down'
  | 'fist-side';

export const HAND_GESTURES: ReadonlyArray<{
  id: HandGestureId;
  file: string;
  default: boolean;
  offensive: boolean;
}> = [
  {id: 'neutral', file: 'neutral.svg', default: true, offensive: false},
  {id: 'peace', file: 'peace.svg', default: false, offensive: false},
  {id: 'horns', file: 'horns.svg', default: false, offensive: false},
  {id: 'thumbs-up-side', file: 'thumbs-up-side.svg', default: false, offensive: false},
  {id: 'middle-finger-offensive', file: 'middle-finger-offensive.svg', default: false, offensive: true},
  {id: 'fist-front', file: 'fist-front.svg', default: false, offensive: false},
  {id: 'ok-sign', file: 'ok-sign.svg', default: false, offensive: false},
  {id: 'thumbs-up', file: 'thumbs-up.svg', default: false, offensive: false},
  {id: 'horns-tilted', file: 'horns-tilted.svg', default: false, offensive: false},
  {id: 'thumbs-down', file: 'thumbs-down.svg', default: false, offensive: false},
  {id: 'fist-side', file: 'fist-side.svg', default: false, offensive: false},
];

const NEUTRAL_SILHOUETTE = new Path2D(
  'M34 148 Q30 143 31 132 L32 112 Q27 107 22 101 Q17 95 21 90 Q25 85 31 90 L37 96 L35 65 Q34 57 41 56 Q48 55 49 63 L51 94 L53 46 Q54 38 61 38 Q69 38 69 46 L68 95 L73 55 Q74 47 81 48 Q88 50 86 58 L82 98 L88 72 Q90 64 97 66 Q104 68 101 77 L94 111 L92 135 Q90 150 76 153 L47 153 Q38 153 34 148 Z',
);
const NEUTRAL_CREASES = new Path2D(
  'M49 72 Q53 76 53 83 M68 73 Q72 77 72 84 M84 78 Q88 81 87 87 M39 109 Q45 115 52 116 M61 121 Q71 125 81 120',
);

/** Dibuja la mano estándar a partir del mismo contorno del asset neutral.svg. */
export const drawNeutralHand = (
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  scale = 1,
) => {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(0.8 * scale, 0.55 * scale);
  ctx.translate(-60, -138);

  const handGradient = ctx.createLinearGradient(25, 42, 96, 146);
  handGradient.addColorStop(0, '#ffe780');
  handGradient.addColorStop(0.48, '#ffcc4d');
  handGradient.addColorStop(1, '#e99a2b');
  ctx.fillStyle = handGradient;
  ctx.strokeStyle = '#21170f';
  ctx.lineWidth = 7;
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';
  ctx.fill(NEUTRAL_SILHOUETTE);
  ctx.stroke(NEUTRAL_SILHOUETTE);

  ctx.save();
  ctx.clip(NEUTRAL_SILHOUETTE);
  for (let row = 0, py = 46; py < 151; row++, py += 12) {
    for (let px = 34 + (row % 2) * 6; px < 104; px += 12) {
      ctx.fillStyle = (row + Math.round(px / 12)) % 2 ? 'rgba(126,72,24,0.22)' : 'rgba(255,244,198,0.45)';
      ctx.beginPath();
      ctx.arc(px, py, 1.05, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  ctx.restore();

  ctx.strokeStyle = '#80501d';
  ctx.lineWidth = 2.5;
  ctx.stroke(NEUTRAL_CREASES);
  ctx.strokeStyle = 'rgba(255,244,203,0.82)';
  ctx.lineWidth = 2.2;
  ctx.beginPath();
  ctx.moveTo(34, 137);
  ctx.quadraticCurveTo(36, 146, 43, 148);
  ctx.stroke();
  ctx.restore();
};
