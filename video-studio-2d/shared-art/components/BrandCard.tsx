import React, {useId} from 'react';

// Utilidades matemáticas y cinemáticas estándar
const clamp = (n: number, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, n));
const ease = (n: number) => {
  const t = clamp(n);
  return t * t * (3 - 2 * t);
};
const easeInOut = (n: number) => {
  const t = clamp(n);
  return t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t;
};
const mix = (a: number, b: number, p: number) => a + (b - a) * p;
const wave = (f: number, speed = 0.06, amount = 1, phase = 0) => Math.sin(f * speed + phase) * amount;
const spring = (t: number) => (t <= 0 ? 0 : 1 - Math.exp(-6 * t) * Math.cos(8 * t));

const PRESS_FRAME = 48;

export interface BrandCardConfig {
  brandName?: string;
  brandAccentWord?: string;
  tagline?: string;
  primaryColor?: string;
  secondaryColor?: string;
  accentColor?: string;
  textColor?: string;
  ctaLabel?: string;
  ctaFollowingLabel?: string;
  logoUrl?: string;
  customLogoNode?: React.ReactNode;
}

const DEFAULT_BRAND_CONFIG: Required<Omit<BrandCardConfig, 'logoUrl' | 'customLogoNode'>> = {
  brandName: 'TU MARCA',
  brandAccentWord: '',
  tagline: 'CONTENIDO ORIGINAL',
  primaryColor: '#1e1b4b',
  secondaryColor: '#0f172a',
  accentColor: '#38bdf8',
  textColor: '#f8fafc',
  ctaLabel: 'SEGUIR',
  ctaFollowingLabel: 'SIGUIENDO',
};

function resolveBrandConfig(config?: BrandCardConfig) {
  return {
    brandName: config?.brandName ?? DEFAULT_BRAND_CONFIG.brandName,
    brandAccentWord: config?.brandAccentWord ?? DEFAULT_BRAND_CONFIG.brandAccentWord,
    tagline: config?.tagline ?? DEFAULT_BRAND_CONFIG.tagline,
    primaryColor: config?.primaryColor ?? DEFAULT_BRAND_CONFIG.primaryColor,
    secondaryColor: config?.secondaryColor ?? DEFAULT_BRAND_CONFIG.secondaryColor,
    accentColor: config?.accentColor ?? DEFAULT_BRAND_CONFIG.accentColor,
    textColor: config?.textColor ?? DEFAULT_BRAND_CONFIG.textColor,
    ctaLabel: config?.ctaLabel ?? DEFAULT_BRAND_CONFIG.ctaLabel,
    ctaFollowingLabel: config?.ctaFollowingLabel ?? DEFAULT_BRAND_CONFIG.ctaFollowingLabel,
    logoUrl: config?.logoUrl,
    customLogoNode: config?.customLogoNode,
  };
}

/**
 * Isotipo modular de marca:
 * 1) Si existe `config?.customLogoNode`, lo renderiza directamente.
 * 2) Si existe `config?.logoUrl`, renderiza una imagen SVG escalada al emblema.
 * 3) Por defecto, renderiza un isotipo geométrico neutral de estudio audiovisual
 *    (escudo prismático, icono Play y destellos) en `accentColor` y `textColor`.
 */
