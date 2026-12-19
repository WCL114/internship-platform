const fs = require('node:fs/promises');
const path = require('node:path');
const { instance } = require('@viz-js/viz');
const sharp = require('sharp');

async function main() {
  const source = path.join(__dirname, 'domain_dot');
  const dest = path.join(__dirname, 'domain_png');
  await fs.mkdir(dest, { recursive: true });
  const graphviz = await instance();
  const entries = (await fs.readdir(source)).filter((name) => name.endsWith('.dot')).sort();
  if (entries.length !== 8) throw new Error(`Expected eight diagrams, found ${entries.length}`);
  for (const entry of entries) {
    const dot = await fs.readFile(path.join(source, entry), 'utf8');
    const base = path.parse(entry).name;
    const result = graphviz.render(dot, { format: 'svg', engine: 'dot' });
    if (result.status !== 'success') throw new Error(JSON.stringify(result.errors));
    if (result.errors.length) console.error(entry, result.errors);
    await fs.writeFile(path.join(dest, `${base}.svg`), result.output, 'utf8');
    const png = await sharp(Buffer.from(result.output), { density: 250 })
      .flatten({ background: '#ffffff' })
      .png()
      .toFile(path.join(dest, `${base}.png`));
    console.log(`${base} ${png.width} x ${png.height}`);
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
