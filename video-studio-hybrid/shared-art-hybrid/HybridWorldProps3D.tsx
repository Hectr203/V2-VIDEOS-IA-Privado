import React, {useMemo} from 'react';
import * as THREE from 'three';

/**
 * ESCENOGRAFÍA 3D PBR HÍBRIDA INSPIRADA EN `segmentzerostories` (`HybridWorldProps3D`)
 * ---------------------------------------------------------------------------
 * 100 % modular, editable y libre de datos privados de marca:
 * - `HybridArchStreet3D`: Calzada PBR con texturas `CanvasTexture` (`map` + `bumpMap`),
 *   aceras adoquinadas, edificio monumental de cantera con ARCO DE PIEDRA, dovelas y
 *   clave central, cafetería de ladrillo con toldo rayado, edificio cobalto, árboles 3D
 *   naturalistas con tronco ramificado y copas asimétricas, farolas luminosas y lluvia.
 * - `GiantExtrudedStat3D`: Bloques 3D amarillos gigantes con bisel oscuro + tarjeta/monitor
 *   3D flotante para datos numéricos impactantes en escena.
 * - `TrafficCone3D`: Cono vial 3D con bandas reflectantes plateadas.
 */

function createHybridStreetTextures() {
  const make = (size = 256) => {
    const c = document.createElement('canvas');
    c.width = size;
    c.height = size;
    return [c, c.getContext('2d')!] as const;
  };
  const fin = (c: HTMLCanvasElement, rx: number, ry: number, srgb = true) => {
    const t = new THREE.CanvasTexture(c);
    t.wrapS = THREE.RepeatWrapping;
    t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(rx, ry);
    if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    t.needsUpdate = true;
    return t;
  };

  // Asfalto con agregado mineral
  const [aC, aCtx] = make(256);
  const [abC, abCtx] = make(256);
  aCtx.fillStyle = '#18202c';
  aCtx.fillRect(0, 0, 256, 256);
  abCtx.fillStyle = '#808080';
  abCtx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 3600; i++) {
    const x = (i * 73) % 256;
    const y = (i * 137) % 256;
    const r = (i % 3) + 1;
    const s = 18 + (i % 32);
    aCtx.fillStyle = `rgb(${s},${s + 4},${s + 10})`;
    aCtx.fillRect(x, y, r, r);
    const b = 95 + (i % 120);
    abCtx.fillStyle = `rgb(${b},${b},${b})`;
    abCtx.fillRect(x, y, r, r);
  }

  // Adoquín gris azulado elegante (estilo estación/bulevar Segment Zero)
  const [sC, sCtx] = make(256);
  sCtx.fillStyle = '#94a3b8';
  sCtx.fillRect(0, 0, 256, 256);
  for (let row = 0; row < 4; row++) {
    for (let col = 0; col < 4; col++) {
      const bx = col * 64 + ((row % 2) * 32) % 64;
      const by = row * 64;
      sCtx.fillStyle = (row + col) % 2 === 0 ? '#cbd5e1' : '#94a3b8';
      sCtx.fillRect(bx + 2, by + 2, 60, 60);
    }
  }

  return {
    asphaltMap: fin(aC, 4, 4, true),
    asphaltBump: fin(abC, 4, 4, false),
    sidewalkMap: fin(sC, 4, 12, true),
  };
}

