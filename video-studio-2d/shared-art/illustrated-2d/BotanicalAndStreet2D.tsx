import React, {useId} from 'react';
import {STYLE_2D, celInk} from './IllustratedStyle2D';

/**
 * ESCENOGRAFÍA BOTÁNICA REALISTA, VEHÍCULOS COTIDIANOS Y FÍSICAS 2.5D (v3.0)
 * ---------------------------------------------------------------------------
 * Regla de Fidelidad Anatómica y Cotidiana:
 * - Árboles urbanos naturales (tronco ramificado con raíces, ramas visibles,
 *   follaje asimétrico orgánico en racimos de curvas Bezier con luces/sombras
 *   y hojas sueltas mecidas por el viento — cero círculos tipo paleta).
 * - Mata de plátano botánica (`Musa`: pseudotallo con vainas superpuestas,
 *   pencas anchas arqueadas con rasgaduras naturales de viento en los bordes,
 *   nervadura central curva, venas paralelas y cogollo enrollado).
 * - Vehículos y objetos cotidianos detallados (conos viales reflectantes,
 *   camión de volteo con espejos/pistón/escape, sedán con retrovisores/manijas).
 */

/** Árbol urbano deciduo naturalista con tronco bifurcado, ramas y copa orgánica asimétrica */
export const NaturalStreetTree2D: React.FC<{
  x: number;
  y: number;
  scale?: number;
  night?: boolean;
  frame: number;
  seed?: number;
}> = ({x, y, scale = 1, night = false, frame, seed = 1}) => {
  const sway = Math.sin(frame * 0.045 + seed) * 3.2;
  const darkLeaf = night ? '#064e3b' : '#14532d';
  const midLeaf = night ? '#047857' : '#15803d';
  const brightLeaf = night ? '#10b981' : '#22c55e';
  const sunLeaf = night ? '#34d399' : '#86efac';

  return (
    <g transform={`translate(${x} ${y}) scale(${scale})`}>
      {/* Alcorque / cajete en la banqueta */}
      <ellipse cx={0} cy={2} rx={34} ry={8} fill="#3f2718" {...celInk(3)} />

      {/* Tronco orgánico ensanchado en la base + ramas primarias visibles */}
      <path
        d="M -18 2 C -12 -28 -11 -68 -13 -108 L -38 -142 L -28 -148 L -6 -118 L 6 -152 L 15 -148 L 8 -112 L 34 -136 L 40 -128 L 11 -96 C 12 -62 13 -26 20 2 Z"
        fill="#5c341d"
        {...celInk(3.6)}
      />
      {/* Textura de corteza */}
      <path d="M -4 -10 L -3 -58 M 4 -24 L 5 -82" stroke="#3b1f0e" strokeWidth={2.4} strokeLinecap="round" />

      {/* Copa asimétrica natural en 4 masas orgánicas escalonadas */}
      <g transform={`translate(${sway} -146)`}>
        {/* Masa trasera en sombra */}
        <path
          d="M -78 24 C -96 8 -92 -28 -64 -38 C -58 -68 -18 -78 12 -64 C 46 -76 84 -54 82 -22 C 98 -6 92 26 64 32 C 28 42 -42 40 -78 24 Z"
          fill={darkLeaf}
          {...celInk(3.8)}
        />
        {/* Ramitas asomando entre huecos del follaje */}
        <path d="M -26 28 L -42 8 M 24 26 L 44 6" stroke="#452412" strokeWidth={4.5} strokeLinecap="round" />

        {/* Racimo medio izquierdo */}
        <path
          d="M -72 12 C -84 -10 -66 -38 -38 -36 C -26 -58 10 -54 18 -30 C 24 -10 2 18 -26 18 C -48 22 -64 20 -72 12 Z"
          fill={midLeaf}
          {...celInk(3.4)}
        />
        {/* Racimo medio derecho */}
        <path
          d="M -6 -12 C 6 -44 48 -52 68 -26 C 86 -12 78 20 50 22 C 22 26 -12 14 -6 -12 Z"
          fill={midLeaf}
          {...celInk(3.4)}
        />
        {/* Racimo superior iluminado por el sol */}
        <path
          d="M -44 -26 C -48 -52 -16 -70 12 -58 C 36 -66 62 -46 52 -22 C 36 -6 -24 -4 -44 -26 Z"
          fill={brightLeaf}
          {...celInk(3.4)}
        />
        {/* Detalles de hojas individuales iluminadas */}
        <path
          d="M -24 -44 Q -8 -56 8 -46 M 18 -42 Q 34 -48 42 -32 M -52 -10 Q -40 -22 -26 -14"
          fill="none"
          stroke={sunLeaf}
          strokeWidth={4}
          strokeLinecap="round"
          opacity={0.75}
        />
      </g>
    </g>
  );
};

/** Cono vial cotidiano con doble banda reflectante plateada */
export const TrafficCone2D: React.FC<{x: number; y: number; scale?: number}> = ({x, y, scale = 1}) => (
  <g transform={`translate(${x} ${y}) scale(${scale})`}>
    <ellipse cx={6} cy={6} rx={30} ry={8} fill="#090d16" opacity={0.35} />
    <polygon points="-28,4 28,4 22,-6 -22,-6" fill="#ea580c" {...celInk(3.4)} />
    <path d="M -18 -4 L -7 -62 L 7 -62 L 18 -4 Z" fill="#f97316" {...celInk(3.6)} />
    <polygon points="-11,-38 11,-38 13,-26 -13,-26" fill="#f8fafc" {...celInk(2.4)} />
    <polygon points="-8.5,-52 8.5,-52 10,-43 -10,-43" fill="#f8fafc" {...celInk(2.4)} />
  </g>
);

