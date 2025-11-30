/**
 * build-tailwind.js
 * Run with: node build-tailwind.js
 *
 * It compiles src/index.css -> src/tailwind-output.css using PostCSS + Tailwind + Autoprefixer
 */
const fs = require('fs');
const path = require('path');
const postcss = require('postcss');

async function run() {
  try {
    const tailwind = require('tailwindcss');
    const autoprefixer = require('autoprefixer');

    const inFile = path.resolve(__dirname, 'src/index.css');
    const outFile = path.resolve(__dirname, 'src/tailwind-output.css');

    if (!fs.existsSync(inFile)) {
      console.error('ERROR: src/index.css not found. Create it with the Tailwind directives first.');
      process.exit(1);
    }

    const input = fs.readFileSync(inFile, 'utf8');

    const result = await postcss([tailwind(), autoprefixer()]).process(input, {
      from: inFile,
      to: outFile,
      map: false,
    });

    fs.writeFileSync(outFile, result.css, 'utf8');
    console.log('WROTE', outFile);
  } catch (err) {
    console.error('Build failed:', err && err.stack ? err.stack : err);
    process.exit(1);
  }
}

run();