/** Árbol urbano 3D naturalista con tronco ramificado y copa orgánica asimétrica */
export const NaturalTree3D: React.FC<{
  position: [number, number, number];
  scale?: number;
  night?: boolean;
  f: number;
  seed?: number;
}> = ({position, scale = 1, night = false, f, seed = 1}) => {
  const sway = Math.sin(f * 0.04 + seed) * 0.035;
  const leafDark = night ? '#064e3b' : '#15803d';
  const leafMid = night ? '#047857' : '#16a34a';
  const leafBright = night ? '#10b981' : '#22c55e';

  return (
    <group position={position} scale={[scale, scale, scale]}>
      {/* Tronco principal + ramas */}
      <mesh position={[0, 0.72, 0]} castShadow>
        <cylinderGeometry args={[0.11, 0.19, 1.45, 10]} />
        <meshStandardMaterial color="#5c341d" roughness={0.85} />
      </mesh>
      <mesh position={[-0.22, 1.28, 0.04]} rotation={[0, 0, 0.55]}>
        <cylinderGeometry args={[0.055, 0.085, 0.65, 8]} />
        <meshStandardMaterial color="#5c341d" roughness={0.85} />
      </mesh>
      <mesh position={[0.24, 1.24, -0.04]} rotation={[0, 0, -0.5]}>
        <cylinderGeometry args={[0.055, 0.085, 0.62, 8]} />
        <meshStandardMaterial color="#5c341d" roughness={0.85} />
      </mesh>

      {/* Copa asimétrica en múltiples masas orgánicas */}
      <group position={[0, 1.72, 0]} rotation={[0, 0, sway]}>
        <mesh position={[-0.36, -0.08, 0.14]} scale={[1.15, 0.88, 0.95]}>
          <dodecahedronGeometry args={[0.48, 1]} />
          <meshStandardMaterial color={leafDark} roughness={0.78} />
        </mesh>
        <mesh position={[0.38, -0.05, -0.1]} scale={[1.1, 0.9, 1.0]}>
          <dodecahedronGeometry args={[0.46, 1]} />
          <meshStandardMaterial color={leafMid} roughness={0.74} />
        </mesh>
        <mesh position={[0.02, 0.24, 0.06]} scale={[1.18, 0.85, 1.05]}>
          <dodecahedronGeometry args={[0.52, 1]} />
          <meshStandardMaterial color={leafBright} roughness={0.7} />
        </mesh>
      </group>
    </group>
  );
};

export const TrafficCone3D: React.FC<{position: [number, number, number]; scale?: number}> = ({
  position,
  scale = 1,
}) => (
  <group position={position} scale={[scale, scale, scale]}>
    <mesh position={[0, 0.03, 0]}>
      <boxGeometry args={[0.42, 0.06, 0.42]} />
      <meshStandardMaterial color="#c2410c" roughness={0.5} />
    </mesh>
    <mesh position={[0, 0.34, 0]}>
      <cylinderGeometry args={[0.06, 0.18, 0.58, 14]} />
      <meshStandardMaterial color="#f97316" roughness={0.38} />
    </mesh>
    <mesh position={[0, 0.38, 0]}>
      <cylinderGeometry args={[0.105, 0.135, 0.14, 14]} />
      <meshStandardMaterial color="#f8fafc" roughness={0.22} emissive="#e2e8f0" emissiveIntensity={0.25} />
    </mesh>
  </group>
);

/** Letrero/bloque 3D extruido gigante amarillo con bisel oscuro (estilo `sz_11.jpg`) */
export const GiantExtrudedStat3D: React.FC<{
  position: [number, number, number];
  scale?: number;
}> = ({position, scale = 1}) => (
  <group position={position} scale={[scale, scale, scale]}>
    {/* Sombra trasera gruesa */}
    <mesh position={[0.08, -0.06, -0.22]}>
      <boxGeometry args={[3.4, 1.15, 0.38]} />
      <meshStandardMaterial color="#78350f" roughness={0.5} />
    </mesh>
    {/* Bloque amarillo principal estilo bloque 3D gigante */}
    <mesh>
      <boxGeometry args={[3.35, 1.1, 0.42]} />
      <meshPhysicalMaterial color="#facc15" roughness={0.28} metalness={0.1} clearcoat={0.5} />
    </mesh>
    {/* Columna izquierda acento "1" */}
    <mesh position={[-1.08, 0.72, 0]}>
      <boxGeometry args={[0.42, 0.65, 0.42]} />
      <meshPhysicalMaterial color="#facc15" roughness={0.28} clearcoat={0.5} />
    </mesh>
  </group>
);

