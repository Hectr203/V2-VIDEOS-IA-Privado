# Puerta común de calidad audiovisual

Esta puerta se aplica a los Modos 2 y 3 en 2D, 3D e híbrido. Complementa el estándar del estudio y la identidad de la marca activa; no los reemplaza. Si una regla específica de marca es más estricta, se conserva la más estricta.

## Antes de producir

- **Formato y duración:** seguir A2 y A5. Para piezas cortas, usar 45–75 s como objetivo y no superar 90 s sin una razón editorial. Si el usuario pidió formato largo, conservar su duración y estructurarlo por actos; no aplicar el límite de Shorts.
- **Hechos y fuentes:** cada afirmación factual del guion debe vincularse a una fuente identificable en `fuentes-<slug>.md`, con título, autor/editor, fecha de consulta y URL exacta. Priorizar fuentes primarias. En Modo 3, contrastar los hechos centrales con dos fuentes independientes. Si una afirmación no se confirma, omitirla o presentarla explícitamente como incertidumbre; declarar la ficción en `editorialNotes`.
- **IP-Safe:** los personajes, diseños, vestuario, logos, voces imitadas y elementos distintivos de una obra ajena no se recrean. Si el tema trata una franquicia, narrar con metáforas, objetos y personajes originales que no reproduzcan sus diseños; el tema histórico se puede nombrar sin convertir la pieza en una recreación de sus personajes.
- **Guion:** pasar `evaluar_guion.py` con `>= 80/100`. Mantener cada escena entre 6–10 s como punto de partida y dividirla si contiene más de una idea visual principal.

## Dirección visual y empaquetado

- Diseñar cada escena para su formato y sus zonas seguras. Variar escala, ángulo, profundidad y acción; cada 2–3 s debe cambiar el encuadre o la acción visual, y ningún plano puede quedar inmóvil más de 3 s.
- No usar encabezados de fase, números de escena, contadores ni rótulos de capítulo que parezcan una presentación. Solo se permite progreso discreto abajo y texto integrado al mundo narrativo (por ejemplo, una fecha en un calendario de escena).
- El CTA no debe interrumpir la resolución de la historia con un botón falso de seguir. Usar una pregunta pertinente cuando la narrativa la habilite y dejar la invitación a seguir para el cierre de marca.
- Crear miniatura propia para cada formato pedido: una idea visual dominante, protagonista/objeto reconocible, titular de 3–5 palabras y contraste legible a tamaño de teléfono. Mantener texto y elementos clave dentro de zonas seguras y sin choques entre sí. Comparar tres titulares antes de elegir.

## Cierre y entrega: PASS / BLOCK

Revisar cada punto con evidencia. Si alguno falla, marcar **BLOCK**, corregir y repetir la revisión afectada antes de entregar.

1. **Editorial:** identidad y tono de la marca activos; duración acorde a A5; guion con puntaje verde; fuentes y afirmaciones trazables; activos IP-Safe.
2. **Imagen:** generar `render.mjs --stills`; inspeccionar el `contact-sheet` y los stills de todas las escenas. Confirmar encuadres variados, texto legible, zonas seguras, ausencia de solapes, encabezados tipo presentación y recursos protegidos. Inspeccionar también cada miniatura a tamaño completo y reducido.
3. **Archivo final:** comprobar con `ffprobe` resolución, fps, duración y existencia de audio. Confirmar `renders/qa_audio.json` en EBU R128 PASS (`-18` a `-19 LUFS`, True Peak `< -1.0 dBFS`) y que las miniaturas solicitadas estén en `renders/`.
4. **Memoria:** registrar en el contexto aislado de la marca los aprendizajes reutilizables y las métricas reales disponibles; separar resultados observados de hipótesis visuales.

No marcar PASS por haber ejecutado un comando: la inspección visual y la evidencia de las mediciones forman parte de la puerta.
