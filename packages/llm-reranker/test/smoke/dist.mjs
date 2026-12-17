// Runs the built ESM bundle on older Node versions (CI runtime-compat job).
import assert from 'node:assert/strict';
import { rerank, RerankError } from '../../dist/index.js';

const fetch = async () =>
  new Response(JSON.stringify({ choices: [{ message: { content: '{"rankings":[{"id":0,"score":20},{"id":1,"score":95}]}' } }] }), {
    headers: { 'content-type': 'application/json' },
  });

const results = await rerank('query', ['a', 'b'], { fetch, apiKey: 'test' });
assert.deepEqual(results.map((r) => r.document), ['b', 'a']);
assert.equal(typeof RerankError, 'function');
console.log(`ESM dist OK on Node ${process.version}`);
