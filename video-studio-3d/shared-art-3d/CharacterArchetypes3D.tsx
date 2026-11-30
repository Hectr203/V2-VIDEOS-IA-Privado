import React from 'react';
import {ModularCharacter3D, ModularCharacter3DProps} from './ModularCharacter3D';

/**
 * Arquetipo Ejecutivo 3D (Estilo Teo):
 * Traje corporativo azul marino, corbata y gafas estilizadas. Ideal para empresas como Candidates.
 */
export const ExecutiveCharacter3D: React.FC<Partial<ModularCharacter3DProps>> = (props) => {
  return (
    <ModularCharacter3D
      f={0}
      hairStyle="executivePart"
      hairColor="#1e293b"
      outfitStyle="businessSuit"
      outfitPrimaryColor="#1e293b"
      outfitSecondaryColor="#0f172a"
      pantsColor="#1e293b"
      shoeColor="#0f172a"
      neckwear="tie"
      glasses="executiveFrames"
      showFreckles={false}
      corporateBadge={{
        label: 'CANDIDATES',
        bgColor: '#ffffff',
      }}
      {...props}
    />
  );
};

/**
 * Arquetipo Científico 3D (Estilo Teo):
 * Atuendo neutro gris pizarra sobrio (sin blanco puro que sature la escena), lentes redondos y credencial.
 * Ideal para misterios o ciencia en Un Dato Más.
 */
export const ScientistCharacter3D: React.FC<Partial<ModularCharacter3DProps>> = (props) => {
  return (
    <ModularCharacter3D
      f={0}
      hairStyle="teoTousled"
      hairColor="#475569"
      outfitStyle="labCoat"
      outfitPrimaryColor="#4b5563"
      outfitSecondaryColor="#374151"
      pantsColor="#1f2937"
      shoeColor="#111827"
      glasses="roundSpecs"
      showFreckles={true}
      corporateBadge={{
        label: 'UN DATO MÁS',
        bgColor: '#f59e0b',
      }}
      {...props}
    />
  );
};

/**
 * Arquetipo Presentador 3D (Estilo Teo):
 * Chaqueta moderna color ámbar, bufanda o cuello estilizado y morral opcional.
 */
export const PresenterCharacter3D: React.FC<Partial<ModularCharacter3DProps>> = (props) => {
  return (
    <ModularCharacter3D
      f={0}
      hairStyle="teoTousled"
      hairColor="#2b1e1a"
      outfitStyle="jacketExplorer"
      outfitPrimaryColor="#e0a33a"
      outfitSecondaryColor="#c48726"
      pantsColor="#27344c"
      shoeColor="#d95d39"
      neckwear="scarf"
      showFreckles={true}
      corporateBadge={{
        label: 'CREADOR',
        bgColor: '#f59e0b',
      }}
      {...props}
    />
  );
};
