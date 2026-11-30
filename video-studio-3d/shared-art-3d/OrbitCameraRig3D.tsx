import React, {useEffect} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';

/**
 * Rig cinemático de cámara con movimiento orbital y enfoque paramétrico sobre el objetivo.
 */
export const OrbitCameraRig3D: React.FC<{
  progress: number; // 0..1 avance en la escena
  radius?: number;
  height?: number;
  target?: [number, number, number];
  angleStart?: number;
  angleSpan?: number;
}> = ({
  progress,
  radius = 5.2,
  height = 1.8,
  target = [0, 0, 0],
  angleStart = 0,
  angleSpan = Math.PI * 0.5,
}) => {
  const {camera} = useThree();

  useEffect(() => {
    const currentAngle = angleStart + progress * angleSpan;
    const x = Math.sin(currentAngle) * radius + target[0];
    const z = Math.cos(currentAngle) * radius + target[2];
    const y = height + target[1];

    camera.position.set(x, y, z);
    camera.lookAt(new THREE.Vector3(target[0], target[1], target[2]));
    camera.updateProjectionMatrix();
  }, [camera, progress, radius, height, target, angleStart, angleSpan]);

  return null;
};