/** Hojas sueltas y partículas mecidas por el aire (elementos libres en escena) */
export const FloatingStreetLeaves2D: React.FC<{width: number; height: number; frame: number; count?: number}> = ({
  width,
  height,
  frame,
  count = 6,
}) => (
  <g pointerEvents="none">
    {Array.from({length: count}).map((_, i) => {
      const lx = ((i * 233 + frame * (4.2 + (i % 3))) % (width + 240)) - 120;
      const ly = height * 0.44 + Math.sin(frame * 0.05 + i * 1.7) * 95 + i * 52;
      const rot = frame * (3 + i) + i * 45;
      return (
        <g key={i} transform={`translate(${lx} ${ly}) rotate(${rot})`}>
          <path d="M -11 0 Q 0 -9 11 0 Q 0 9 -11 0 Z" fill={i % 2 === 0 ? '#22c55e' : '#eab308'} {...celInk(2.2)} />
          <line x1={-9} y1={0} x2={9} y2={0} stroke={STYLE_2D.ink} strokeWidth={1.5} />
        </g>
      );
    })}
  </g>
);

export const StreetStage2D: React.FC<{
  width: number;
  height: number;
  night?: boolean;
  wet?: boolean;
  frame: number;
}> = ({width, height, night = false, wet = false, frame}) => {
  const uid = useId().replace(/:/g, '');
  const winGlowId = `win-warm3-${uid}`;
  const lampGlowId = `lamp-halo3-${uid}`;
  const roadGradId = `road-grad3-${uid}`;

  const horizonY = height * 0.56;
  const roadTopY = height * 0.64;

  return (
    <g>
      <defs>
        <linearGradient id={winGlowId} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={night ? '#fef08a' : '#bae6fd'} />
          <stop offset="100%" stopColor={night ? '#ea580c' : '#38bdf8'} />
        </linearGradient>
        <radialGradient id={lampGlowId} cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#fde047" stopOpacity={night ? 0.55 : 0.25} />
          <stop offset="100%" stopColor="#fde047" stopOpacity={0} />
        </radialGradient>
        <linearGradient id={roadGradId} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={night ? '#1e293b' : '#334155'} />
          <stop offset="100%" stopColor={night ? '#0f172a' : '#1e293b'} />
        </linearGradient>
      </defs>

      {/* Silueta urbana lejana */}
      <g opacity={night ? 0.45 : 0.35}>
        {[
          {x: -180, w: 190, h: 430},
          {x: 30, w: 160, h: 490},
          {x: 220, w: 210, h: 440},
          {x: 470, w: 180, h: 520},
          {x: 690, w: 220, h: 460},
          {x: 940, w: 210, h: 480},
        ].map((s, i) => (
          <rect key={i} x={s.x} y={horizonY - s.h} width={s.w} height={s.h} rx={6} fill={night ? '#0f172a' : '#1e3a8a'} />
        ))}
      </g>

      {/* Cables eléctricos urbanos con catenaria realista */}
      <g opacity={0.42}>
        <path d={`M -260 ${horizonY - 390} Q 260 ${horizonY - 340} 680 ${horizonY - 395} Q 980 ${horizonY - 355} 1340 ${horizonY - 390}`} fill="none" stroke={STYLE_2D.ink} strokeWidth={2.5} />
        <path d={`M -260 ${horizonY - 372} Q 260 ${horizonY - 320} 680 ${horizonY - 376} Q 980 ${horizonY - 336} 1340 ${horizonY - 372}`} fill="none" stroke={STYLE_2D.ink} strokeWidth={2} />
      </g>

      {/* Edificio Izquierdo Extremo */}
      <g transform={`translate(-240 ${horizonY})`}>
        <rect x={0} y={-340} width={220} height={340} fill={night ? '#334155' : '#d97706'} {...celInk(3.8)} />
        <polygon points="220,-340 255,-320 255,0 220,0" fill={night ? '#1e293b' : '#9a3412'} {...celInk(3.6)} />
        <rect x={-10} y={-358} width={240} height={22} rx={4} fill={night ? '#475569' : '#78350f'} {...celInk(3.6)} />
      </g>

      {/* EDIFICIO A: Panadería / Cafetería de Ladrillo */}
      <g transform={`translate(10 ${horizonY})`}>
        <polygon points="260,-370 298,-346 298,0 260,0" fill={night ? '#312e81' : '#9a3412'} {...celInk(3.8)} />
        <rect x={0} y={-370} width={260} height={370} fill={night ? '#4338ca' : '#ea580c'} {...celInk(4.2)} />
        {[-310, -250, -190, -130].map((by, i) => (
          <line key={i} x1={16} y1={by} x2={244} y2={by} stroke="#000000" strokeWidth={2} opacity={0.14} />
        ))}
        <polygon points="-14,-370 18,-435 246,-435 274,-370" fill={night ? '#1e1b4b' : '#451a03'} {...celInk(4.2)} />
        <rect x={-16} y={-376} width={292} height={16} rx={4} fill={night ? '#6366f1' : '#fed7aa'} {...celInk(3.4)} />
        {[44, 152].map((wx, i) => (
          <g key={i} transform={`translate(${wx} -320)`}>
            <path d="M 0 88 L 0 28 A 32 32 0 0 1 64 28 L 64 88 Z" fill={`url(#${winGlowId})`} {...celInk(3.6)} />
            <line x1={32} y1={-4} x2={32} y2={88} stroke={STYLE_2D.ink} strokeWidth={3} />
            <line x1={0} y1={44} x2={64} y2={44} stroke={STYLE_2D.ink} strokeWidth={3} />
            <rect x={-6} y={86} width={76} height={10} rx={3} fill="#e2e8f0" {...celInk(2.8)} />
          </g>
        ))}
        <rect x={30} y={-222} width={200} height={8} fill="#1e293b" {...celInk(2.6)} />
        <g transform="translate(18 -148)">
          <polygon points="0,0 224,0 238,38 -14,38" fill="#dc2626" {...celInk(3.6)} />
          {[28, 84, 140, 196].map((sx, i) => (
            <polygon key={i} points={`${sx},0 ${sx + 28},0 ${sx + 32},38 ${sx + 2},38`} fill="#fff8e7" {...celInk(2.4)} />
          ))}
        </g>
        <rect x={28} y={-102} width={118} height={74} rx={6} fill={`url(#${winGlowId})`} {...celInk(3.6)} />
        <rect x={166} y={-102} width={62} height={102} rx={4} fill="#78350f" {...celInk(3.6)} />
        <circle cx={216} cy={-48} r={4} fill="#facc15" />
      </g>

      {/* EDIFICIO B: Cantera y Arco Monumental */}
      <g transform={`translate(316 ${horizonY})`}>
        <polygon points="350,-420 388,-395 388,0 350,0" fill={night ? '#1e293b' : '#475569'} {...celInk(3.8)} />
        <rect x={0} y={-420} width={350} height={420} fill={night ? '#334155' : '#94a3b8'} {...celInk(4.2)} />
        {[-370, -320, -270, -220, -170, -120, -70].map((sy, row) => (
          <g key={row} opacity={0.32}>
            <line x1={6} y1={sy} x2={344} y2={sy} stroke={STYLE_2D.ink} strokeWidth={2.4} />
            {[60, 140, 220, 300].map((bx, col) => (
              <line key={col} x1={bx + (row % 2) * 35} y1={sy} x2={bx + (row % 2) * 35} y2={sy + 50} stroke={STYLE_2D.ink} strokeWidth={2.2} />
            ))}
          </g>
        ))}
        <rect x={-14} y={-442} width={378} height={26} rx={4} fill={night ? '#475569' : '#cbd5e1'} {...celInk(3.8)} />
        <rect x={-8} y={-416} width={366} height={12} fill={night ? '#1e293b' : '#64748b'} {...celInk(3)} />
        {[38, 145, 252].map((wx, i) => (
          <g key={i} transform={`translate(${wx} -365)`}>
            <path d="M 0 92 L 0 30 A 30 30 0 0 1 60 30 L 60 92 Z" fill={`url(#${winGlowId})`} {...celInk(3.6)} />
            <line x1={30} y1={0} x2={30} y2={92} stroke={STYLE_2D.ink} strokeWidth={2.8} />
            <line x1={0} y1={48} x2={60} y2={48} stroke={STYLE_2D.ink} strokeWidth={2.8} />
          </g>
        ))}
        <path d="M 85 0 L 85 -115 A 90 90 0 0 1 265 -115 L 265 0 Z" fill="#090d16" {...celInk(4.5)} />
        <path
          d="M 65 0 L 65 -115 A 110 110 0 0 1 285 -115 L 285 0 L 265 0 L 265 -115 A 90 90 0 0 0 85 -115 L 85 0 Z"
          fill={night ? '#64748b' : '#cbd5e1'}
          {...celInk(3.6)}
        />
        <polygon points="162,-232 188,-232 182,-198 168,-198" fill={night ? '#94a3b8' : '#e2e8f0'} {...celInk(3.2)} />
      </g>

      {/* EDIFICIO C: Departamentos con Balcones */}
      <g transform={`translate(708 ${horizonY})`}>
        <polygon points="330,-390 372,-366 372,0 330,0" fill={night ? '#134e4a' : '#0f766e'} {...celInk(3.8)} />
        <rect x={0} y={-390} width={330} height={390} fill={night ? '#115e59' : '#14b8a6'} {...celInk(4.2)} />
        <rect x={-12} y={-412} width={354} height={24} rx={5} fill={night ? '#0f172a' : '#fef3c7'} {...celInk(3.8)} />
        <rect x={210} y={-462} width={68} height={50} rx={8} fill="#64748b" {...celInk(3.4)} />
        {[-330, -210].map((wy, rIdx) =>
          [44, 196].map((wx, cIdx) => (
            <g key={`${rIdx}-${cIdx}`} transform={`translate(${wx} ${wy})`}>
              <rect x={0} y={0} width={84} height={82} rx={6} fill={`url(#${winGlowId})`} {...celInk(3.6)} />
              <line x1={42} y1={0} x2={42} y2={82} stroke={STYLE_2D.ink} strokeWidth={3} />
              <rect x={-6} y={76} width={96} height={16} rx={4} fill="#b45309" {...celInk(2.8)} />
            </g>
          )),
        )}
        <path d="M 125 0 L 125 -86 A 38 38 0 0 1 201 -86 L 201 0 Z" fill="#451a03" {...celInk(3.8)} />
      </g>

      <g transform={`translate(1078 ${horizonY})`}>
        <rect x={0} y={-350} width={260} height={350} fill={night ? '#3b0764' : '#e11d48'} {...celInk(3.8)} />
      </g>

      {/* Banqueta en perspectiva */}
      <rect x={-420} y={horizonY} width={width + 840} height={roadTopY - horizonY - 22} fill={night ? '#475569' : '#e2e8f0'} {...celInk(4)} />
      <rect x={-420} y={roadTopY - 22} width={width + 840} height={22} fill={night ? '#1e293b' : '#94a3b8'} {...celInk(3.8)} />
      {Array.from({length: 14}).map((_, i) => (
        <line
          key={i}
          x1={(i - 2) * 140 + 50}
          y1={horizonY}
          x2={(i - 2) * 140 - 15}
          y2={roadTopY - 22}
          stroke={STYLE_2D.ink}
          strokeWidth={2.4}
          opacity={0.35}
        />
      ))}
      <rect x={width * 0.78} y={roadTopY - 20} width={92} height={18} rx={3} fill="#0f172a" {...celInk(2.8)} />

      {/* ÁRBOLES BOTÁNICOS NATURALISTAS plantados en alcorques reales sobre la banqueta */}
      <NaturalStreetTree2D x={298} y={horizonY + 28} scale={0.96} night={night} frame={frame} seed={1} />
      <NaturalStreetTree2D x={692} y={horizonY + 28} scale={1.04} night={night} frame={frame} seed={3} />
      <NaturalStreetTree2D x={1058} y={horizonY + 28} scale={0.92} night={night} frame={frame} seed={5} />

      {/* Faroles clásicos con halo luminoso */}
      {[155, 895].map((lx, i) => (
        <g key={i} transform={`translate(${lx} ${horizonY + 24})`}>
          <circle cx={0} cy={-178} r={95} fill={`url(#${lampGlowId})`} />
          <rect x={-5} y={-165} width={10} height={165} fill="#1e293b" {...celInk(3)} />
          <polygon points="-18,-165 18,-165 24,-195 -24,-195" fill="#fef08a" {...celInk(3.4)} />
          <polygon points="-28,-195 28,-195 0,-212" fill="#0f172a" {...celInk(3.2)} />
        </g>
      ))}

      {/* Asfalto con sombras proyectadas y agregado */}
      <rect x={-420} y={roadTopY} width={width + 840} height={height - roadTopY + 420} fill={`url(#${roadGradId})`} {...celInk(4.2)} />
      <polygon
        points={`-420,${roadTopY} ${width + 420},${roadTopY} ${width + 260},${roadTopY + 95} -420,${roadTopY + 135}`}
        fill="#090d16"
        opacity={0.28}
      />

      {wet && (
        <rect
          x={-420}
          y={roadTopY}
          width={width + 840}
          height={height - roadTopY + 420}
          fill="#38bdf8"
          opacity={0.14 + Math.sin(frame * 0.08) * 0.04}
        />
      )}

      {[-220, 45, 310, 575, 840, 1105].map((lx, i) => (
        <polygon
          key={i}
          points={`${lx},${roadTopY + 132} ${lx + 158},${roadTopY + 132} ${lx + 148},${roadTopY + 152} ${lx - 10},${roadTopY + 152}`}
          fill="#facc15"
          {...celInk(3.2)}
        />
      ))}

      {Array.from({length: 42}).map((_, i) => (
        <circle
          key={i}
          cx={((i * 137 + 41) % (width + 200)) - 100}
          cy={roadTopY + 26 + ((i * 83) % 440)}
          r={2 + (i % 3) * 1.3}
          fill={i % 3 === 0 ? '#64748b' : '#090d16'}
          opacity={0.35}
        />
      ))}
    </g>
  );
};

