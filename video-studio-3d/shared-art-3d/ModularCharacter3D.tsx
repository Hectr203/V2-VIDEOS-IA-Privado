import React from 'react';
import * as THREE from 'three';

export type Character3DPose = 'idle' | 'walk' | 'present' | 'talk' | 'hold' | 'surprised' | 'think';
export type Character3DMood = 'neutral' | 'happy' | 'curious' | 'surprised' | 'serious';
export type HairStyle3D = 'teoTousled' | 'executivePart' | 'shortClean' | 'bobCut';
export type OutfitStyle3D = 'jacketExplorer' | 'businessSuit' | 'labCoat' | 'casualSweater';
export type GlassesStyle3D = 'none' | 'aviatorGoggles' | 'roundSpecs' | 'executiveFrames';
export type NeckwearStyle3D = 'none' | 'scarf' | 'tie';

export interface ModularCharacter3DProps {
  f: number;
  fps?: number;
  position?: [number, number, number];
  rotationY?: number;
  scale?: number;
  pose?: Character3DPose;
  mood?: Character3DMood;
  mouthOpen?: number;
  lookX?: number;
  lookY?: number;
  blinkSeed?: number;

  // Personalización de apariencia (Estilo canónico Teo)
  skinColor?: string;
  hairColor?: string;
  hairStyle?: HairStyle3D;
  outfitStyle?: OutfitStyle3D;
  outfitPrimaryColor?: string;
  outfitSecondaryColor?: string;
  pantsColor?: string;
  shoeColor?: string;
  glasses?: GlassesStyle3D;
  neckwear?: NeckwearStyle3D;
  showFreckles?: boolean;
  corporateBadge?: {
    label?: string;
    bgColor?: string;
  };
}

const INK_EYE = '#14161f';
const SOLE_COLOR = '#f3e7d3';

const Arm: React.FC<{
  side: -1 | 1;
  shoulderX: number;
  shoulderZ: number;
  elbowX: number;
  sleeveColor: string;
  accentColor: string;
  skinColor: string;
}> = ({side, shoulderX, shoulderZ, elbowX, sleeveColor, accentColor, skinColor}) => (
  <group position={[0.45 * side, 1.82, 0]} rotation={[shoulderX, 0, shoulderZ]}>
    <mesh position={[0, -0.21, 0]}>
      <capsuleGeometry args={[0.103, 0.22, 8, 16]} />
      <meshPhysicalMaterial color={sleeveColor} roughness={0.58} metalness={0.03} clearcoat={0.12} />
    </mesh>
    <mesh position={[0, -0.11, 0]} rotation={[0, 0, Math.PI / 2]}>
      <torusGeometry args={[0.106, 0.018, 8, 24]} />
      <meshPhysicalMaterial color={accentColor} roughness={0.6} />
    </mesh>
    <group position={[0, -0.41, 0]} rotation={[elbowX, 0, 0]}>
      <mesh position={[0, -0.18, 0]}>
        <capsuleGeometry args={[0.088, 0.19, 8, 16]} />
        <meshPhysicalMaterial color={sleeveColor} roughness={0.58} metalness={0.03} clearcoat={0.12} />
      </mesh>
      <mesh position={[0, -0.32, 0]} rotation={[0, 0, Math.PI / 2]}>
        <torusGeometry args={[0.092, 0.022, 8, 24]} />
        <meshPhysicalMaterial color={accentColor} roughness={0.6} />
      </mesh>
      {/* Mano esférica cartoon con pulgar */}
      <mesh position={[0, -0.39, 0.015]} scale={[1, 1.08, 0.9]}>
        <sphereGeometry args={[0.108, 20, 20]} />
        <meshPhysicalMaterial color={skinColor} roughness={0.52} clearcoat={0.08} />
      </mesh>
      <mesh position={[0.065 * side, -0.38, 0.06]} rotation={[0, 0, 0.5 * side]}>
        <capsuleGeometry args={[0.036, 0.055, 6, 10]} />
        <meshPhysicalMaterial color={skinColor} roughness={0.52} />
      </mesh>
    </group>
  </group>
);

