import React from 'react';
import {StudioStage3D, StudioStage3DProps} from 'shared-art-3d';

/**
 * Escenario PBR Híbrido 2D+3D (`HybridStage3D`).
 * Envuelve `StudioStage3D` con iluminación balanceada (luz clave cálida + rim de contraste +
 * ambiente contenido) para que entornos PBR 3D y recortes 2D iluminados brillen juntos
 * con colores vivos sin lavado de contraste.
 */
export interface HybridCameraPreset {
  pos: [number, number, number];
  look: [number, number, number];
  fov: number;
}

export function easeInOutCubic(t: number): number {
  const c = Math.max(0, Math.min(1, t));
  return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
}

export function lerp3(
  a: [number, number, number],
  b: [number, number, number],
  t: number,
): [number, number, number] {
  return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
}

export const HybridStage3D: React.FC<
  StudioStage3DProps & {
    keyLightColor?: string;
    rimLightColor?: string;
  }
> = ({
  lightScale = 0.46,
  environmentIntensity = 0.36,
  exposure = 0.92,
  keyLightColor = '#fff5d6',
  rimLightColor = '#38bdf8',
  children,
  ...rest
}) => {
  return (
    <StudioStage3D
      lightScale={lightScale}
      environmentIntensity={environmentIntensity}
      exposure={exposure}
      {...rest}
    >
      <directionalLight position={[5.5, 8.5, 7.5]} intensity={2.35} color={keyLightColor} />
      <directionalLight position={[-6.0, 5.0, -5.5]} intensity={1.3} color={rimLightColor} />
      <pointLight position={[0, 3.2, 5.2]} intensity={1.1} color="#ffffff" />
      {children}
    </StudioStage3D>
  );
};