export const PotholeAndCracks2D: React.FC<{
  cx: number;
  cy: number;
  stage: 'fresh' | 'cracking' | 'spiderweb' | 'broken';
  progress?: number;
  waterFilled?: boolean;
}> = ({cx, cy, stage, progress = 1, waterFilled = false}) => (
  <g transform={`translate(${cx} ${cy})`}>
    <ellipse cx={0} cy={4} rx={174} ry={62} fill="#0f172a" opacity={0.45} />
    <ellipse cx={0} cy={0} rx={168} ry={58} fill={stage === 'fresh' ? '#1e293b' : '#273449'} {...celInk(4.2)} />
    {stage === 'broken' && (
      <g>
        <path
          d="M -124 -8 C -108 -46 -24 -52 52 -42 C 118 -30 140 4 114 32 C 80 56 -34 58 -100 36 C -128 24 -134 8 -124 -8 Z"
          fill="#475569"
          {...celInk(4.4)}
        />
        <path
          d="M -114 4 C -96 -28 -18 -34 48 -24 C 106 -14 124 12 98 34 C 68 52 -32 54 -94 34 Z"
          fill={waterFilled ? '#0284c7' : '#451a03'}
          {...celInk(3.6)}
        />
        <path
          d="M -86 12 C -64 -10 16 -14 74 0 C 88 8 78 26 38 34 C -18 42 -74 28 -86 12 Z"
          fill={waterFilled ? '#38bdf8' : '#291005'}
          opacity={0.85}
        />
        <polygon points="-146,14 -120,4 -112,24 -140,28" fill="#334155" {...celInk(3.2)} />
        <polygon points="118,-26 146,-18 138,0 112,-10" fill="#334155" {...celInk(3.2)} />
      </g>
    )}
    {(stage === 'cracking' || stage === 'spiderweb' || stage === 'broken') && (
      <g opacity={Math.min(1, progress)}>
        <path
          d="M -128 -8 L -82 -20 L -34 -4 L 20 -26 L 72 -10 L 128 -22"
          fill="none"
          stroke="#090d16"
          strokeWidth={6}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <path d="M -34 -4 L -14 20 L 30 30 L 84 18" fill="none" stroke="#090d16" strokeWidth={4.8} strokeLinecap="round" />
        {stage !== 'cracking' && (
          <>
            <path d="M -82 -20 L -104 16 L -54 32" fill="none" stroke="#090d16" strokeWidth={4.2} strokeLinecap="round" />
            <path d="M 20 -26 L 44 -46 M 72 -10 L 102 18 M -14 20 L -44 40" fill="none" stroke="#090d16" strokeWidth={3.6} strokeLinecap="round" />
          </>
        )}
      </g>
    )}
  </g>
);

