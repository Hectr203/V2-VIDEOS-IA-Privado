import React, {useMemo} from 'react';
import * as THREE from 'three';
import {PBR_PRESETS} from './pbrMaterials';

/**
 * Tarjeta o placa flotante 3D biselada para mostrar métricas, iconos o infografías.
 * Estilo cristal acrílico o metal anodizado con borde de destaque.
 */
export const FloatingCard3D: React.FC<{
  width?: number;
  height?: number;
  depth?: number;
  bevelSize?: number;
  materialPreset?: keyof typeof PBR_PRESETS;
  accentColor?: string;
  position?: [number, number, number];
  rotation?: [number, number, number];
  scale?: number;
}> = ({
  width = 2.4,
  height = 1.4,
  depth = 0.12,
  bevelSize = 0.04,
  materialPreset = 'glassUltraClear',
  accentColor = '#38bdf8',
  position = [0, 0, 0],
  rotation = [0.15, -0.2, 0],
  scale = 1,
}) => {
  const cardGeo = useMemo(() => {
    const shape = new THREE.Shape();
    const r = 0.15;
    const w2 = width / 2;
    const h2 = height / 2;

    shape.moveTo(-w2 + r, -h2);
    shape.lineTo(w2 - r, -h2);
    shape.quadraticCurveTo(w2, -h2, w2, -h2 + r);
    shape.lineTo(w2, h2 - r);
    shape.quadraticCurveTo(w2, h2, w2 - r, h2);
    shape.lineTo(-w2 + r, h2);
    shape.quadraticCurveTo(-w2, h2, -w2, h2 - r);
    shape.lineTo(-w2, -h2 + r);
    shape.quadraticCurveTo(-w2, -h2, -w2 + r, -h2);

    const geo = new THREE.ExtrudeGeometry(shape, {
      depth,
      bevelEnabled: true,
      bevelSegments: 4,
      steps: 1,
      bevelSize,
      bevelThickness: bevelSize,
    });
    geo.center();
    return geo;
  }, [width, height, depth, bevelSize]);

  const material = useMemo(() => {
    const config = PBR_PRESETS[materialPreset] || PBR_PRESETS.gunmetal;
    return new THREE.MeshPhysicalMaterial({
      color: config.color,
      roughness: config.roughness,
      metalness: config.metalness,
      transmission: config.transmission ?? 0,
      ior: config.ior ?? 1.5,
      transparent: (config.transmission ?? 0) > 0,
      opacity: (config.transmission ?? 0) > 0 ? 0.9 : 1.0,
    });
  }, [materialPreset]);

  return (
    <group position={position} rotation={rotation} scale={scale}>
      <mesh geometry={cardGeo} material={material} castShadow receiveShadow />
    </group>
  );
};
