// Genera docs/guia/guia.html a partir de guia.tpl incrustando el CSS, el JS y los
// logos de la skill docenteo-design (versión instalada más alta). Uso: node construir.mjs
import { readFileSync, writeFileSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { homedir } from 'node:os';
import { fileURLToPath } from 'node:url';

const aqui = dirname(fileURLToPath(import.meta.url));
const base = join(homedir(), '.claude/plugins/cache/docenteo-org-tools/docenteo-skills');
const cmp = (a, b) => a.split('.').map(Number).reduce((r, n, i) => r || n - (b.split('.').map(Number)[i] || 0), 0);
const version = readdirSync(base).filter(v => /^\d+(\.\d+)*$/.test(v)).sort(cmp).pop();
const marca = join(base, version, 'skills/docenteo-design/marca');

const b64 = f => 'data:image/png;base64,' + readFileSync(join(marca, 'assets/logos', f)).toString('base64');
const html = readFileSync(join(aqui, 'guia.tpl'), 'utf8')
  .replace('/*BRAND_CSS*/', () => readFileSync(join(marca, 'codigo/brand-datos.css'), 'utf8'))
  .replace('/*BRAND_JS*/', () => readFileSync(join(marca, 'codigo/brand-datos.js'), 'utf8'))
  .replaceAll('{{FAVICON}}', b64('docenteo-favicon.png'))
  .replaceAll('{{LOGO_NEG}}', b64('docenteo-logo-negativo.png'))
  .replaceAll('{{LOGO_POS}}', b64('docenteo-logo-positivo.png'));

writeFileSync(join(aqui, 'guia.html'), html, 'utf8');
console.log('OK guia.html con docenteo-skills ' + version);