/**
 * MATA DE PLÁTANO BOTÁNICA REALISTA (`Musa` anatomy):
 * - Pseudotallo con vainas fibrosas superpuestas y montículo de tierra húmeda.
 * - Pencas anchas arqueadas y caídas por gravedad con rasgaduras naturales de
 *   viento en los bordes, nervadura central curva crema-verde y cogollo central enrollado.
 */
export const BananaPlant2D: React.FC<{
  x: number;
  y: number;
  scale?: number;
  frame: number;
  inPot?: boolean;
  extraLeaf?: boolean;
}> = ({x, y, scale = 1, frame, inPot = false, extraLeaf = false}) => {
  const sway = Math.sin(frame * 0.075) * 3.8;

  const fronds = [
    // Penca baja izquierda arqueada con caída natural y muesca de viento
    {
      path: `M 0 0 C -36 -28 -88 -54 -146 -26 C -162 -18 -172 -4 -158 4 C -126 -4 -108 6 -116 14 C -100 16 -62 12 0 4 Z`,
      midrib: `M 0 0 Q -78 -36 -156 -6`,
      fill: '#15803d',
      shade: '#14532d',
      rot: sway * 0.9,
    },
    // Penca baja derecha arqueada con caída natural
    {
      path: `M 0 0 C 38 -26 92 -52 150 -22 C 166 -14 174 0 160 8 C 128 0 112 10 118 18 C 102 20 64 14 0 4 Z`,
      midrib: `M 0 0 Q 82 -34 158 -2`,
      fill: '#15803d',
      shade: '#14532d',
      rot: -sway * 0.85,
    },
    // Penca alta izquierda majestuosa con rasgadura botánica
    {
      path: `M 0 -6 C -26 -54 -76 -112 -134 -108 C -152 -106 -160 -92 -142 -82 C -114 -76 -98 -64 -108 -56 C -88 -48 -42 -26 0 -2 Z`,
      midrib: `M 0 -4 Q -68 -88 -142 -96`,
      fill: '#16a34a',
      shade: '#15803d',
      rot: sway * 1.1,
    },
    // Penca alta derecha majestuosa
    {
      path: `M 0 -6 C 28 -56 78 -116 138 -110 C 156 -108 162 -92 144 -82 C 116 -76 100 -62 110 -54 C 90 -46 44 -26 0 -2 Z`,
      midrib: `M 0 -4 Q 70 -90 144 -98`,
      fill: '#22c55e',
      shade: '#16a34a',
      rot: -sway * 1.05,
    },
  ];

  return (
    <g transform={`translate(${x} ${y}) scale(${scale})`}>
      {inPot ? (
        <g transform="translate(0 18)">
          <ellipse cx={16} cy={64} rx={54} ry={12} fill="#090d16" opacity={0.35} />
          <path d="M -48 -12 L 48 -12 L 36 62 L -36 62 Z" fill="#c2410c" {...celInk(4.2)} />
          <path d="M 12 -12 L 46 -12 L 35 60 L 8 60 Z" fill="#9a3412" opacity={0.55} />
          <rect x={-56} y={-28} width={112} height={20} rx={6} fill="#ea580c" {...celInk(4.2)} />
          <ellipse cx={0} cy={-26} rx={46} ry={9} fill="#3b1806" {...celInk(3)} />
        </g>
      ) : (
        /* Montículo de tierra oscura húmeda en la base del tallo */
        <path d="M -38 8 Q 0 -10 38 8 Q 18 16 -18 16 Z" fill="#3b1806" {...celInk(3.2)} />
      )}

      {/* Pseudotallo botánico con vainas fibrosas cruzadas */}
      <path d="M -18 8 C -15 -26 -12 -58 -10 -86 L 10 -86 C 12 -58 15 -26 18 8 Z" fill="#65a30d" {...celInk(4)} />
      <path d="M -14 -12 Q 2 -38 11 -72 M 14 -6 Q -3 -34 -9 -68" fill="none" stroke="#365314" strokeWidth={3} strokeLinecap="round" />

      {/* Pencas arqueadas orgánicas */}
      <g transform="translate(0 -82)">
        {fronds.map((f, idx) => (
          <g key={idx} transform={`rotate(${f.rot})`}>
            <path d={f.path} fill={f.fill} {...celInk(3.8)} />
            <path d={f.midrib} fill="none" stroke="#d9f99d" strokeWidth={4.2} strokeLinecap="round" />
          </g>
        ))}

        {/* Cogollo central enrollado ("hoja cigarro" real de plátano) / hoja nueva */}
        <g transform={`rotate(${sway * 1.4})`}>
          {extraLeaf ? (
            <>
              <path
                d="M 0 0 C -22 -48 -18 -118 4 -146 C 24 -116 22 -48 0 0 Z"
                fill="#84cc16"
                {...celInk(3.6)}
              />
              <path d="M 0 -2 Q -2 -74 4 -138" fill="none" stroke="#ecfccb" strokeWidth={3.6} strokeLinecap="round" />
            </>
          ) : (
            <path d="M -5 2 C -9 -34 -4 -74 3 -92 C 9 -70 8 -32 4 2 Z" fill="#a3e635" {...celInk(3.4)} />
          )}
        </g>
      </g>
    </g>
  );
};