const Leg: React.FC<{
  side: -1 | 1;
  hipX: number;
  kneeX: number;
  pantsColor: string;
  shoeColor: string;
  skinColor: string;
}> = ({side, hipX, kneeX, pantsColor, shoeColor, skinColor}) => (
  <group position={[0.215 * side, 1.04, 0]} rotation={[hipX, 0, 0]}>
    <mesh position={[0, -0.25, 0]}>
      <capsuleGeometry args={[0.14, 0.26, 8, 16]} />
      <meshPhysicalMaterial color={pantsColor} roughness={0.62} />
    </mesh>
    <group position={[0, -0.5, 0]} rotation={[kneeX, 0, 0]}>
      <mesh position={[0, -0.25, 0]}>
        <capsuleGeometry args={[0.116, 0.26, 8, 16]} />
        <meshPhysicalMaterial color={skinColor} roughness={0.55} />
      </mesh>
      <mesh position={[0, -0.42, 0]}>
        <cylinderGeometry args={[0.12, 0.12, 0.08, 20]} />
        <meshPhysicalMaterial color={SOLE_COLOR} roughness={0.72} />
      </mesh>
      {/* Zapato deportivo/casual con suela doble */}
      <group position={[0, -0.47, 0.08]}>
        <mesh>
          <boxGeometry args={[0.235, 0.14, 0.39]} />
          <meshPhysicalMaterial color={shoeColor} roughness={0.46} clearcoat={0.4} clearcoatRoughness={0.2} />
        </mesh>
        <mesh position={[0, -0.08, 0]}>
          <boxGeometry args={[0.255, 0.055, 0.42]} />
          <meshPhysicalMaterial color={SOLE_COLOR} roughness={0.75} />
        </mesh>
        <mesh position={[0, 0.04, 0.13]} rotation={[0.15, 0, 0]}>
          <boxGeometry args={[0.17, 0.035, 0.1]} />
          <meshPhysicalMaterial color="#f8fafc" roughness={0.6} />
        </mesh>
      </group>
    </group>
  </group>
);

