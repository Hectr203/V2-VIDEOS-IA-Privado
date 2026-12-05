import React, {useEffect, useMemo} from 'react';
import * as THREE from 'three';
import {drawFrontBoot} from './BootAssets';

/**
 * EDICIÓN PÚBLICA (OPEN-CORE COMMUNITY EDITION) — `CutoutHeroPublic2DIn3D`
 * ---------------------------------------------------------------------------
 * Dibuja un personaje 2D ilustrado estilo *Stick-Hero* base de forma 100 %
 * síncrona sobre HTMLCanvasElement (`512×640`) y lo proyecta como `THREE.CanvasTexture`
 * transparente sobre un plano dentro del mundo 3D PBR (`alphaTest={0.45}`).
 *
 * Para funciones avanzadas de retención viral (extremidades tipo tubo flexible en S,
 * dedos individuales articulados y bufandas/hilos sueltos con ondas viajeras),
 * consultar la capa comercial privada en `shared-art-hybrid/privado/pro-hybrid-pack/`.
 */

export type PublicHybridRole = 'worker' | 'neighbor' | 'driver' | 'kid';
export type PublicHybridPose = 'idle' | 'pointing' | 'shocked' | 'crossed' | 'celebrating' | 'explaining';

export interface CutoutHeroPublic2DIn3DProps {
  role?: PublicHybridRole;
  position?: [number, number, number];
  rotationY?: number;
  scale?: number;
  flipX?: boolean;
  pose?: PublicHybridPose;
  speaking?: boolean;
  f: number;
}

const ROLE_COLORS: Record<PublicHybridRole, {coat: string; hat: string; scaleY: number}> = {
  worker: {coat: '#2a7f8e', hat: '#eab308', scaleY: 1.0},
  neighbor: {coat: '#be185d', hat: '#5c2d16', scaleY: 0.96},
  driver: {coat: '#334155', hat: '#cbd5e1', scaleY: 1.02},
  kid: {coat: '#dc2626', hat: '#dc2626', scaleY: 0.84},
};

const drawStickArm = (ctx: CanvasRenderingContext2D, sx: number, sy: number, ex: number, ey: number, frame: number, side: -1 | 1, ink: string, coat: string) => {
  const bob = Math.sin(frame * 0.12 + (side === 1 ? 1.05 : 0)) * 5;
  ctx.lineCap = 'round';
  ctx.strokeStyle = ink;
  ctx.lineWidth = 11;
  ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(ex, ey + bob); ctx.stroke();
  ctx.strokeStyle = coat;
  ctx.lineWidth = 7;
  ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(ex, ey + bob); ctx.stroke();
};

