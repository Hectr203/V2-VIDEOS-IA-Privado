# Biblioteca SVG de iconos y logotipos

Las colecciones pesadas ya no se versionan dentro del repositorio. Instálalas
desde npm:

```bash
npm install
npm run assets:check
```

Paquetes disponibles:

- `@fortawesome/free-solid-svg-icons`: iconos sólidos Font Awesome.
- `@fortawesome/free-regular-svg-icons`: iconos regulares Font Awesome.
- `@fortawesome/free-brands-svg-icons`: marcas Font Awesome.
- `simple-icons`: marcas y tecnologías compatibles con `node_modules`.

Las licencias quedan adjuntas a cada paquete npm. Conserva la identidad visual
y las proporciones de los logotipos; no representes marcas como contenido
afiliado o endosado sin autorización.

Ejemplo React/Remotion:

```tsx
import {faHouse} from "@fortawesome/free-solid-svg-icons";
import {siGithub} from "simple-icons";
import {FontAwesomeIcon, SimpleIcon} from "./IconLibrary";

<FontAwesomeIcon icon={faHouse} size={48} color="#2563eb" />
<SimpleIcon icon={siGithub} size={48} />
```
