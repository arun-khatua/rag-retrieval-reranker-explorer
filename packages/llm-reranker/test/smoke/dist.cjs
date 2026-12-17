// Runs the built CommonJS bundle on older Node versions (CI runtime-compat job).
const assert = require('node:assert/strict');
const { rerank, RerankError } = require('../../dist/index.cjs');

const fetch = async () =>
  new Response(JSON.stringify({ choices: [{ message: { content: '{"rankings":[{"id":0,"score":20},{"id":1,"score":95}]}' } }] }), {
    headers: { 'content-type': 'application/json' },
  });

rerank('query', ['a', 'b'], { fetch, apiKey: 'test' }).then((results) => {
  assert.deepEqual(results.map((r) => r.document), ['b', 'a']);
  assert.equal(typeof RerankError, 'function');
  console.log(`CJS dist OK on Node ${process.version}`);
});