export const CutoutHeroPublic2DIn3D: React.FC<CutoutHeroPublic2DIn3DProps> = ({
  role = 'worker',
  position = [0, 0, 0],
  rotationY = 0,
  scale = 1,
  flipX = false,
  pose = 'idle',
  speaking = false,
  f,
}) => {
  const {canvas, tex} = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = 512;
    c.height = 640;
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.minFilter = THREE.LinearFilter;
    t.magFilter = THREE.LinearFilter;
    t.generateMipmaps = false;
    return {canvas: c, tex: t};
  }, []);

  useEffect(() => {
    return () => {
      tex.dispose();
    };
  }, [tex]);

  // Dibujo síncrono determinista en Canvas2D por fotograma
  useMemo(() => {
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.clearRect(0, 0, 512, 640);
    ctx.save();
    ctx.translate(256, 608);
    if (flipX) ctx.scale(-1, 1);

    const cfg = ROLE_COLORS[role];
    const breath = Math.sin(f * 0.09) * 3;
    const blink = (f % 112) > 107 ? 0.15 : 1;
    const mouthOpen = speaking ? 4 + Math.abs(Math.sin(f * 0.42)) * 9 : 2;
    const ink = '#1a1412';

    // Piernas y botas integradas, simétricas y mirando al frente.
    ctx.strokeStyle = ink;
    ctx.lineWidth = 10;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    [-22, 22].forEach((lx) => {
      ctx.beginPath();
      ctx.moveTo(lx, -110);
      ctx.lineTo(lx, -52);
      ctx.stroke();
      drawFrontBoot(ctx, lx, -69, 36);
    });

    const coatTopY = -282 + breath;
    const coatBotY = -105;
    // Head bottom touches the jacket top: no neck, no body overlap.
    const headY = coatTopY - 64;

    // Brazos rectos tipo palito: el ángulo indica el gesto y el extremo oscila arriba/abajo.
    const armL =
      pose === 'celebrating'
        ? {x: -102, y: headY - 40}
        : pose === 'shocked'
        ? {x: -92, y: headY + 12}
        : {x: -96, y: coatTopY + 86};
    const armR =
      pose === 'pointing'
        ? {x: 138, y: coatTopY - 12}
        : pose === 'celebrating'
        ? {x: 102, y: headY - 40}
        : pose === 'shocked'
        ? {x: 92, y: headY + 12}
        : {x: 104, y: coatTopY + 72};

    drawStickArm(ctx, -54, coatTopY + 26, armL.x, armL.y, f, -1, ink, cfg.coat);

    // Abrigo base
    ctx.fillStyle = cfg.coat;
    ctx.beginPath();
    ctx.moveTo(-56, coatTopY);
    ctx.lineTo(56, coatTopY);
    ctx.lineTo(68, coatBotY);
    ctx.quadraticCurveTo(0, coatBotY + 20, -68, coatBotY);
    ctx.closePath();
    ctx.fill();
    ctx.lineWidth = 6;
    ctx.stroke();

    // Cabeza porcelana con volumen radial
    const hGrad = ctx.createRadialGradient(-16, headY - 18, 8, 0, headY, 68);
    hGrad.addColorStop(0, '#ffffff');
    hGrad.addColorStop(0.7, '#f1f5f9');
    hGrad.addColorStop(1, '#cbd5e1');

    ctx.fillStyle = hGrad;
    ctx.beginPath();
    ctx.arc(0, headY, 64, 0, Math.PI * 2);
    ctx.fill();
    ctx.lineWidth = 6.5;
    ctx.stroke();

    // Ojos y cejas
    ctx.fillStyle = ink;
    [-19, 19].forEach((ex) => {
      ctx.save();
      ctx.translate(ex, headY + 2);
      ctx.scale(1, blink);
      ctx.beginPath();
      ctx.arc(0, 0, 9.35, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#ffffff';
      ctx.beginPath(); ctx.arc(-2.7, -3.2, 2.4, 0, Math.PI * 2); ctx.fill();
      ctx.globalAlpha = 0.85;
      ctx.beginPath(); ctx.arc(2.8, 2.7, 1.1, 0, Math.PI * 2); ctx.fill();
      ctx.globalAlpha = 1;
      ctx.restore();
    });
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.moveTo(-30, headY - 12);
    ctx.lineTo(-8, headY - 10);
    ctx.moveTo(8, headY - 10);
    ctx.lineTo(30, headY - 12);
    ctx.stroke();

    // Boca
    ctx.fillStyle = '#451a1a';
    ctx.beginPath();
    ctx.ellipse(0, headY + 24, 13, mouthOpen, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.lineWidth = 3.5;
    ctx.stroke();

    // Sombrero / gorra base
    ctx.fillStyle = cfg.hat;
    ctx.beginPath();
    ctx.moveTo(-64, headY - 22);
    ctx.bezierCurveTo(-60, headY - 78, 60, headY - 78, 64, headY - 22);
    ctx.closePath();
    ctx.fill();
    ctx.lineWidth = 5.5;
    ctx.stroke();

    drawStickArm(ctx, 54, coatTopY + 26, armR.x, armR.y, f, 1, ink, cfg.coat);

    ctx.restore();
    tex.needsUpdate = true;
  }, [canvas, tex, role, flipX, pose, speaking, f]);

  const roleScaleY = ROLE_COLORS[role].scaleY;
  const h3D = 2.45 * scale * roleScaleY;
  const w3D = h3D * (512 / 640);

  return (
    <group position={position} rotation={[0, rotationY, 0]}>
      {/* Sombra real proyectada sobre el asfalto 3D */}
      <mesh position={[0.16, 0.018, 0.08]} rotation={[-Math.PI / 2, 0, -0.25]}>
        <circleGeometry args={[0.42 * scale, 24]} />
        <meshBasicMaterial color="#090d16" transparent opacity={0.42} />
      </mesh>

      {/* Plano 2D integrado en espacio 3D */}
      <mesh position={[0, h3D * 0.5 - 0.02, 0]} castShadow>
        <planeGeometry args={[w3D, h3D]} />
        <meshStandardMaterial
          map={tex}
          alphaTest={0.45}
          transparent
          side={THREE.DoubleSide}
          roughness={0.85}
          emissiveMap={tex}
          emissive="#ffffff"
          emissiveIntensity={0.42}
        />
      </mesh>
    </group>
  );
};