export const HybridArchStreet3D: React.FC<{
  f: number;
  wet?: boolean;
  night?: boolean;
}> = ({f, wet = false, night = false}) => {
  const tex = useMemo(() => createHybridStreetTextures(), []);

  return (
    <group>
      {/* Calzada PBR texturizada */}
      <mesh position={[0, -0.05, 0]} receiveShadow>
        <boxGeometry args={[14, 0.1, 18]} />
        <meshPhysicalMaterial
          map={tex.asphaltMap}
          bumpMap={tex.asphaltBump}
          bumpScale={wet ? 0.015 : 0.045}
          color={wet ? '#475569' : '#ffffff'}
          roughness={wet ? 0.08 : 0.74}
          metalness={wet ? 0.36 : 0.06}
          clearcoat={wet ? 1.0 : 0.06}
          clearcoatRoughness={wet ? 0.05 : 0.5}
        />
      </mesh>

      {/* Franja vial amarilla central */}
      {[-5.5, -3.5, -1.5, 0.5, 2.5, 4.5].map((z) => (
        <mesh key={z} position={[0, 0.008, z]}>
          <boxGeometry args={[0.18, 0.016, 1.08]} />
          <meshStandardMaterial color="#facc15" roughness={0.32} emissive="#ca8a04" emissiveIntensity={0.2} />
        </mesh>
      ))}

      {/* Aceras adoquinadas en perspectiva */}
      {[-4.0, 4.0].map((ax) => (
        <mesh key={ax} position={[ax, 0.11, 0]}>
          <boxGeometry args={[2.8, 0.28, 18]} />
          <meshStandardMaterial map={tex.sidewalkMap} roughness={0.65} />
        </mesh>
      ))}
      {[-2.62, 2.62].map((kx) => (
        <mesh key={kx} position={[kx, 0.12, 0]}>
          <boxGeometry args={[0.16, 0.3, 18]} />
          <meshStandardMaterial color="#eab308" roughness={0.38} />
        </mesh>
      ))}

      {/* EDIFICIO MONUMENTAL CENTRAL DE CANTERA CON ARCO DE PIEDRA (`sz_05` / `sz_15`) */}
      <group position={[0, 2.35, -6.4]}>
        <mesh>
          <boxGeometry args={[6.4, 4.7, 2.2]} />
          <meshStandardMaterial color={night ? '#334155' : '#64748b'} roughness={0.68} />
        </mesh>
        {/* Cornisa clásica superior */}
        <mesh position={[0, 2.42, 0.14]}>
          <boxGeometry args={[6.8, 0.28, 2.4]} />
          <meshStandardMaterial color={night ? '#475569' : '#cbd5e1'} roughness={0.6} />
        </mesh>
        {/* Interior oscuro del arco central */}
        <mesh position={[0, -1.15, 1.06]}>
          <cylinderGeometry args={[1.25, 1.25, 0.18, 24, 1, false, 0, Math.PI]} />
          <meshBasicMaterial color="#070910" />
        </mesh>
        <mesh position={[0, -1.72, 1.08]}>
          <boxGeometry args={[2.5, 1.25, 0.16]} />
          <meshBasicMaterial color="#070910" />
        </mesh>
        {/* Anillo de piedra del arco */}
        <mesh position={[0, -1.15, 1.12]}>
          <torusGeometry args={[1.32, 0.18, 12, 28, Math.PI]} />
          <meshStandardMaterial color={night ? '#64748b' : '#cbd5e1'} roughness={0.62} />
        </mesh>
        {/* Clave superior del arco */}
        <mesh position={[0, 0.24, 1.16]}>
          <boxGeometry args={[0.34, 0.44, 0.24]} />
          <meshStandardMaterial color="#e2e8f0" roughness={0.5} />
        </mesh>
        {/* 3 Ventanas altas cálidas */}
        {[-1.85, 0, 1.85].map((wx) => (
          <mesh key={wx} position={[wx, 1.15, 1.13]}>
            <boxGeometry args={[0.84, 1.08, 0.08]} />
            <meshStandardMaterial
              color={night ? '#fde047' : '#bae6fd'}
              emissive={night ? '#f59e0b' : '#0284c7'}
              emissiveIntensity={night ? 1.1 : 0.28}
              roughness={0.14}
            />
          </mesh>
        ))}
      </group>

      {/* Edificio izquierdo terracota con toldo rayado */}
      <group position={[-4.5, 2.05, -3.6]}>
        <mesh>
          <boxGeometry args={[2.6, 4.1, 2.8]} />
          <meshStandardMaterial color={night ? '#4338ca' : '#ea580c'} roughness={0.6} />
        </mesh>
        <group position={[1.56, -0.1, 0.2]} rotation={[0, 0, -0.25]}>
          {[-0.8, -0.4, 0, 0.4, 0.8].map((tz, i) => (
            <mesh key={tz} position={[0, 0, tz]}>
              <boxGeometry args={[0.88, 0.08, 0.4]} />
              <meshStandardMaterial color={i % 2 === 0 ? '#dc2626' : '#fff8e7'} roughness={0.45} />
            </mesh>
          ))}
        </group>
      </group>

      {/* Edificio derecho azul petróleo / teal */}
      <group position={[4.5, 2.0, -3.4]}>
        <mesh>
          <boxGeometry args={[2.6, 4.0, 2.8]} />
          <meshStandardMaterial color={night ? '#0f766e' : '#0d9488'} roughness={0.58} />
        </mesh>
        <mesh position={[-1.32, 0.15, 0.2]}>
          <boxGeometry args={[0.06, 1.2, 1.5]} />
          <meshStandardMaterial
            color={night ? '#fde047' : '#bae6fd'}
            emissive={night ? '#f59e0b' : '#38bdf8'}
            emissiveIntensity={night ? 0.95 : 0.26}
            roughness={0.15}
          />
        </mesh>
      </group>

      {/* Árboles urbanos 3D naturalistas */}
      <NaturalTree3D position={[-2.9, 0.25, -4.8]} scale={0.95} night={night} f={f} seed={1} />
      <NaturalTree3D position={[2.9, 0.25, -4.6]} scale={1.02} night={night} f={f} seed={3} />

      {/* Farolas 3D con foco cálido */}
      {[-2.42, 2.42].map((lx, idx) => (
        <group key={lx} position={[lx, 0.25, -1.7 - idx * 1.1]}>
          <mesh position={[0, 1.65, 0]}>
            <cylinderGeometry args={[0.055, 0.085, 3.3, 12]} />
            <meshStandardMaterial color="#1e293b" metalness={0.85} roughness={0.3} />
          </mesh>
          <mesh position={[lx < 0 ? 0.28 : -0.28, 3.25, 0]}>
            <boxGeometry args={[0.62, 0.08, 0.14]} />
            <meshStandardMaterial color="#334155" metalness={0.85} roughness={0.3} />
          </mesh>
          <mesh position={[lx < 0 ? 0.48 : -0.48, 3.19, 0]}>
            <sphereGeometry args={[0.13, 14, 14]} />
            <meshStandardMaterial
              color="#fef08a"
              emissive="#facc15"
              emissiveIntensity={night ? 2.4 : 0.6}
              roughness={0.1}
            />
          </mesh>
        </group>
      ))}

      {/* Lluvia 3D en movimiento */}
      {wet && (
        <group>
          {Array.from({length: 34}).map((_, i) => {
            const x = ((i * 1.37) % 6.8) - 3.4;
            const z = ((i * 2.13) % 6.8) - 3;
            const y = 4.6 - ((f * 0.34 + i * 0.53) % 4.6);
            return (
              <mesh key={i} position={[x, y, z]} rotation={[0, 0, 0.12]}>
                <cylinderGeometry args={[0.014, 0.014, 0.44, 6]} />
                <meshStandardMaterial color="#38bdf8" emissive="#0ea5e9" emissiveIntensity={1.2} roughness={0.1} />
              </mesh>
            );
          })}
        </group>
      )}
    </group>
  );
};