export function BrandLogoMark({
  f,
  build = 1,
  config,
}: {
  f: number;
  build?: number;
  config?: BrandCardConfig;
}) {
  if (config?.customLogoNode !== undefined && config.customLogoNode !== null) {
    return <g>{config.customLogoNode}</g>;
  }

  if (config?.logoUrl) {
    return (
      <image
        href={config.logoUrl}
        x={-90}
        y={-90}
        width={180}
        height={180}
        preserveAspectRatio="xMidYMid meet"
      />
    );
  }

  const resolved = resolveBrandConfig(config);
  const shieldScale = ease((build * 40 - 6) / 18);
  const innerScale = spring((build * 40 - 12) / 18);
  const playScale = spring((build * 40 - 18) / 16);
  const sparkleOpacity = clamp(playScale);

  return (
    <g>
      {/* Escudo / prisma geométrico exterior */}
      <g transform={`scale(${shieldScale})`}>
        <path
          d="M 0 -86 L 74 -43 L 74 43 L 0 86 L -74 43 L -74 -43 Z"
          fill={resolved.primaryColor}
          fillOpacity="0.65"
          stroke={resolved.accentColor}
          strokeWidth="6"
          strokeLinejoin="round"
        />
      </g>

      {/* Marco interior facetado */}
      <g transform={`scale(${innerScale})`}>
        <path
          d="M 0 -64 L 55 -32 L 55 32 L 0 64 L -55 32 L -55 -32 Z"
          fill="none"
          stroke={resolved.textColor}
          strokeWidth="2"
          strokeOpacity="0.45"
          strokeLinejoin="round"
        />
      </g>

      {/* Icono Play central */}
      <g transform={`scale(${playScale})`}>
        <path
          d="M -18 -30 L 34 0 L -18 30 Z"
          fill={resolved.accentColor}
          stroke={resolved.textColor}
          strokeWidth="2.5"
          strokeLinejoin="round"
        />
        <path
          d="M -12 -18 L 19 0 L -12 18 Z"
          fill={resolved.textColor}
          fillOpacity="0.22"
        />
      </g>

      {/* Destello principal y puntos orbitales */}
      <g
        transform={`translate(66 -68) rotate(${mix(-45, 0, sparkleOpacity) + wave(f, 0.03, 4)}) scale(${sparkleOpacity * (0.94 + wave(f, 0.05, 0.06))})`}
      >
        <path
          d="M 0 -18 Q 2.5 -2.5 18 0 Q 2.5 2.5 0 18 Q -2.5 2.5 -18 0 Q -2.5 -2.5 0 -18 Z"
          fill={resolved.accentColor}
        />
      </g>
      <circle cx="-70" cy="-60" r="4.5" fill={resolved.textColor} opacity={sparkleOpacity * 0.9} />
      <circle cx="76" cy="52" r="4" fill={resolved.textColor} opacity={sparkleOpacity * 0.8} />
      <circle cx="-62" cy="68" r="4.5" fill={resolved.accentColor} opacity={sparkleOpacity * 0.85} />
    </g>
  );
}

/**
 * Escudo circular limpio con resplandor perimetral y pulso de energía.
 */
export function BrandEmblemCircle({
  f,
  scale = 1,
  config,
}: {
  f: number;
  scale?: number;
  config?: BrandCardConfig;
}) {
  const uid = useId().replace(/:/g, '');
  const glowId = `emblem-glow-${uid}`;
  const resolved = resolveBrandConfig(config);
  const plate = spring(f / 18);
  const floating = wave(f, 0.035, 4);

  return (
    <g transform={`translate(0 ${floating}) scale(${scale})`}>
      <defs>
        <radialGradient id={glowId} cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor={resolved.accentColor} stopOpacity="0.18" />
          <stop offset="70%" stopColor={resolved.accentColor} stopOpacity="0.05" />
          <stop offset="100%" stopColor={resolved.accentColor} stopOpacity="0" />
        </radialGradient>
      </defs>
      <circle r="160" fill={`url(#${glowId})`} />

      {/* Onda de energía limpia al inicio */}
      {f > 35 && f < 95 && (
        <circle
          r={128 + ((f - 35) / 60) * 32}
          fill="none"
          stroke={resolved.accentColor}
          strokeWidth="1.5"
          opacity={Math.max(0, 1 - (f - 35) / 60) * 0.4}
        />
      )}

      {/* Placa circular principal */}
      <g transform={`scale(${plate})`}>
        <circle r="126" fill="#020617" opacity="0.45" transform="translate(0 8)" />

        <circle
          r="124"
          fill={resolved.secondaryColor}
          stroke={resolved.accentColor}
          strokeWidth="2.5"
          strokeOpacity="0.85"
        />

        <circle
          r="114"
          fill="none"
          stroke={resolved.accentColor}
          strokeWidth="1"
          strokeOpacity="0.22"
          strokeDasharray="4 4"
        />

        {/* Logotipo centrado */}
        <g transform="translate(0 0) scale(0.76)">
          <BrandLogoMark f={f} build={clamp(f / 35)} config={config} />
        </g>
      </g>
    </g>
  );
}

/**
 * Cursor táctil estilizado que interactúa con el botón CTA
 */
function FingerCursor({
  x,
  y,
  press,
  fillColor,
  strokeColor,
}: {
  x: number;
  y: number;
  press: number;
  fillColor: string;
  strokeColor: string;
}) {
  return (
    <g transform={`translate(${x} ${y}) rotate(-18) scale(${1 - press * 0.1})`}>
      <path
        d="M -7 -46 Q -7 -56 0 -56 Q 7 -56 7 -46 V -10 Q 15 -16 22 -9 Q 29 -14 33 -5 Q 40 -8 42 1 V 22 Q 42 46 18 50 H -4 Q -22 48 -27 31 L -34 8 Q -36 -1 -27 -1 Q -20 -1 -16 8 L -7 15 Z"
        fill={fillColor}
        stroke={strokeColor}
        strokeWidth="3"
        strokeLinejoin="round"
      />
      <path
        d="M 7 -10 V 8 M 22 -9 V 10 M 33 -5 V 12"
        stroke={strokeColor}
        strokeWidth="2"
        strokeLinecap="round"
        opacity="0.4"
      />
    </g>
  );
}

