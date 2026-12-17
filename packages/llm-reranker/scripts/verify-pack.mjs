// Fails the publish if the npm tarball would contain anything besides the expected files.
// Guards against secrets (.env, .npmrc, keys) or source files slipping into a release.
import { execFileSync } from 'node:child_process';

const ALLOWED = new Set([
  'LICENSE',
  'README.md',
  'package.json',
  'dist/index.js',
  'dist/index.cjs',
  'dist/index.d.ts',
  'dist/index.d.cts',
]);

const [pack] = JSON.parse(execFileSync('npm', ['pack', '--dry-run', '--json'], { encoding: 'utf8' }));
const files = pack.files.map((file) => file.path);
const unexpected = files.filter((file) => !ALLOWED.has(file));
const missing = [...ALLOWED].filter((file) => !files.includes(file));

if (unexpected.length || missing.length) {
  if (unexpected.length) console.error(`Unexpected files in the npm package: ${unexpected.join(', ')}`);
  if (missing.length) console.error(`Missing files (run the build first?): ${missing.join(', ')}`);
  process.exit(1);
}
console.log(`Package contents verified: ${files.length} files.`);
