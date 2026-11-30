import React from 'react';

/**
 * Preset de iluminación PBR Cyberpunk con alto contraste tonal.
 * Key light cian, rim light magenta profunda y luz suave de relleno.
 */
export const CyberpunkNeonLighting: React.FC<{
  intensity?: number;
}> = ({intensity = 1.0}) => {
  return (
    <group>
      <ambientLight intensity={0.25 * intensity} color="#0f172a" />
      {/* Key light cyan */}
      <directionalLight
        position={[4, 5, 4]}
        intensity={2.8 * intensity}
        color="#06b6d4"
        castShadow
      />
      {/* Rim light magenta */}
      <directionalLight
        position={[-5, 3, -4]}
        intensity={3.5 * intensity}
        color="#d946ef"
      />
      {/* Fill light violet */}
      <pointLight
        position={[0, -2, 3]}
        intensity={1.2 * intensity}
        color="#8b5cf6"
      />
    </group>
  );
};

/**
 * Preset de iluminación PBR comercial cálida de alto refinamiento.
 */
export const CommercialWarmLighting: React.FC<{
  intensity?: number;
}> = ({intensity = 1.0}) => {
  return (
    <group>
      <ambientLight intensity={0.4 * intensity} color="#fef3c7" />
      <directionalLight
        position={[3, 6, 4]}
        intensity={2.5 * intensity}
        color="#fffbeb"
        castShadow
      />
      <directionalLight
        position={[-4, 2, -3]}
        intensity={1.8 * intensity}
        color="#fef3c7"
      />
      <pointLight
        position={[0, 4, 2]}
        intensity={0.8 * intensity}
        color="#fbbf24"
      />
    </group>
  );
};

export interface SceneAtmosphere3D {
  bgTopColor: string;
  bgBottomColor: string;
  bgGlowColor: string;
  bgGlowOpacity: number;
  fogColor: string;
  lightScale: number;
}

/**
 * Motor dinámico de atmósferas cromáticas 3D por temática y fracción de escena.
 * Erradica entornos oscuros o planos, aplicando paletas cinematográficas vibrantes.
 */
export function getDynamicAtmosphere3D(
  theme: 'ocean' | 'science' | 'corporate' | 'mystery' | 'nature',
  fraction: 'hook' | 'fact' | 'twist' | 'comedy' | 'finale' = 'hook'
): SceneAtmosphere3D {
  if (theme === 'ocean') {
    switch (fraction) {
      case 'hook':
        return {
          bgTopColor: '#0284c7',
          bgBottomColor: '#082f49',
          bgGlowColor: '#38bdf8',
          bgGlowOpacity: 0.34,
          fogColor: '#0c4a6e',
          lightScale: 0.85,
        };
      case 'fact':
        return {
          bgTopColor: '#0369a1',
          bgBottomColor: '#0a2540',
          bgGlowColor: '#22d3ee',
          bgGlowOpacity: 0.32,
          fogColor: '#075985',
          lightScale: 0.85,
        };
      case 'twist':
        return {
          bgTopColor: '#1e3a8a',
          bgBottomColor: '#090d16',
          bgGlowColor: '#3b82f6',
          bgGlowOpacity: 0.36,
          fogColor: '#172554',
          lightScale: 0.78,
        };
      case 'comedy':
        return {
          bgTopColor: '#0891b2',
          bgBottomColor: '#083344',
          bgGlowColor: '#f59e0b',
          bgGlowOpacity: 0.28,
          fogColor: '#155e75',
          lightScale: 0.88,
        };
      case 'finale':
      default:
        return {
          bgTopColor: '#0284c7',
          bgBottomColor: '#0c4a6e',
          bgGlowColor: '#7dd3fc',
          bgGlowOpacity: 0.36,
          fogColor: '#0369a1',
          lightScale: 0.88,
        };
    }
  }

  if (theme === 'nature') {
    return {
      bgTopColor: fraction === 'twist' ? '#1e293b' : '#38bdf8',
      bgBottomColor: fraction === 'twist' ? '#0f172a' : '#15803d',
      bgGlowColor: '#fde68a',
      bgGlowOpacity: 0.4,
      fogColor: fraction === 'twist' ? '#1e293b' : '#0ea5e9',
      lightScale: 1.1,
    };
  }

  if (theme === 'corporate') {
    return {
      bgTopColor: '#1e293b',
      bgBottomColor: '#0f172a',
      bgGlowColor: '#38bdf8',
      bgGlowOpacity: 0.36,
      fogColor: '#0f172a',
      lightScale: 1.05,
    };
  }

  return {
    bgTopColor: fraction === 'twist' ? '#312e81' : '#1e1b4b',
    bgBottomColor: '#090d16',
    bgGlowColor: '#6366f1',
    bgGlowOpacity: 0.38,
    fogColor: '#1e1b4b',
    lightScale: 1.0,
  };
}