/**
 * Tarjeta Canónica Reutilizable de Cierre de Marca (2D/3D).
 * Configurable por canal/cliente mediante `BrandCardConfig`.
 */
export function BrandOutroCard({
  f,
  x = 360,
  y = 520,
  scale = 1,
  config,
}: {
  f: number;
  x?: number;
  y?: number;
  scale?: number;
  config?: BrandCardConfig;
}) {
  const uid = useId().replace(/:/g, '');
  const borderGradId = `card-border-gradient-${uid}`;
  const bgGradId = `card-bg-gradient-${uid}`;
  const btnShadowId = `btn-shadow-${uid}`;

  const resolved = resolveBrandConfig(config);
  const cardSpring = spring(f / 20);
  const press = clamp(1 - Math.abs(f - PRESS_FRAME) / 5);
  const done = f > PRESS_FRAME + 2;
  const btnScale =
    1 - press * 0.08 + (done ? wave(clamp((f - PRESS_FRAME - 2) / 14) * Math.PI, 1, 0.04) : 0);
  const ripple = clamp((f - PRESS_FRAME) / 24);
  const cursorIn = easeInOut((f - 30) / 20);
  const cursorOut = ease((f - PRESS_FRAME - 14) / 18);

  return (
    <g transform={`translate(${x} ${y}) scale(${scale})`}>
      <defs>
        <linearGradient id={borderGradId} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={resolved.accentColor} stopOpacity="0.95" />
          <stop offset="45%" stopColor={resolved.accentColor} stopOpacity="0.4" />
          <stop offset="100%" stopColor={resolved.accentColor} stopOpacity="0.18" />
        </linearGradient>

        <linearGradient id={bgGradId} x1="0" y1="0" x2="0.3" y2="1">
          <stop offset="0%" stopColor={resolved.primaryColor} />
          <stop offset="55%" stopColor={resolved.secondaryColor} />
          <stop offset="100%" stopColor={resolved.secondaryColor} />
        </linearGradient>

        <filter id={btnShadowId} x="-20%" y="-20%" width="140%" height="150%">
          <feDropShadow dx="0" dy="6" stdDeviation="8" floodColor="#000000" floodOpacity="0.35" />
        </filter>
      </defs>

      <g transform={`scale(${cardSpring})`}>
        {/* Sombra de elevación de la tarjeta */}
        <rect
          x="-245"
          y="-315"
          width="490"
          height="630"
          rx="36"
          fill="#020617"
          opacity="0.55"
          filter="blur(16px)"
        />

        {/* Contenedor principal con acabado de borde biselado */}
        <rect
          x="-240"
          y="-310"
          width="480"
          height="620"
          rx="32"
          fill={`url(#${bgGradId})`}
          stroke={`url(#${borderGradId})`}
          strokeWidth="2.5"
        />

        {/* Órbitas decorativas sutiles */}
        <g stroke={resolved.accentColor} strokeWidth="1" opacity="0.14" fill="none">
          <ellipse cx="-110" cy="-160" rx="150" ry="75" strokeDasharray="4 6" />
          <ellipse cx="130" cy="160" rx="170" ry="85" strokeDasharray="4 6" />
          <circle cx="150" cy="-190" r="3.5" fill={resolved.accentColor} opacity="0.4" />
          <circle cx="-150" cy="180" r="3" fill={resolved.textColor} opacity="0.4" />
          <circle cx="-180" cy="-120" r="2" fill={resolved.accentColor} opacity="0.3" />
        </g>

        {/* Emblema circular */}
        <g transform="translate(0 -90)">
          <BrandEmblemCircle f={f} scale={1.05} config={config} />
        </g>

        {/* Bloque Tipográfico */}
        <g transform="translate(0 112)">
          <text
            textAnchor="middle"
            fontFamily="'Montserrat', 'Fredoka', 'Outfit', system-ui, -apple-system, sans-serif"
            fontSize="42"
            fontWeight="900"
            letterSpacing="1.8"
            style={{filter: 'drop-shadow(0px 4px 10px rgba(0,0,0,0.45))'}}
          >
            <tspan fill={resolved.textColor}>{resolved.brandName}</tspan>
            {resolved.brandAccentWord ? (
              <tspan fill={resolved.accentColor}>{` ${resolved.brandAccentWord}`}</tspan>
            ) : null}
          </text>

          {resolved.tagline && (
            <g transform="translate(0 34)">
              <rect
                x="-172"
                y="-16"
                width="344"
                height="30"
                rx="15"
                fill={resolved.accentColor}
                fillOpacity="0.10"
                stroke={resolved.accentColor}
                strokeOpacity="0.32"
                strokeWidth="1.2"
              />
              <text
                x="0"
                y="4"
                fill={resolved.textColor}
                fontFamily="'Montserrat', 'Outfit', system-ui, -apple-system, sans-serif"
                fontSize="12.5"
                fontWeight="800"
                textAnchor="middle"
                letterSpacing="2.8"
                opacity="0.95"
              >
                {resolved.tagline}
              </text>
            </g>
          )}
        </g>

        {/* Botón interactivo de seguimiento */}
        <g transform={`translate(0 220) scale(${btnScale})`} filter={`url(#${btnShadowId})`}>
          <rect
            x="-135"
            y="-28"
            width="270"
            height="56"
            rx="28"
            fill={resolved.accentColor}
            stroke="#ffffff"
            strokeWidth="1.5"
            strokeOpacity="0.4"
          />

          {done ? (
            <g transform="translate(0 0)">
              <g transform="translate(-62 0)">
                <circle cx="0" cy="0" r="13" fill={resolved.secondaryColor} />
                <path
                  d="M -5 0 L -1 4 L 6 -4"
                  stroke={resolved.accentColor}
                  strokeWidth="2.8"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  fill="none"
                />
              </g>
              <text
                x="16"
                y="6.5"
                textAnchor="middle"
                fill={resolved.secondaryColor}
                fontFamily="'Montserrat', 'Fredoka', system-ui, -apple-system, sans-serif"
                fontSize="18"
                fontWeight="900"
                letterSpacing="1.6"
              >
                {resolved.ctaFollowingLabel}
              </text>
            </g>
          ) : (
            <g transform="translate(0 0)">
              <g transform="translate(-54 0)">
                <circle cx="0" cy="0" r="12" fill={resolved.secondaryColor} fillOpacity="0.15" />
                <path
                  d="M 0 -6 V 6 M -6 0 H 6"
                  stroke={resolved.secondaryColor}
                  strokeWidth="2.8"
                  strokeLinecap="round"
                />
              </g>
              <text
                x="14"
                y="6.5"
                textAnchor="middle"
                fill={resolved.secondaryColor}
                fontFamily="'Montserrat', 'Fredoka', system-ui, -apple-system, sans-serif"
                fontSize="19"
                fontWeight="900"
                letterSpacing="2.0"
              >
                {resolved.ctaLabel}
              </text>
            </g>
          )}

          {ripple > 0 && ripple < 1 && (
            <circle
              cx="0"
              cy="0"
              r={30 + ripple * 110}
              fill="none"
              stroke={resolved.accentColor}
              strokeWidth={3 * (1 - ripple)}
              opacity={1 - ripple}
            />
          )}
        </g>

        {/* Cursor táctil animado */}
        {f > 25 && cursorOut < 1 && (
          <g opacity={1 - cursorOut}>
            <FingerCursor
              x={mix(170, 45, cursorIn) + cursorOut * 60}
              y={mix(320, 235, cursorIn) + cursorOut * 70}
              press={press}
              fillColor={resolved.textColor}
              strokeColor={resolved.secondaryColor}
            />
          </g>
        )}
      </g>
    </g>
  );
}

