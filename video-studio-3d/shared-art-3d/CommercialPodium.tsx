import React, {useMemo} from 'react';
import * as THREE from 'three';
import {PBR_PRESETS} from './pbrMaterials';

/**
 * Podio de exhibición comercial 3D para productos, dispositivos y destacados.
 * Incluye base cilíndrica biselada, superficie antideslumbrante y anillo de acento luminoso opcional.
 */
export const CommercialPodium3D: React.FC<{
  radius?: number;
  height?: number;
  basePreset?: keyof typeof PBR_PRESETS;
  accentColor?: string;
  showAccentRing?: boolean;
  position?: [number, number, number];
  rotation?: [number, number, number];
  scale?: number;
}> = ({
  radius = 2.2,
  height = 0.45,
  basePreset = 'gunmetal',
  accentColor = '#f59e0b',
  showAccentRing = false,
  position = [0, -1.2, 0],
  rotation = [0, 0, 0],
  scale = 1,
}) => {
  const cylinderGeo = useMemo(() => {
    return new THREE.CylinderGeometry(radius, radius * 1.08, height, 64);
  }, [radius, height]);

  const ringGeo = useMemo(() => {
    return new THREE.TorusGeometry(radius * 1.05, 0.035, 16, 64);
  }, [radius]);

  const baseMat = useMemo(() => {
    const config = PBR_PRESETS[basePreset] || PBR_PRESETS.gunmetal;
    return new THREE.MeshStandardMaterial({
      color: config.color,
      roughness: config.roughness,
      metalness: config.metalness,
    });
  }, [basePreset]);

  const accentMat = useMemo(() => {
    return new THREE.MeshBasicMaterial({
      color: new THREE.Color(accentColor),
    });
  }, [accentColor]);

  return (
    <group position={position} rotation={rotation} scale={scale}>
      <mesh geometry={cylinderGeo} material={baseMat} receiveShadow castShadow />
      {showAccentRing && (
        <mesh
          geometry={ringGeo}
          material={accentMat}
          position={[0, height / 2, 0]}
          rotation={[Math.PI / 2, 0, 0]}
        />
      )}
    </group>
  );
};
