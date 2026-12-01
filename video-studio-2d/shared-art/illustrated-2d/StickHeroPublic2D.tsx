import React, {useId} from 'react';
import {CartoonMood, cartoonBlink} from '../cartoon/sharedCartoonStyle';
import {STYLE_2D, celInk} from './IllustratedStyle2D';

/**
 * EDICIÓN PÚBLICA (OPEN-CORE COMMUNITY EDITION) — `StickHeroPublic2D`
 * ---------------------------------------------------------------------------
 * Rig base público del estándar visual 2D Ilustrado para quienes abren el
 * repositorio público:
 * - Cabeza esférica porcelana con volumen interior y expresiones limpias.
 * - Abrigo multicapa y botas con agujetas.
 * - Extremidades curvas estándar de 2 puntos (sin la física avanzada propietaria
 *   de tubos rubber-hose en S, dedos individuales articulados ni bufandas/hilos
 *   con ondas viajeras, que viven en `shared-art/privado/pro-viral-pack/`).
 */

export type PublicStickRole2D = 'worker' | 'neighbor' | 'driver' | 'kid';
export type PublicStickPose2D = 'idle' | 'pointing' | 'shocked' | 'crossed' | 'celebrating' | 'explaining';

export interface StickHeroPublic2DProps {
  role?: PublicStickRole2D;
  x: number;
  y: number;
  scale?: number;
  flipX?: boolean;
  mood?: CartoonMood;
  pose?: PublicStickPose2D;
  frame: number;
  speaking?: boolean;
}

export const StickHeroPublic2D: React.FC<StickHeroPublic2DProps> = ({
  role = 'worker',
  x,
  y,
  scale = 1,
  flipX = false,
  mood = 'hablando',
  pose = 'explaining',
  frame,
  speaking = false,
}) => {
  const uid = useId().replace(/:/g, '');
  const headGradId = `pub-head-${uid}`;
  const blink = cartoonBlink(frame, true, 7);
  const breath = Math.sin(frame * 0.08) * 3;
  const charScale = role === 'kid' ? scale * 0.84 : scale;
  const sx = flipX ? -charScale : charScale;

  const coatColor =
    role === 'worker' ? '#2a7f8e' : role === 'neighbor' ? '#be185d' : role === 'driver' ? '#334155' : '#dc2626';
  const hatColor =
    role === 'worker' ? '#eab308' : role === 'driver' ? '#cbd5e1' : role === 'kid' ? '#dc2626' : '#5c2d16';

  const coatTopY = -208 + breath * 0.4;
  const coatBottomY = -80;
  const headY = -268 + breath * 0.5;
  const mouthOpen = speaking ? 0.4 + Math.abs(Math.sin(frame * 0.4)) * 0.5 : 0.15;

  const handL =
    pose === 'celebrating'
      ? {x: -86, y: headY - 34}
      : pose === 'shocked'
      ? {x: -74, y: headY + 8}
      : {x: -82, y: coatTopY + 68};
  const handR =
    pose === 'pointing'
      ? {x: 118, y: coatTopY - 6}
      : pose === 'celebrating'
      ? {x: 86, y: headY - 34}
      : pose === 'shocked'
      ? {x: 74, y: headY + 8}
      : {x: 88, y: coatTopY + 58};

  return (
    <g transform={`translate(${x} ${y}) scale(${sx} ${charScale})`}>
      <defs>
        <radialGradient id={headGradId} cx="42%" cy="36%" r="62%">
          <stop offset="0%" stopColor="#ffffff" />
          <stop offset="72%" stopColor="#f1f5f9" />
          <stop offset="100%" stopColor="#cbd5e1" />
        </radialGradient>
      </defs>

      <ellipse cx={0} cy={2} rx={48} ry={11} fill="#090d16" opacity={0.38} />

      {/* Piernas simples de 2 puntos + botas */}
      {[-20, 20].map((lx, i) => (
        <g key={i}>
          <line x1={lx} y1={-84} x2={lx} y2={-14} stroke={STYLE_2D.ink} strokeWidth={8} strokeLinecap="round" />
          <rect x={lx - 14} y={-24} width={30} height={24} rx={6} fill="#5c2d16" {...celInk(3.6)} />
        </g>
      ))}

      {/* Brazo izquierdo básico */}
      <path
        d={`M -42 ${coatTopY + 22} Q -74 ${coatTopY + 42} ${handL.x} ${handL.y}`}
        fill="none"
        stroke={STYLE_2D.ink}
        strokeWidth={8}
        strokeLinecap="round"
      />
      <circle cx={handL.x} cy={handL.y} r={12} fill="#78350f" {...celInk(3.4)} />

      {/* Abrigo base */}
      <path
        d={`M -44 ${coatTopY} L 44 ${coatTopY} L 54 ${coatBottomY} Q 0 ${coatBottomY + 14} -54 ${coatBottomY} Z`}
        fill={coatColor}
        {...celInk(STYLE_2D.strokeOuter)}
      />

      {/* Cabeza porcelana base */}
      <g transform={`translate(0 ${headY})`}>
        <circle cx={0} cy={0} r={50} fill={`url(#${headGradId})`} {...celInk(STYLE_2D.strokeOuter)} />
        {[-15, 15].map((ex, i) => (
          <circle key={i} cx={ex} cy={2} r={5.5 * blink} fill={STYLE_2D.ink} />
        ))}
        <line x1={-24} y1={-8} x2={-6} y2={-7} {...celInk(4.2)} />
        <line x1={6} y1={-7} x2={24} y2={-8} {...celInk(4.2)} />
        {mouthOpen > 0.25 ? (
          <ellipse cx={0} cy={20} rx={10} ry={4 + mouthOpen * 6} fill="#451a1a" {...celInk(3)} />
        ) : (
          <path d="M -10 20 Q 0 27 10 20" fill="none" {...celInk(3.6)} />
        )}
        <path d="M -50 -16 C -48 -58 48 -58 50 -16 Z" fill={hatColor} {...celInk(4.4)} />
      </g>

      {/* Brazo derecho básico */}
      <path
        d={`M 42 ${coatTopY + 22} Q 74 ${coatTopY + 42} ${handR.x} ${handR.y}`}
        fill="none"
        stroke={STYLE_2D.ink}
        strokeWidth={8}
        strokeLinecap="round"
      />
      <circle cx={handR.x} cy={handR.y} r={12} fill="#78350f" {...celInk(3.4)} />
    </g>
  );
};