/** Alias retrocompatible para composiciones existentes */
export const BrandUnDatoMasCard = BrandOutroCard;

export interface BrandOutroCondition2D {
  channel?: string;
  scriptText?: string;
  mentionsBrandOrProduct?: boolean;
  explicitOutro?: boolean;
}

/**
 * Regla condicional unificada (paridad 2D y 3D):
 * Solo dispara el cierre con logo + CTA cuando el canal está definido y el guion
 * incluye un disparador genérico de marca/CTA o menciona el propio canal.
 */
export function shouldShowBrandOutro2D({
  channel,
  scriptText = '',
  mentionsBrandOrProduct = false,
  explicitOutro,
}: BrandOutroCondition2D): boolean {
  if (typeof explicitOutro === 'boolean') return explicitOutro;
  if (mentionsBrandOrProduct) return true;
  const normalizedChannel = channel?.trim().toLowerCase() ?? '';
  if (!normalizedChannel) return false;
  const text = scriptText.toLowerCase();
  const triggers = [
    'síguenos',
    'siguenos',
    'suscríbete',
    'suscribete',
    'nuestra marca',
    'nuestro canal',
    'nuestro producto',
    'agencia',
  ];
  return triggers.some((kw) => text.includes(kw)) || text.includes(normalizedChannel);
}

export function ConditionalBrandOutro2D({
  f,
  x,
  y,
  scale = 1,
  enabled,
  config,
}: {
  f: number;
  x: number;
  y: number;
  scale?: number;
  enabled: boolean;
  config?: BrandCardConfig;
}) {
  if (!enabled) return null;
  return <BrandOutroCard f={f} x={x} y={y} scale={scale} config={config} />;
}
