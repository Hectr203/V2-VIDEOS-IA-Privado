import React, {useMemo} from 'react';
import * as THREE from 'three';

/**
 * Cuadrícula de perspectiva 3D tecnológica con horizonte luminoso y partículas ambientales.
 * Ideal para temas de datos, finanzas, software o ciencia.
 */
export const TechGrid3D: React.FC<{
  size?: number;
  divisions?: number;
  gridColor?: string;
  centerColor?: string;
  particleCount?: number;
  position?: [number, number, number];
  rotation?: [number, number, number];
}> = ({
  size = 40,
  divisions = 40,
  gridColor = '#1e293b',
  centerColor = '#38bdf8',
  particleCount = 60,
  position = [0, -1.5, 0],
  rotation = [0, 0, 0],
}) => {
  const gridHelper = useMemo(() => {
    return new THREE.GridHelper(size, divisions, new THREE.Color(centerColor), new THREE.Color(gridColor));
  }, [size, divisions, centerColor, gridColor]);

  const particlesGeo = useMemo(() => {
    const geo = new THREE.BufferGeometry();
    const posArray = new Float32Array(particleCount * 3);
    for (let i = 0; i < particleCount * 3; i += 3) {
      posArray[i] = (Math.random() - 0.5) * (size * 0.8);
      posArray[i + 1] = Math.random() * 6;
      posArray[i + 2] = (Math.random() - 0.5) * (size * 0.8);
    }
    geo.setAttribute('position', new THREE.BufferAttribute(posArray, 3));
    return geo;
  }, [particleCount, size]);

  const particleMat = useMemo(() => {
    return new THREE.PointsMaterial({
      color: new THREE.Color(centerColor),
      size: 0.08,
      transparent: true,
      opacity: 0.6,
      blending: THREE.AdditiveBlending,
    });
  }, [centerColor]);

  return (
    <group position={position} rotation={rotation}>
      <primitive object={gridHelper} />
      <points geometry={particlesGeo} material={particleMat} />
    </group>
  );
};
