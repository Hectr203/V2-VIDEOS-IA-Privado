/** Geometría frontal compartida por `boots/front-combat-boot.svg` y el rig Canvas2D. */
export const BOOT_PATHS = {
  body: 'M42 14 Q46 6 61 6 H139 Q154 6 158 14 L160 188 Q161 214 174 235 Q187 257 189 281 L190 307 Q190 318 179 318 H21 Q10 318 10 307 L11 281 Q13 257 26 235 Q39 214 40 188 Z',
  tongue: 'M69 44 Q100 34 131 44 L129 221 Q128 234 117 249 H83 Q72 234 71 221 Z',
  toe: 'M17 285 C18 235 51 215 100 215 C149 215 182 235 183 285 L183 301 H17 Z',
  sole: 'M14 303 H186 V326 Q186 336 175 336 H158 L153 321 H144 L139 336 H113 L109 321 H98 L94 336 H68 L63 321 H53 L48 336 H25 Q14 336 14 326 Z',
} as const;

export const drawFrontBoot = (
  ctx: CanvasRenderingContext2D,
  centerX: number,
  topY: number,
  width: number,
) => {
  const scale = width / 200;
  ctx.save();
  ctx.translate(centerX - 100 * scale, topY);
  ctx.scale(scale, scale);
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';

  const shape = (d: string, fill: string, lineWidth = 9) => {
    const path = new Path2D(d);
    ctx.fillStyle = fill;
    ctx.strokeStyle = '#211f20';
    ctx.lineWidth = lineWidth;
    ctx.fill(path);
    ctx.stroke(path);
  };
  shape(BOOT_PATHS.body, '#b09e70', 10);
  shape(BOOT_PATHS.tongue, '#c3b181', 5);

  // Six pairs of ring eyelets and crossed laces, all facing the viewer.
  for (let row = 0; row < 6; row++) {
    const y = 67 + row * 32;
    ctx.strokeStyle = '#211f20';
    ctx.lineWidth = 8;
    ctx.beginPath();
    if (row % 2 === 0) {
      ctx.moveTo(58, y); ctx.lineTo(142, y + 8);
    } else {
      ctx.moveTo(142, y); ctx.lineTo(58, y + 8);
    }
    ctx.stroke();
    for (const x of [58, 142]) {
      ctx.beginPath();
      ctx.fillStyle = '#e7ddc0';
      ctx.strokeStyle = '#211f20';
      ctx.lineWidth = 7;
      ctx.arc(x, y + 4, 9, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }
  }

  shape(BOOT_PATHS.toe, '#b8a678', 9);
  ctx.strokeStyle = '#211f20';
  ctx.lineWidth = 8;
  ctx.beginPath(); ctx.moveTo(17, 301); ctx.lineTo(183, 301); ctx.stroke();
  shape(BOOT_PATHS.sole, '#b09e70', 9);
  ctx.restore();
};
