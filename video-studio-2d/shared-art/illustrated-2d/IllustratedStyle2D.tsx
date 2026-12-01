import React from 'react';
import {Easing, interpolate} from 'remotion';

/**
 * ESTILO DINÁMICO 2D ILUSTRADO — ARCHIVO MAESTRO EDITABLE (v2.0)
 * ---------------------------------------------------------------------------
 * Evolución inspirada en `segmentzerostories` + `video dinamico.mp4`:
 * - Personajes "Illustrated Cutout Stick-Hero" (cabeza porcelana con volumen,
 *   ropa ilustrada multicapa con costuras/bufandas/gorros detallados, brazos y
 *   piernas estilizados en curva con guantes de cuero y botas con agujetas).
 * - Escenarios arquitectónicos 2.5D con perspectiva, mampostería, techos,
 *   ventanas cálidas iluminadas, árboles, faroles volumétricos y sombras proyectadas.
 * - HUD diegético técnico tipo Segment Zero + badges limpios de alto contraste.
 */

export const STYLE_2D = {
  ink: '#1a1412',
  inkSoft: '#2b211e',
  strokeOuter: 5.2,
  strokeMain: 4.0,
  strokeDetail: 2.5,
  strokeThin: 1.8,
  limbWidth: 8.5,
  brand: {
    plum: '#321c3a',
    plumDeep: '#17091e',
    lime: '#d7f36b',
    limeDark: '#9ec229',
    cream: '#fff8e7',
    amber: '#facc15',
    amberHot: '#f59e0b',
    crimson: '#ef4444',
    cyan: '#38bdf8',
    teal: '#2a7f8e',
  },
  fonts: {
    display: "'Fredoka', 'Montserrat', system-ui, sans-serif",
    impact: "'Montserrat', 'Fredoka', system-ui, sans-serif",
  },
} as const;

export const celInk = (w: number = STYLE_2D.strokeMain) => ({
  stroke: STYLE_2D.ink,
  strokeWidth: w,
  strokeLinecap: 'round' as const,
  strokeLinejoin: 'round' as const,
});

export type AtmospherePreset =
  | 'day-vivid'
  | 'golden-sun'
  | 'storm-night'
  | 'sunburst-purple'
  | 'sunburst-amber'
  | 'spotlight-mystery'
  | 'underground-cutaway'
  | 'brand-outro';

const ATMOSPHERE_GRADIENTS: Record<AtmospherePreset, [string, string, string]> = {
  'day-vivid': ['#1e3a8a', '#3b82f6', '#bae6fd'],
  'golden-sun': ['#9a3412', '#ea580c', '#fde68a'],
  'storm-night': ['#090d1f', '#172554', '#312e81'],
  'sunburst-purple': ['#1e0938', '#4c1d95', '#2e1065'],
  'sunburst-amber': ['#451a03', '#9a3412', '#d97706'],
  'spotlight-mystery': ['#070913', '#111827', '#1e293b'],
  'underground-cutaway': ['#0f172a', '#1e293b', '#334155'],
  'brand-outro': ['#14081c', '#241130', '#17091e'],
};

/**
 * Atmósfera cinematográfica 2.5D con nubes volumétricas, luz direccional,
 * bokeh suave, lluvia diagonal y haces de luz.
 */
