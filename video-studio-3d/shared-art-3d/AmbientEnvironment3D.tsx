import React, {useMemo} from 'react';

export type AmbientTheme3D = 'ocean' | 'nature' | 'science' | 'corporate' | 'mystery';

/**
 * Algas marinas o vegetación estilizada con movimiento sinusoidal escalonado
 * (principios de movimiento secundario y profundidad por capas).
 */
export const KelpSeaweed3D: React.FC<{
  f: number;
  fps?: number;
  position?: [number, number, number];
  height?: number;
  color?: string;
  phase?: number;
}> = ({f, fps = 30, position = [0, -0.95, -2.0], height = 1.8, color = '#047857', phase = 0}) => {
  const t = f / fps;
  const segments = 4;
  const segH = height / segments;

  return (
    <group position={position}>
      {Array.from({length: segments}, (_, i) => {
        const sway = Math.sin(t * 1.6 + phase + i * 0.65) * (0.08 + i * 0.035);
        const y = i * segH + segH * 0.5;
        const radius = 0.085 * (1 - i * 0.16);
        return (
          <group key={i} position={[sway * i * 0.6, y, 0]} rotation={[0, 0, sway]}>
            <mesh castShadow>
              <capsuleGeometry args={[radius, segH * 0.85, 6, 12]} />
              <meshPhysicalMaterial
                color={color}
                roughness={0.55}
                metalness={0.04}
                clearcoat={0.25}
              />
            </mesh>
          </group>
        );
      })}
    </group>
  );
};

/**
 * Cardumen o elementos ambientales móviles en segundo plano (z = -2.2 a -4.6)
 * para dar vida, escala y profundidad sin competir con el personaje principal.
 */
export const BackgroundSchool3D: React.FC<{
  f: number;
  fps?: number;
  count?: number;
  color?: string;
  accentColor?: string;
}> = ({f, fps = 30, count = 7, color = '#0ea5e9', accentColor = '#38bdf8'}) => {
  const t = f / fps;
  const fishList = useMemo(
    () =>
      Array.from({length: count}, (_, i) => ({
        y: 0.25 + ((i * 0.43) % 2.1),
        z: -2.4 - (i % 4) * 0.65,
        speed: 0.38 + (i % 3) * 0.14,
        dir: i % 2 === 0 ? 1 : -1,
        offset: i * 1.35,
        scale: 0.28 + (i % 3) * 0.08,
      })),
    [count]
  );

  return (
    <group>
      {fishList.map((fish, idx) => {
        const span = 7.2;
        const rawX = ((t * fish.speed + fish.offset) % span) - span / 2;
        const x = rawX * fish.dir;
        const bobY = Math.sin(t * 2.4 + idx) * 0.06;
        const wag = Math.sin(t * 7.5 + idx) * 0.35;
        const rotY = fish.dir > 0 ? 0 : Math.PI;

        return (
          <group
            key={idx}
            position={[x, fish.y + bobY, fish.z]}
            rotation={[0, rotY, 0]}
            scale={fish.scale}
          >
            {/* Cuerpo estilizado */}
            <mesh scale={[1.45, 0.78, 0.45]}>
              <sphereGeometry args={[0.35, 14, 10]} />
              <meshPhysicalMaterial
                color={idx % 2 === 0 ? color : accentColor}
                roughness={0.45}
                clearcoat={0.3}
              />
            </mesh>
            {/* Cola */}
            <group position={[-0.48, 0, 0]} rotation={[0, wag, 0]}>
              <mesh position={[-0.12, 0, 0]} rotation={[0, 0, -Math.PI / 2]} scale={[1, 1, 0.25]}>
                <coneGeometry args={[0.2, 0.28, 10]} />
                <meshPhysicalMaterial color={accentColor} roughness={0.45} />
              </mesh>
            </group>
          </group>
        );
      })}
    </group>
  );
};

/**
 * Haces de luz volumétricos suaves que filtran desde arriba para dar profundidad cinematográfica.
 */
