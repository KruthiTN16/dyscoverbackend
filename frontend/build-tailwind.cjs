/**
 * build-tailwind.cjs
 * Compiles src/index.css -> src/tailwind-output.css using PostCSS + @tailwindcss/postcss + autoprefixer
 * Run: node build-tailwind.cjs
 */
const fs = require('fs');
const path = require('path');
const postcss = require('postcss');

async function run() {
  try {
    const tailwindPostcss = require('@tailwindcss/postcss');
    const autoprefixer = require('autoprefixer');

    const inFile = path.resolve(__dirname, 'src/index.css');
    const outFile = path.resolve(__dirname, 'src/tailwind-output.css');

    if (!fs.existsSync(inFile)) {
      console.error('ERROR: src/index.css not found. Create it with the Tailwind directives first.');
      process.exit(1);
    }

    const input = fs.readFileSync(inFile, 'utf8');

    const result = await postcss([tailwindPostcss, autoprefixer]).process(input, {
      from: inFile,
      to: outFile,
      map: false,
    });

    fs.writeFileSync(outFile, result.css, 'utf8');
    console.log('WROTE', outFile);
  } catch (err) {
    console.error('Build failed:', err && (err.stack || err.message) ? (err.stack || err.message) : err);
    process.exit(1);
  }
}

run();