export const FluidMudJet2D: React.FC<{
  x: number;
  y: number;
  frame: number;
  direction?: 1 | -1;
}> = ({x, y, frame, direction = 1}) => {
  const pulse = 0.75 + Math.abs(Math.sin(frame * 0.34)) * 0.45;
  const rippleR = ((frame * 5) % 88) + 18;

  return (
    <g transform={`translate(${x} ${y}) scale(${direction} 1)`}>
      <ellipse cx={0} cy={4} rx={rippleR} ry={rippleR * 0.3} fill="none" stroke="#7dd3fc" strokeWidth={4} opacity={1 - rippleR / 112} />
      <path
        d={`M 0 0 Q ${68 * pulse} ${-200 * pulse} ${182 * pulse} ${-48 * pulse}`}
        fill="none"
        stroke={STYLE_2D.ink}
        strokeWidth={25}
        strokeLinecap="round"
      />
      <path
        d={`M 0 0 Q ${68 * pulse} ${-200 * pulse} ${182 * pulse} ${-48 * pulse}`}
        fill="none"
        stroke="#78350f"
        strokeWidth={17}
        strokeLinecap="round"
      />
      <path
        d={`M 6 -6 Q ${68 * pulse} ${-194 * pulse} ${172 * pulse} ${-52 * pulse}`}
        fill="none"
        stroke="#38bdf8"
        strokeWidth={7.5}
        strokeLinecap="round"
        opacity={0.9}
      />
      {[0.22, 0.46, 0.7, 0.92].map((t, i) => {
        const phase = (t + (frame * 0.06) % 1) % 1;
        const gx = phase * 212 * pulse;
        const gy = -Math.sin(phase * Math.PI) * 165 * pulse - 18;
        const rot = (phase - 0.45) * 95;
        return (
          <ellipse
            key={i}
            cx={gx}
            cy={gy}
            rx={14}
            ry={6}
            transform={`rotate(${rot} ${gx} ${gy})`}
            fill={i % 2 === 0 ? '#38bdf8' : '#92400e'}
            {...celInk(2.8)}
          />
        );
      })}
    </g>
  );
};