export const CausticLightRays3D: React.FC<{
  f: number;
  fps?: number;
  color?: string;
  opacity?: number;
}> = ({f, fps = 30, color = '#7dd3fc', opacity = 0.09}) => {
  const t = f / fps;
  const rays = [
    {x: -1.6, rot: -0.22, width: 0.75, phase: 0},
    {x: 0.2, rot: -0.18, width: 1.05, phase: 1.4},
    {x: 1.9, rot: -0.25, width: 0.65, phase: 2.8},
  ];

  return (
    <group position={[0, 2.4, -3.4]}>
      {rays.map((r, i) => {
        const pulse = opacity * (0.78 + 0.22 * Math.sin(t * 1.1 + r.phase));
        return (
          <mesh key={i} position={[r.x, 0, 0]} rotation={[0, 0, r.rot]}>
            <planeGeometry args={[r.width, 7.5]} />
            <meshBasicMaterial color={color} transparent opacity={pulse} depthWrite={false} />
          </mesh>
        );
      })}
    </group>
  );
};

/**
 * Motor ambiental modular para cualquier temática 3D.
 * Añade profundidad por capas (algas/vegetación, vida en segundo plano, haces de luz y partículas)
 * de forma automática y reutilizable en cualquier nuevo video.
 */
export const AmbientEnvironment3D: React.FC<{
  theme: AmbientTheme3D;
  f: number;
  fps?: number;
}> = ({theme, f, fps = 30}) => {
  const t = f / fps;

  if (theme === 'ocean') {
    return (
      <group>
        <CausticLightRays3D f={f} fps={fps} color="#7dd3fc" opacity={0.095} />
        <BackgroundSchool3D f={f} fps={fps} count={8} color="#0284c7" accentColor="#38bdf8" />
        {/* Algas en planos medios y lejanos para encuadre rico y profundo */}
        <KelpSeaweed3D f={f} fps={fps} position={[-2.35, -0.95, -1.9]} height={2.2} color="#047857" phase={0.2} />
        <KelpSeaweed3D f={f} fps={fps} position={[-2.0, -0.95, -2.5]} height={2.7} color="#065f46" phase={1.3} />
        <KelpSeaweed3D f={f} fps={fps} position={[2.25, -0.95, -2.1]} height={2.4} color="#0d9488" phase={0.8} />
        <KelpSeaweed3D f={f} fps={fps} position={[2.6, -0.95, -2.8]} height={2.9} color="#047857" phase={2.1} />
        <KelpSeaweed3D f={f} fps={fps} position={[0.1, -0.95, -3.2]} height={2.1} color="#0f766e" phase={1.7} />
      </group>
    );
  }

  if (theme === 'nature') {
    return (
      <group>
        <CausticLightRays3D f={f} fps={fps} color="#fde68a" opacity={0.08} />
        <KelpSeaweed3D f={f} fps={fps} position={[-2.3, -0.95, -2.0]} height={2.3} color="#15803d" phase={0.3} />
        <KelpSeaweed3D f={f} fps={fps} position={[2.3, -0.95, -2.2]} height={2.5} color="#166534" phase={1.5} />
      </group>
    );
  }

  // Motas/partículas atmosféricas para science / corporate / mystery
  const motes = Array.from({length: 14}, (_, i) => ({
    x: ((i * 1.47) % 5.6) - 2.8,
    y: 0.2 + ((i * 0.89 + t * 0.25) % 2.8),
    z: -2.0 - (i % 3) * 0.7,
    size: 0.025 + (i % 3) * 0.012,
  }));

  const moteColor = theme === 'corporate' ? '#38bdf8' : theme === 'mystery' ? '#a78bfa' : '#22d3ee';

  return (
    <group>
      <CausticLightRays3D f={f} fps={fps} color={moteColor} opacity={0.06} />
      {motes.map((m, i) => (
        <mesh key={i} position={[m.x + Math.sin(t + i) * 0.1, m.y, m.z]}>
          <sphereGeometry args={[m.size, 8, 8]} />
          <meshBasicMaterial color={moteColor} transparent opacity={0.45} />
        </mesh>
      ))}
    </group>
  );
};
