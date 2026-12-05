import fs from "node:fs";
import path from "node:path";

const required = [
  "node_modules/@fortawesome/fontawesome-svg-core",
  "node_modules/@fortawesome/free-solid-svg-icons",
  "node_modules/@fortawesome/free-brands-svg-icons",
  "node_modules/@fortawesome/free-regular-svg-icons",
  "node_modules/simple-icons",
];

const missing = required
  .filter((relativePath) => !fs.existsSync(path.resolve(relativePath)))
  .map((relativePath) => relativePath.replace(/^node_modules\//, ""));

if (missing.length > 0) {
  console.error(`Iconos npm faltantes: ${missing.join(", ")}`);
  console.error("Ejecuta: npm install");
  process.exit(1);
}

console.log("OK: librerías de iconos disponibles desde node_modules.");
