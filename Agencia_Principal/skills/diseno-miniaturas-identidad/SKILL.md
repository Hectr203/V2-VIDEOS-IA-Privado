---
name: diseno-miniaturas-identidad
description: Estándar de diseño de miniaturas de alto CTR con identidad de marca para 2D y 3D. Garantiza que cada portada combine la paleta de colores oficial y detalles del logotipo de la empresa o canal (como Un Dato Más o clientes externos) con el protagonismo visual claro del tema específico del video.
---

# Diseño de Miniaturas con Identidad de Marca (`diseno-miniaturas-identidad`)

Esta skill define las reglas de dirección de arte para que **toda miniatura** (`renders/thumbnail.png` o `renders/miniatura-*.png`) sea instantáneamente reconocible como parte de la marca/canal y, al mismo tiempo, deje 100 % claro de qué trata ese video en particular.

---

## 1. Principio Dual: Marca + Tema del Video

Una miniatura efectiva nunca es genérica ni sacrifica la identidad de la marca:
1. **Identidad de Marca (30 % del lenguaje visual):**
   - Consultar siempre `Agencia_Principal/contexts/brands/<canal>/identidad_visual.md` antes de diseñar.
   - Aplicar la **paleta oficial** del canal o empresa en los gradientes de contraste, badges, marcos tipográficos y destellos de acento.
   - Integrar **detalles reconocibles del logotipo** (sello/emblema discreto, isotipo o motivo gráfico de la marca) en la zona superior o esquina de firma, sin invadir al personaje ni al texto principal.
2. **Protagonismo del Tema (70 % del impacto visual):**
   - El centro visual lo ocupa la **escena o personaje clave del video** (en 3D, bajo el **Estilo Teo 3D** con expresión facial clara).
   - Titular corto de alto impacto (`3–5` palabras máx.) en contraste máximo sobre el gradiente de marca.
   - **Prohibido:** reutilizar portadas de otros proyectos, usar fondos neutros sin relación al tema, o añadir anillos decorativos (`BeveledRing3D`).

---

## 2. Paletas e Identidades Canónicas

### 2.1 Canal `un-dato-mas`
- **Fuente:** `Agencia_Principal/contexts/brands/un-dato-mas/identidad_visual.md` y `video-studio-3d/shared-art/components/BrandCard.tsx`.
- **Paleta oficial:**
  - Berenjena profundo: `#321c3a` (sombra `#25132d` / `#140a1a`)
  - Verde Lima vibrante: `#d7f36b`
  - Crema marfil: `#fff4d9` / `#fff8e7`
- **Detalles del logotipo a integrar:**
  - **Libro abierto** (cubierta lima `#d7f36b`, páginas crema `#fff8e7`) + **estrella de 4 puntas** (`#d7f36b`) y destellos orbitales.
  - Se integra en el **badge superior o sello de marca** junto al nombre/etiqueta del canal, manteniendo el gradiente berenjena en los bordes para dar coherencia visual en todo el feed de YouTube/Reels/TikTok.

### 2.2 Otras Empresas / Clientes Externos
- Si el proyecto pertenece a otra empresa (por ejemplo `candidates` u otro cliente en `--canal <empresa>`):
  - Leer su archivo en `Agencia_Principal/contexts/brands/<empresa>/`.
  - Pasar `brandPalette={{ primary, secondary, accent, text }}` y el emblema o etiqueta corporativa correspondiente en `ThumbnailCover3D` / `ThumbnailCover2D`.

---

## 3. Implementación Técnica en `video-studio-3d`

Usar siempre `ThumbnailCover3D` de `shared-art-3d`:
```tsx
<ThumbnailCover3D
  aspectRatio="9:16"
  brand="un-dato-mas"
  badge="ARRUINANDO INFANCIAS"
  headline="EL SECRETO"
  highlight="DE NEMO"
>
  <StudioStage3D ...>
    {/* Escena 3D protagonista del video */}
  </StudioStage3D>
</ThumbnailCover3D>
```

---

## 4. Checklist de Aprobación Visual
1. ¿Se distingue inmediatamente de qué trata el video sin leer la descripción?
2. ¿Se reconocen los colores y algún detalle del logotipo de la marca/empresa?
3. ¿El rostro del personaje (Estilo Teo 3D) y el elemento clave tienen buen tamaño, iluminación y cero cortes?
4. ¿El titular tiene 3–5 palabras y alto contraste sin tapar caras?