export const DynamicAtmosphere2D: React.FC<{
  preset: AtmospherePreset;
  frame: number;
  width: number;
  height: number;
  showBokeh?: boolean;
  showSpotlight?: boolean;
  showRain?: boolean;
  rainIntensity?: number;
  showSpeedLines?: boolean;
}> = ({
  preset,
  frame,
  width,
  height,
  showBokeh = true,
  showSpotlight = false,
  showRain = false,
  rainIntensity = 1,
  showSpeedLines = false,
}) => {
  const [c0, c1, c2] = ATMOSPHERE_GRADIENTS[preset];
  const isSunburst = preset === 'sunburst-purple' || preset === 'sunburst-amber';
  const rayColor = preset === 'sunburst-purple' ? 'rgba(215, 243, 107, 0.11)' : 'rgba(253, 224, 71, 0.16)';
  const rotDeg = (frame * 0.35) % 360;
  const showClouds = preset === 'day-vivid' || preset === 'golden-sun' || preset === 'storm-night';

  return (
    <svg
      width={width}
      height={height}
      viewBox={`0 0 ${width} ${height}`}
      style={{position: 'absolute', inset: 0, pointerEvents: 'none', overflow: 'visible'}}
    >
      <defs>
        <linearGradient id={`sky2-${preset}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={c0} />
          <stop offset="52%" stopColor={c1} />
          <stop offset="100%" stopColor={c2} />
        </linearGradient>
        <radialGradient id={`sun-glow-${preset}`} cx="72%" cy="22%" r="58%">
          <stop offset="0%" stopColor={preset === 'storm-night' ? '#60a5fa' : '#fef08a'} stopOpacity="0.32" />
          <stop offset="100%" stopColor={c0} stopOpacity="0" />
        </radialGradient>
        <linearGradient id="volumetric-beam" x1="0.2" y1="0" x2="0.8" y2="1">
          <stop offset="0%" stopColor="#fef9c3" stopOpacity="0.22" />
          <stop offset="100%" stopColor="#fef9c3" stopOpacity="0" />
        </linearGradient>
      </defs>

      <rect x={-420} y={-420} width={width + 840} height={height + 840} fill={`url(#sky2-${preset})`} />
      <rect x={-420} y={-420} width={width + 840} height={height + 840} fill={`url(#sun-glow-${preset})`} />

      {/* Haces solares diagonales sutiles para profundidad 2.5D */}
      {(preset === 'day-vivid' || preset === 'golden-sun') && (
        <g opacity={0.55}>
          <polygon points="620,-120 920,-120 420,1100 120,1100" fill="url(#volumetric-beam)" />
          <polygon points="980,-120 1180,-120 740,1100 540,1100" fill="url(#volumetric-beam)" />
        </g>
      )}

      {/* Nubes ilustradas en capas con deriva lenta */}
      {showClouds &&
        [
          {x: 160, y: 240, s: 1.05, sp: 0.25},
          {x: 680, y: 195, s: 0.88, sp: 0.18},
          {x: 960, y: 300, s: 0.76, sp: 0.3},
        ].map((cl, idx) => {
          const cx = ((cl.x + frame * cl.sp) % (width + 380)) - 160;
          const cloudFill =
            preset === 'storm-night' ? '#1e293b' : preset === 'golden-sun' ? '#fed7aa' : '#f8fafc';
          const cloudShade =
            preset === 'storm-night' ? '#0f172a' : preset === 'golden-sun' ? '#fdba74' : '#cbd5e1';
          return (
            <g key={idx} transform={`translate(${cx} ${cl.y}) scale(${cl.s})`} opacity={0.88}>
              <path
                d="M -95 24 C -115 24 -125 2 -106 -12 C -102 -38 -68 -48 -46 -32 C -28 -58 22 -56 38 -28 C 66 -34 92 -14 86 10 C 106 14 104 34 82 34 L -88 34 Z"
                fill={cloudFill}
                stroke={STYLE_2D.ink}
                strokeWidth={3}
                strokeLinejoin="round"
              />
              <path
                d="M -88 24 Q 0 16 84 24 L 82 34 L -88 34 Z"
                fill={cloudShade}
                opacity={0.65}
              />
            </g>
          );
        })}

      {/* Rayos radiales giratorios para escenas de choque / revelación */}
      {isSunburst && (
        <g transform={`translate(${width / 2} ${height * 0.46}) rotate(${rotDeg})`}>
          {Array.from({length: 18}).map((_, idx) => {
            const a1 = (idx * 20 * Math.PI) / 180;
            const a2 = ((idx * 20 + 9.5) * Math.PI) / 180;
            const r = Math.max(width, height) * 1.25;
            return (
              <path
                key={idx}
                d={`M 0 0 L ${Math.cos(a1) * r} ${Math.sin(a1) * r} L ${Math.cos(a2) * r} ${Math.sin(a2) * r} Z`}
                fill={rayColor}
              />
            );
          })}
        </g>
      )}

      {/* Foco dramático cenital */}
      {showSpotlight && (
        <polygon
          points={`${width * 0.34},-80 ${width * 0.66},-80 ${width * 0.94},${height * 0.9} ${width * 0.06},${height * 0.9}`}
          fill="url(#volumetric-beam)"
        />
      )}

      {/* Partículas / bokeh atmosférico */}
      {showBokeh &&
        Array.from({length: 12}).map((_, i) => {
          const seedX = ((i * 197 + 83) % 92) / 100;
          const seedY = ((i * 131 + 41) % 68) / 100;
          const bx = seedX * width + Math.sin(frame * 0.025 + i) * 16;
          const by = seedY * height + Math.cos(frame * 0.02 + i * 1.3) * 12;
          const br = 8 + (i % 4) * 8;
          const col = i % 2 === 0 ? '#fde68a' : '#7dd3fc';
          return <circle key={i} cx={bx} cy={by} r={br} fill={col} opacity={0.12 + (i % 3) * 0.05} />;
        })}

      {/* Líneas cinéticas de velocidad */}
      {showSpeedLines && (
        <g opacity={0.28}>
          {Array.from({length: 14}).map((_, i) => {
            const y = ((i + 0.5) / 14) * height;
            const offset = ((frame * 44 + i * 173) % (width + 420)) - 220;
            const len = 160 + (i % 4) * 75;
            return (
              <line
                key={i}
                x1={offset}
                y1={y}
                x2={offset + len}
                y2={y}
                stroke="#ffffff"
                strokeWidth={2.5 + (i % 3) * 1.8}
                strokeLinecap="round"
              />
            );
          })}
        </g>
      )}

      {/* Lluvia intensa con destellos */}
      {showRain && (
        <g opacity={0.68 * rainIntensity}>
          {Array.from({length: Math.round(38 * rainIntensity)}).map((_, i) => {
            const rx = ((i * 97 + frame * 12) % (width + 200)) - 100;
            const ry = ((i * 143 + frame * 38) % (height + 200)) - 120;
            const len = 48 + (i % 4) * 20;
            return (
              <line
                key={i}
                x1={rx}
                y1={ry}
                x2={rx - 15}
                y2={ry + len}
                stroke="#bae6fd"
                strokeWidth={i % 3 === 0 ? 3.0 : 2.0}
                strokeLinecap="round"
              />
            );
          })}
        </g>
      )}
    </svg>
  );
};

/** Viñeta cinematográfica suave en los bordes para dar look de película 2.5D */
export const CinemaVignette2D: React.FC = () => (
  <div
    style={{
      position: 'absolute',
      inset: 0,
      pointerEvents: 'none',
      background: 'radial-gradient(circle at 50% 52%, transparent 58%, rgba(10, 8, 18, 0.42) 100%)',
      zIndex: 24,
    }}
  />
);

/**
 * HUD diegético técnico estilo `segmentzerostories` (`sz_05.jpg`: barra oscura con
 * cuadritos de progreso amarillos y etiqueta limpia).
 */
export const DiegeticStepHUD2D: React.FC<{
  stepIndex: number;
  totalSteps?: number;
  label: string;
  title: string;
  accent?: string;
  localFrame: number;
}> = ({stepIndex, totalSteps = 6, label, title, accent = STYLE_2D.brand.amber, localFrame}) => {
  const slideX = interpolate(localFrame, [0, 12], [-50, 0], {
    easing: Easing.out(Easing.cubic),
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const op = interpolate(localFrame, [0, 8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  return (
    <div
      style={{
        position: 'absolute',
        top: 258,
        left: 44,
        transform: `translateX(${slideX}px)`,
        opacity: op,
        background: 'rgba(15, 21, 38, 0.92)',
        border: `2.5px solid rgba(250, 204, 21, 0.65)`,
        borderRadius: 16,
        padding: '12px 20px',
        boxShadow: '0 10px 24px rgba(0,0,0,0.42)',
        zIndex: 28,
        pointerEvents: 'none',
      }}
    >
      <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
        <span
          style={{
            fontFamily: STYLE_2D.fonts.impact,
            fontWeight: 800,
            fontSize: 18,
            color: '#cbd5e1',
            letterSpacing: 1.4,
          }}
        >
          {label}
        </span>
        <div style={{display: 'flex', gap: 5}}>
          {Array.from({length: totalSteps}).map((_, i) => (
            <div
              key={i}
              style={{
                width: 12,
                height: 12,
                borderRadius: 3,
                background: i < stepIndex ? accent : 'rgba(148, 163, 184, 0.28)',
              }}
            />
          ))}
        </div>
      </div>
      <div
        style={{
          fontFamily: STYLE_2D.fonts.impact,
          fontWeight: 900,
          fontSize: 28,
          color: '#ffffff',
          letterSpacing: 0.8,
          marginTop: 4,
          textTransform: 'uppercase',
        }}
      >
        {title}
      </div>
    </div>
  );
};

/** Titular superior limpio y contundente */
export const DynamicHeadlineBanner2D: React.FC<{
  text: string;
  subLabel?: string;
  localFrame: number;
  accent?: string;
}> = ({text, subLabel, localFrame, accent = STYLE_2D.brand.amber}) => {
  const pop = interpolate(localFrame, [0, 10], [0.84, 1], {
    easing: Easing.out(Easing.back(1.6)),
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const op = interpolate(localFrame, [0, 6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  return (
    <div
      style={{
        position: 'absolute',
        top: 96,
        left: 46,
        right: 46,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 10,
        transform: `scale(${pop})`,
        opacity: op,
        pointerEvents: 'none',
        zIndex: 30,
      }}
    >
      {subLabel && (
        <div
          style={{
            background: '#0f172a',
            color: STYLE_2D.brand.lime,
            border: `3px solid ${STYLE_2D.brand.lime}`,
            borderRadius: 999,
            padding: '7px 22px',
            fontFamily: STYLE_2D.fonts.impact,
            fontWeight: 900,
            fontSize: 24,
            letterSpacing: 1.4,
            boxShadow: '0 8px 18px rgba(0,0,0,0.4)',
            textTransform: 'uppercase',
          }}
        >
          {subLabel}
        </div>
      )}
      <div
        style={{
          fontFamily: STYLE_2D.fonts.display,
          fontWeight: 800,
          fontSize: text.length > 26 ? 48 : 56,
          lineHeight: 1.05,
          textAlign: 'center',
          color: accent,
          textTransform: 'uppercase',
          WebkitTextStroke: `4px ${STYLE_2D.ink}`,
          paintOrder: 'stroke fill',
          textShadow: `0 7px 0 ${STYLE_2D.ink}, 0 14px 26px rgba(0,0,0,0.48)`,
          maxWidth: 960,
        }}
      >
        {text}
      </div>
    </div>
  );
};

/** Etiqueta diegética limpia con borde oscuro y alto contraste */
export const ComicTagPill2D: React.FC<{
  x: number;
  y: number;
  text: string;
  bg?: string;
  textColor?: string;
}> = ({x, y, text, bg = '#0f172a', textColor = STYLE_2D.brand.amber}) => {
  const halfW = Math.max(62, text.length * 10.2);
  return (
    <g transform={`translate(${x} ${y})`}>
      <rect
        x={-halfW}
        y={-21}
        width={halfW * 2}
        height={42}
        rx={12}
        fill={bg}
        stroke={textColor}
        strokeWidth={3}
      />
      <text
        x={0}
        y={7}
        textAnchor="middle"
        fill={textColor}
        fontFamily={STYLE_2D.fonts.impact}
        fontWeight={900}
        fontSize={21}
        letterSpacing={0.8}
      >
        {text}
      </text>
    </g>
  );
};

/** Transición whip-pan direccional */
export const SceneTransitionWipe2D: React.FC<{
  localFrame: number;
  width: number;
  height: number;
  color?: string;
  direction?: 1 | -1;
}> = ({localFrame, width, color = '#0f172a', direction = 1}) => {
  if (localFrame > 10) return null;
  const p = interpolate(localFrame, [0, 10], [0, 1], {
    easing: Easing.inOut(Easing.cubic),
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const x =
    direction === 1
      ? interpolate(p, [0, 1], [-width * 0.25, width * 1.15])
      : interpolate(p, [0, 1], [width * 0.25, -width * 1.15]);
  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 45, overflow: 'hidden'}}>
      <div
        style={{
          position: 'absolute',
          top: -60,
          bottom: -60,
          width: width * 0.36,
          transform: `translateX(${x}px) skewX(${direction * -12}deg)`,
          background: `linear-gradient(90deg, transparent, ${color}, ${STYLE_2D.brand.amber}, transparent)`,
          opacity: 0.65 * (1 - p),
        }}
      />
    </div>
  );
};