/** Camión pesado realista con pistón hidráulico, espejos laterales, loderas y anillos de humo sueltos */
export const HeavyTruck2D: React.FC<{x: number; y: number; scale?: number; frame: number; flipX?: boolean}> = ({
  x,
  y,
  scale = 1,
  frame,
  flipX = false,
}) => {
  const rumble = Math.sin(frame * 0.9) * 3;
  const wheelRot = (frame * 14) % 360;
  return (
    <g transform={`translate(${x} ${y + rumble}) scale(${flipX ? -scale : scale} ${scale})`}>
      <ellipse cx={12} cy={80} rx={228} ry={24} fill="#090d16" opacity={0.38} />
      {/* Bocanadas de humo sueltas saliendo del escape */}
      {[0, 1, 2].map((pIdx) => {
        const prog = ((frame * 0.04 + pIdx * 0.33) % 1);
        return (
          <circle
            key={pIdx}
            cx={38 - prog * 55}
            cy={-132 - prog * 48}
            r={8 + prog * 14}
            fill="#cbd5e1"
            opacity={(1 - prog) * 0.45}
          />
        );
      })}
      <rect x={32} y={-126} width={14} height={68} rx={4} fill="#64748b" {...celInk(3.4)} />
      {/* Pistón hidráulico entre cabina y volquete */}
      <rect x={40} y={-52} width={12} height={74} fill="#94a3b8" {...celInk(2.8)} />
      {/* Volquete metálico realista */}
      <polygon points="-222,-102 36,-102 48,-84 -208,-84" fill="#f8fafc" {...celInk(3.6)} />
      <rect x={-218} y={-90} width={256} height={134} rx={8} fill="#e2e8f0" {...celInk(4.5)} />
      <rect x={-218} y={8} width={256} height={36} rx={5} fill="#94a3b8" {...celInk(3.6)} />
      {[-172, -116, -60, -6].map((rx, i) => (
        <rect key={i} x={rx} y={-82} width={11} height={86} rx={3} fill="#cbd5e1" {...celInk(2.4)} />
      ))}
      {/* Loderas traseras flexibles */}
      <path d={`M -194 44 Q ${-198 - Math.sin(frame * 0.4) * 5} 68 -192 74`} fill="none" stroke="#18181b" strokeWidth={8} strokeLinecap="round" />
      {/* Cabina roja con espejo retrovisor y manija */}
      <path d="M 48 -74 L 158 -74 L 198 -12 L 204 44 L 48 44 Z" fill="#dc2626" {...celInk(4.5)} />
      <path d="M 48 10 L 202 10 L 204 44 L 48 44 Z" fill="#991b1b" />
      <path d="M 66 -56 L 148 -56 L 176 -12 L 66 -12 Z" fill="#38bdf8" {...celInk(3.6)} />
      <line x1={84} y1={-48} x2={110} y2={-18} stroke="#ffffff" strokeWidth={6} strokeLinecap="round" opacity={0.75} />
      {/* Retrovisor exterior y manija */}
      <rect x={156} y={-44} width={12} height={26} rx={4} fill="#1e293b" {...celInk(2.8)} />
      <rect x={76} y={4} width={22} height={6} rx={3} fill="#cbd5e1" {...celInk(2.2)} />
      {/* Parrilla cromada + faro */}
      <rect x={188} y={-4} width={18} height={26} rx={3} fill="#e2e8f0" {...celInk(3)} />
      <rect x={182} y={20} width={28} height={22} rx={6} fill="#cbd5e1" {...celInk(3.6)} />
      <circle cx={188} cy={4} r={8} fill="#fef08a" {...celInk(3)} />

      {[-148, -62, 136].map((wx, i) => (
        <g key={i} transform={`translate(${wx} 54) rotate(${wheelRot})`}>
          <circle cx={0} cy={0} r={35} fill="#18181b" {...celInk(4.4)} />
          <circle cx={0} cy={0} r={19} fill="#cbd5e1" {...celInk(3.2)} />
          <circle cx={0} cy={0} r={7} fill="#475569" {...celInk(2.4)} />
          {[0, 60, 120, 180, 240, 300].map((deg) => (
            <circle
              key={deg}
              cx={Math.cos((deg * Math.PI) / 180) * 13}
              cy={Math.sin((deg * Math.PI) / 180) * 13}
              r={2.2}
              fill={STYLE_2D.ink}
            />
          ))}
        </g>
      ))}
    </g>
  );
};