export const ModularCharacter3D: React.FC<ModularCharacter3DProps> = ({
  f,
  fps = 30,
  position = [0, 0, 0],
  rotationY = 0,
  scale = 1,
  pose = 'idle',
  mood = 'neutral',
  mouthOpen = 0,
  lookX = 0,
  lookY = 0,
  blinkSeed = 11,

  skinColor = '#d9a471',
  hairColor = '#2b1e1a',
  hairStyle = 'teoTousled',
  outfitStyle = 'jacketExplorer',
  outfitPrimaryColor = '#e0a33a',
  outfitSecondaryColor = '#c48726',
  pantsColor = '#27344c',
  shoeColor = '#d95d39',
  glasses = 'none',
  neckwear = 'none',
  showFreckles = true,
  corporateBadge,
}) => {
  const t = f / fps;
  const blink = 1 - 0.88 * Math.pow(Math.max(0, Math.sin((f + blinkSeed) * 0.075)), 28);
  const breath = Math.sin(t * 2.1);
  const headBob = Math.sin(t * 1.7) * 0.012;
  const headLag = Math.sin((t - 0.12) * 1.7) * 0.01;
  const walkPhase = Math.sin(t * 6.2);
  const isWalking = pose === 'walk';

  // Configuración de cabeza según pose
  const headPitch =
    pose === 'think' ? 0.22 : pose === 'surprised' ? -0.28 : pose === 'present' ? -0.05 : 0;
  const headYaw = lookX * 0.22;
  const headRoll = Math.sin(t * 0.65) * 0.025 + lookX * 0.04;

  // Configuración cinemática de brazos
  let shoulderXBase = 0.04;
  let elbowBase = -0.12;
  let shoulderZBase = 0.11;

  if (pose === 'present') {
    shoulderXBase = -0.75;
    elbowBase = -0.45;
    shoulderZBase = 0.35;
  } else if (pose === 'talk') {
    shoulderXBase = -0.45;
    elbowBase = -0.55;
    shoulderZBase = 0.18;
  } else if (pose === 'think') {
    shoulderXBase = -1.1;
    elbowBase = -1.35;
    shoulderZBase = -0.15;
  }

  const swing = isWalking ? walkPhase * 0.48 : 0;
  const leftShoulderX = shoulderXBase + swing;
  const rightShoulderX = shoulderXBase - swing;
  const leftElbow = elbowBase + (isWalking ? Math.max(0, -walkPhase) * 0.2 : 0);
  const rightElbow = elbowBase + (isWalking ? Math.max(0, walkPhase) * 0.2 : 0);

  // Piernas
  const leftHip = isWalking ? -walkPhase * 0.46 : 0;
  const rightHip = isWalking ? walkPhase * 0.46 : 0;
  const leftKnee = isWalking ? Math.max(0, walkPhase) * 0.42 : 0.02;
  const rightKnee = isWalking ? Math.max(0, -walkPhase) * 0.42 : 0.02;

  // Expresiones faciales paramétricas
  const browTilt =
    mood === 'serious' ? 0.32 : mood === 'surprised' ? -0.18 : mood === 'curious' ? 0.12 : 0;
  const browY = mood === 'surprised' ? 0.26 : mood === 'serious' ? 0.19 : 0.215;
  const openAmount = Math.max(0, Math.min(1, mouthOpen));
  const mouthIsOpen = openAmount > 0.15;
  const smileRot = mood === 'serious' ? 0 : Math.PI;

  return (
    <group position={position} rotation={[0, rotationY, 0]} scale={scale}>
      <group position={[0, breath * 0.008, 0]}>
        {/* Piernas */}
        <Leg side={-1} hipX={leftHip} kneeX={leftKnee} pantsColor={pantsColor} shoeColor={shoeColor} skinColor={skinColor} />
        <Leg side={1} hipX={rightHip} kneeX={rightKnee} pantsColor={pantsColor} shoeColor={shoeColor} skinColor={skinColor} />

        {/* Cadera / Cinturón */}
        <mesh position={[0, 1.02, 0]} scale={[1.04, 1, 0.82]}>
          <capsuleGeometry args={[0.36, 0.14, 8, 20]} />
          <meshPhysicalMaterial color={pantsColor} roughness={0.62} />
        </mesh>

        {/* Torso con respiración */}
        <group scale={[1, 1 + breath * 0.008, 1]}>
          <mesh position={[0, 1.48, 0]} scale={[1.02, 1, 0.8]}>
            <capsuleGeometry args={[0.39, 0.34, 12, 24]} />
            <meshPhysicalMaterial
              color={outfitPrimaryColor}
              roughness={0.56}
              metalness={0.03}
              clearcoat={0.18}
              clearcoatRoughness={0.5}
            />
          </mesh>

          {/* Solapa / Cierre frontal */}
          <mesh position={[0, 1.23, 0.36]}>
            <boxGeometry args={[0.025, 0.52, 0.018]} />
            <meshPhysicalMaterial color={outfitSecondaryColor} roughness={0.6} />
          </mesh>

          {/* Credencial o Logotipo Corporativo (ej. Candidates / Un Dato Más) */}
          {corporateBadge && (
            <group position={[0.19, 1.52, 0.38]}>
              <mesh>
                <boxGeometry args={[0.15, 0.09, 0.015]} />
                <meshStandardMaterial color={corporateBadge.bgColor || '#ffffff'} roughness={0.4} />
              </mesh>
              <mesh position={[0, 0.035, 0.009]}>
                <boxGeometry args={[0.08, 0.018, 0.005]} />
                <meshBasicMaterial color="#d97706" />
              </mesh>
            </group>
          )}

          {/* Cuello del personaje */}
          <mesh position={[0, 2.03, 0]}>
            <cylinderGeometry args={[0.135, 0.15, 0.2, 20]} />
            <meshPhysicalMaterial color={skinColor} roughness={0.54} />
          </mesh>

          {/* Accesorios de cuello */}
          {neckwear === 'scarf' && (
            <mesh position={[0, 1.98, 0]} rotation={[Math.PI / 2, 0, 0]}>
              <torusGeometry args={[0.285, 0.092, 10, 36]} />
              <meshPhysicalMaterial color="#2a9d8f" roughness={0.7} metalness={0.02} />
            </mesh>
          )}
          {neckwear === 'tie' && (
            <mesh position={[0, 1.72, 0.39]} rotation={[0.05, 0, 0]}>
              <boxGeometry args={[0.07, 0.36, 0.02]} />
              <meshPhysicalMaterial color="#991b1b" roughness={0.65} />
            </mesh>
          )}

          {/* Brazos cinemáticos */}
          <Arm
            side={-1}
            shoulderX={leftShoulderX}
            shoulderZ={-shoulderZBase}
            elbowX={leftElbow}
            sleeveColor={outfitPrimaryColor}
            accentColor={outfitSecondaryColor}
            skinColor={skinColor}
          />
          <Arm
            side={1}
            shoulderX={rightShoulderX}
            shoulderZ={shoulderZBase}
            elbowX={rightElbow}
            sleeveColor={outfitPrimaryColor}
            accentColor={outfitSecondaryColor}
            skinColor={skinColor}
          />

          {/* Cabeza canónica estilo Teo */}
          <group position={[0, 2.55 + headBob + headLag, 0]} rotation={[headPitch, headYaw, headRoll]} scale={0.96}>
            <mesh position={[0, 0, -0.02]} scale={[1.03, 0.9, 0.97]}>
              <sphereGeometry args={[0.64, 32, 32]} />
              <meshPhysicalMaterial color={skinColor} roughness={0.52} clearcoat={0.08} clearcoatRoughness={0.6} />
            </mesh>

            {/* Orejas */}
            {[-1, 1].map((side) => (
              <mesh key={`ear-${side}`} position={[0.64 * side, 0, -0.02]} scale={[0.55, 1, 0.8]}>
                <sphereGeometry args={[0.14, 18, 18]} />
                <meshPhysicalMaterial color={skinColor} roughness={0.54} />
              </mesh>
            ))}

            {/* Cabello modular */}
            <mesh position={[0, 0.105, -0.1]} scale={[1.02, 0.82, 1.01]}>
              <sphereGeometry args={[0.66, 32, 32]} />
              <meshPhysicalMaterial color={hairColor} roughness={0.58} clearcoat={0.2} clearcoatRoughness={0.4} />
            </mesh>
            {hairStyle === 'teoTousled' && (
              <>
                {[-0.3, -0.02, 0.28].map((x, idx) => (
                  <mesh key={`fringe-${idx}`} position={[x, 0.335, 0.52]} scale={[1.25, 0.8, 0.72]}>
                    <sphereGeometry args={[0.155, 20, 16]} />
                    <meshPhysicalMaterial color={hairColor} roughness={0.58} clearcoat={0.2} />
                  </mesh>
                ))}
              </>
            )}
            {hairStyle === 'executivePart' && (
              <mesh position={[0.08, 0.36, 0.32]} rotation={[0, 0, -0.18]} scale={[1.3, 0.45, 0.85]}>
                <capsuleGeometry args={[0.22, 0.35, 8, 16]} />
                <meshPhysicalMaterial color={hairColor} roughness={0.55} clearcoat={0.25} />
              </mesh>
            )}

            {/* Ojos de tinta negra con catchlight blanco y pestañeo paramétrico */}
            {[-1, 1].map((side) => (
              <group key={`eye-${side}`}>
                <mesh
                  position={[0.228 * side + lookX * 0.028, 0.015 + lookY * 0.018, 0.595]}
                  scale={[1, 1.1 * (0.12 + 0.88 * blink), 0.58]}
                >
                  <sphereGeometry args={[0.1, 22, 22]} />
                  <meshPhysicalMaterial color={INK_EYE} roughness={0.2} metalness={0.05} clearcoat={0.9} />
                </mesh>
                <mesh position={[0.255 * side + lookX * 0.028, 0.058 + lookY * 0.018, 0.652]} scale={[1, 0.9 * blink + 0.1, 0.5]}>
                  <sphereGeometry args={[0.024, 14, 14]} />
                  <meshBasicMaterial color="#ffffff" />
                </mesh>
              </group>
            ))}

            {/* Gafas o Goggles según accesorios */}
            {glasses === 'aviatorGoggles' && (
              <>
                <mesh position={[0, 0.345, -0.02]} rotation={[Math.PI / 2, 0, 0]} scale={[1, 1, 0.9]}>
                  <torusGeometry args={[0.62, 0.028, 8, 48]} />
                  <meshPhysicalMaterial color="#8a5a28" roughness={0.55} metalness={0.25} />
                </mesh>
                {[-1, 1].map((side) => (
                  <group key={`goggle-${side}`} position={[0.215 * side, 0.36, 0.56]} rotation={[-0.24, 0.12 * side, 0]}>
                    <mesh>
                      <torusGeometry args={[0.135, 0.03, 10, 32]} />
                      <meshStandardMaterial color="#c98b2e" metalness={0.7} roughness={0.3} />
                    </mesh>
                    <mesh position={[0, 0, 0.012]}>
                      <circleGeometry args={[0.115, 32]} />
                      <meshPhysicalMaterial color="#ffcf5c" transparent opacity={0.18} roughness={0.08} metalness={0.1} clearcoat={1} side={2} />
                    </mesh>
                  </group>
                ))}
              </>
            )}
            {glasses === 'roundSpecs' && (
              <>
                {[-1, 1].map((side) => (
                  <mesh key={`spec-${side}`} position={[0.225 * side, 0.02, 0.64]}>
                    <torusGeometry args={[0.115, 0.016, 8, 28]} />
                    <meshStandardMaterial color="#1e293b" metalness={0.8} roughness={0.2} />
                  </mesh>
                ))}
                <mesh position={[0, 0.03, 0.645]}>
                  <boxGeometry args={[0.07, 0.015, 0.01]} />
                  <meshStandardMaterial color="#1e293b" metalness={0.8} roughness={0.2} />
                </mesh>
              </>
            )}

            {/* Cejas */}
            {[-1, 1].map((side) => (
              <mesh key={`brow-${side}`} position={[0.23 * side, browY, 0.615]} rotation={[0, 0, -side * browTilt]}>
                <capsuleGeometry args={[0.022, 0.105, 6, 10]} />
                <meshPhysicalMaterial color={hairColor} roughness={0.62} />
              </mesh>
            ))}

            {/* Nariz de botón cálida */}
            <mesh position={[0, -0.06, 0.638]}>
              <sphereGeometry args={[0.052, 16, 16]} />
              <meshPhysicalMaterial color={skinColor} roughness={0.56} />
            </mesh>

            {/* Boca paramétrica */}
            {mouthIsOpen ? (
              <group position={[0, -0.2, 0.6]}>
                <mesh scale={[1, 0.95 * openAmount + 0.22, 0.5]}>
                  <sphereGeometry args={[0.07, 18, 18]} />
                  <meshPhysicalMaterial color="#5b1f2a" roughness={0.5} />
                </mesh>
                <mesh position={[0, -0.035 * openAmount, 0.018]} scale={[1.15, 0.65, 0.55]}>
                  <sphereGeometry args={[0.04, 14, 14]} />
                  <meshPhysicalMaterial color="#c45a62" roughness={0.6} />
                </mesh>
              </group>
            ) : (
              <mesh position={[0, -0.17, 0.6]} rotation={[0, 0, smileRot]} scale={[1, 0.78, 0.6]}>
                <torusGeometry args={[0.073, 0.013, 8, 24, Math.PI]} />
                <meshPhysicalMaterial color="#6b2b2e" roughness={0.55} />
              </mesh>
            )}

            {/* Rubor en mejillas */}
            {[-1, 1].map((side) => (
              <mesh key={`cheek-${side}`} position={[0.41 * side, -0.09, 0.535]} scale={[1, 0.6, 0.32]}>
                <sphereGeometry args={[0.095, 16, 16]} />
                <meshBasicMaterial color="#e88c86" transparent opacity={0.28} depthWrite={false} />
              </mesh>
            ))}

            {/* Pecas sutiles */}
            {showFreckles &&
              [-1, 1].map((side) =>
                [-0.035, 0, 0.035].map((offset, idx) => (
                  <mesh key={`freckle-${side}-${idx}`} position={[0.33 * side + offset, -0.045 + Math.abs(offset) * 0.4, 0.6]}>
                    <sphereGeometry args={[0.011, 8, 8]} />
                    <meshBasicMaterial color="#b97852" />
                  </mesh>
                ))
              )}
          </group>
        </group>
      </group>
    </group>
  );
};