/** Sedán cotidiano realista con espejos, manijas, calaveras y haz de faros */
export const StylizedCar2D: React.FC<{x: number; y: number; scale?: number; frame: number; color?: string}> = ({
  x,
  y,
  scale = 1,
  frame,
  color = '#14b8a6',
}) => {
  const bob = Math.sin(frame * 0.6) * 2.2;
  const wheelRot = (frame * 16) % 360;
  return (
    <g transform={`translate(${x} ${y + bob}) scale(${scale})`}>
      <ellipse cx={8} cy={46} rx={142} ry={16} fill="#090d16" opacity={0.36} />
      <path d="M -132 24 L -126 -16 L -68 -58 L 58 -58 L 106 -14 L 138 -6 L 138 24 Z" fill={color} {...celInk(4.2)} />
      <rect x={-130} y={4} width={268} height={20} fill="#090d16" opacity={0.22} />
      <path d="M -60 -46 L -6 -46 L -6 -12 L -84 -12 Z" fill="#1e293b" {...celInk(3.2)} />
      <path d="M 8 -46 L 52 -46 L 86 -12 L 8 -12 Z" fill="#38bdf8" {...celInk(3.2)} />
      {/* Manijas de puertas + espejo lateral */}
      <rect x={-38} y={-2} width={18} height={5} rx={2.5} fill="#e2e8f0" {...celInk(2)} />
      <rect x={22} y={-2} width={18} height={5} rx={2.5} fill="#e2e8f0" {...celInk(2)} />
      <ellipse cx={78} cy={-14} rx={9} ry={6} fill={color} {...celInk(2.6)} />
      {/* Calavera roja trasera + faro delantero */}
      <rect x={-132} y={-8} width={10} height={16} rx={3} fill="#ef4444" {...celInk(2.4)} />
      <rect x={-136} y={12} width={22} height={12} rx={4} fill="#cbd5e1" {...celInk(2.8)} />
      <rect x={118} y={12} width={24} height={12} rx={4} fill="#cbd5e1" {...celInk(2.8)} />
      <circle cx={130} cy={2} r={8} fill="#fef08a" {...celInk(3)} />
      {[-78, 78].map((wx, i) => (
        <g key={i} transform={`translate(${wx} 26) rotate(${wheelRot})`}>
          <circle cx={0} cy={0} r={25} fill="#18181b" {...celInk(3.8)} />
          <circle cx={0} cy={0} r={12} fill="#e2e8f0" {...celInk(2.8)} />
          <circle cx={0} cy={0} r={4} fill="#475569" />
        </g>
      ))}
    </g>
  );
};

export const UndergroundCutaway2D: React.FC<{
  width: number;
  height: number;
  frame: number;
  mode: 'clogged-lake' | 'pumping-sponge' | 'fixed-drain';
}> = ({width, height, frame, mode}) => {
  const surfaceY = height * 0.44;
  const pumpOffset = mode === 'pumping-sponge' ? Math.sin(frame * 0.25) * 14 : 0;

  return (
    <g>
      <rect x={-420} y={surfaceY} width={width + 840} height={58} fill="#1e293b" {...celInk(4.4)} />
      <rect x={-420} y={surfaceY} width={width + 840} height={12} fill="#475569" {...celInk(3)} />
      <rect
        x={-420}
        y={surfaceY + 58}
        width={width + 840}
        height={250}
        fill={mode === 'fixed-drain' ? '#64748b' : '#78350f'}
        {...celInk(4.2)}
      />
      <rect
        x={-420}
        y={surfaceY + 308}
        width={width + 840}
        height={height - (surfaceY + 308) + 420}
        fill="#3b1806"
        {...celInk(4.2)}
      />
      {/* Raíces finas orgánicas bajo tierra */}
      <path d={`M 140 ${surfaceY + 58} Q 128 ${surfaceY + 102} 148 ${surfaceY + 134} M 136 ${surfaceY + 95} L 112 ${surfaceY + 118}`} fill="none" stroke="#451a03" strokeWidth={3.5} strokeLinecap="round" />

      {Array.from({length: 18}).map((_, i) => (
        <ellipse
          key={i}
          cx={40 + ((i * 149) % (width - 80))}
          cy={surfaceY + 360 + ((i * 97) % 420)}
          rx={32 + (i % 3) * 14}
          ry={16 + (i % 2) * 6}
          fill="#271003"
          opacity={0.55}
          {...celInk(2.6)}
        />
      ))}

      {mode === 'fixed-drain' &&
        Array.from({length: 34}).map((_, i) => (
          <polygon
            key={i}
            points="0,-12 18,-6 14,12 -14,10 -18,-4"
            transform={`translate(${50 + ((i * 107) % (width - 100))} ${surfaceY + 86 + ((i * 53) % 190)}) rotate(${(i * 37) % 180})`}
            fill={i % 2 === 0 ? '#cbd5e1' : '#94a3b8'}
            {...celInk(2.6)}
          />
        ))}

      {mode !== 'fixed-drain' && (
        <g>
          <path
            d={`M 70 ${surfaceY + 132 + pumpOffset} Q 330 ${surfaceY + 88 - pumpOffset} 540 ${surfaceY + 130 + pumpOffset} Q 770 ${surfaceY + 168 - pumpOffset} 1010 ${surfaceY + 126} L 1010 ${surfaceY + 306} L 70 ${surfaceY + 306} Z`}
            fill="#0284c7"
            opacity={0.84}
            {...celInk(3.8)}
          />
          <path
            d={`M 90 ${surfaceY + 146 + pumpOffset} Q 330 ${surfaceY + 106 - pumpOffset} 540 ${surfaceY + 144 + pumpOffset} Q 770 ${surfaceY + 180 - pumpOffset} 990 ${surfaceY + 140}`}
            fill="none"
            stroke="#bae6fd"
            strokeWidth={5}
            strokeLinecap="round"
            opacity={0.7}
          />
          {Array.from({length: 12}).map((_, i) => {
            const by = surfaceY + 280 - ((frame * 4 + i * 32) % 180);
            return <circle key={i} cx={140 + i * 74} cy={by} r={7 + (i % 3) * 4} fill="#e0f2fe" opacity={0.85} {...celInk(2.2)} />;
          })}
        </g>
      )}

      <g transform={`translate(${width - 265} ${surfaceY + 202})`}>
        <rect x={0} y={-46} width={300} height={92} rx={12} fill="#94a3b8" {...celInk(4.4)} />
        {[45, 95, 145, 195].map((px, i) => (
          <line key={i} x1={px} y1={-44} x2={px} y2={44} stroke="#475569" strokeWidth={4} />
        ))}
        <ellipse cx={0} cy={0} rx={26} ry={46} fill="#0f172a" {...celInk(4.2)} />
        {mode !== 'fixed-drain' ? (
          <g>
            <circle cx={-8} cy={-12} r={21} fill="#78350f" {...celInk(3.4)} />
            <circle cx={8} cy={14} r={19} fill="#4d7c0f" {...celInk(3.4)} />
            <circle cx={-12} cy={18} r={17} fill="#92400e" {...celInk(3.4)} />
            <path d="M -28 -28 L 28 28 M 28 -28 L -28 28" stroke="#ef4444" strokeWidth={10} strokeLinecap="round" />
          </g>
        ) : (
          <path d={`M -65 12 Q 20 ${-6 + Math.sin(frame * 0.3) * 8} 290 10 L 290 36 L -65 36 Z`} fill="#38bdf8" {...celInk(3.2)} />
        )}
      </g>

      {mode === 'pumping-sponge' &&
        [-150, 0, 150].map((dx, i) => (
          <g key={i} transform={`translate(${width / 2 + dx} ${surfaceY + 115 + pumpOffset * 1.4})`}>
            <path d="M 0 -56 L -24 -16 L -10 -16 L -10 26 L 10 26 L 10 -16 L 24 -16 Z" fill="#facc15" {...celInk(3.4)} />
          </g>
        ))}
    </g>
  );
};
