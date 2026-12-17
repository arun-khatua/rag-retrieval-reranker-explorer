# llm-reranker

Rerank RAG retrieval results with an LLM. Pass a query and the candidate chunks your vector search returned. An LLM scores each chunk from 0 to 100 against the full query, and you get the chunks back best first.

- **Zero dependencies.** It uses the global `fetch`, so it runs on Node 18+, Bun, Deno and edge runtimes.
- **Groq by default.** Fast, cheap inference with `openai/gpt-oss-20b`, Groq's recommended small model.
- **Any OpenAI-compatible API.** Point `baseURL` at OpenAI, OpenRouter, Together or a local Ollama.
- **Strict output checking.** Every candidate must be scored exactly once, or the call fails with a typed error instead of returning a silently wrong order.
- **ESM, CommonJS and TypeScript types included.**

## Why rerank?

Embedding similarity finds chunks that *sound* like the query. That can rank a near-miss first. Take the query *"What is the monthly running cost of my old petrol car in India?"*. Cosine similarity ranks a chunk about a **motorcycle's** monthly petrol cost above the chunk about the user's **2012 Alto car**, because they share words like *monthly*, *petrol* and *cost*. An LLM reranker reads each candidate against the whole question and moves the Alto chunk to the top.

[RAG Retrieval Reranker Explorer](https://github.com/jus-a-dev/rag-retrieval-reranker-explorer) shows this side by side.

## Install

```bash
npm install llm-reranker
```

Get a free API key at [console.groq.com](https://console.groq.com/keys), then set it:

```bash
export GROQ_API_KEY=gsk_...
```

## Quick start

```ts
import { rerank } from 'llm-reranker';

const query = 'What is the monthly running cost of my old petrol car in India?';
const chunks = [
  'My Royal Enfield motorcycle gives 35 km/l, so my monthly petrol and service cost in India is around ₹2,500.',
  'My 2012 Maruti Suzuki Alto petrol car costs around ₹7,000 per month in India for fuel, servicing and insurance.',
  'Petrol prices in Indian cities change daily due to crude rates and local VAT.',
];

const results = await rerank(query, chunks, { topN: 2 });
// Exact scores vary by model; the order is what matters.
// [
//   { index: 1, document: 'My 2012 Maruti Suzuki Alto…', score: 95, rank: 1 },
//   { index: 0, document: 'My Royal Enfield motorcycle…', score: 40, rank: 2 },
// ]
```

Each result has the following fields:

| Field | Meaning |
| --- | --- |
| `index` | Position of the document in the array you passed in. |
| `document` | The document you passed in, unchanged (string or object). |
| `score` | Relevance from 0 to 100, as judged by the model. |
| `rank` | Position after reranking, starting at 1. |

Equal scores keep their input order, so your first-stage ranking breaks ties.

CommonJS works too: `const { rerank } = require('llm-reranker');`

## Options

| Option | Default | Description |
| --- | --- | --- |
| `apiKey` | `process.env.GROQ_API_KEY` | API key. The environment variable is only read when `baseURL` is Groq. |
| `model` | `'openai/gpt-oss-20b'` | Chat model that scores the candidates. |
| `baseURL` | `'https://api.groq.com/openai/v1'` | Any OpenAI-compatible API. |
| `topN` | all | Return only the best `topN` results. |
| `getText` | see below | `(document, index) => string`: which text to send for each document. |
| `maxRetries` | `1` | Retries after a network error, an HTTP 429 or 5xx, or a malformed model reply. |
| `signal` | none | An `AbortSignal` that cancels the request. |
| `fetch` | `globalThis.fetch` | A custom `fetch` implementation. |

## Documents that are objects

Strings are sent as-is. For objects, the reranker reads a `text` field, then a `pageContent` field. That means LangChain `Document`s work without extra setup, and you get your original objects back:

```ts
import { rerank } from 'llm-reranker';

const docs = await vectorStore.similaritySearch(query, 20); // LangChain Documents
const best = await rerank(query, docs, { topN: 5 });
const context = best.map((r) => r.document.pageContent).join('\n\n');
```

For any other shape, pass `getText`:

```ts
const results = await rerank(query, rows, { getText: (row) => `${row.title}\n${row.body}` });
```

## Reuse a configuration

```ts
import { createReranker } from 'llm-reranker';

const reranker = createReranker({ model: 'openai/gpt-oss-120b', topN: 5 });
const results = await reranker.rerank(query, chunks);
```

## Other providers

Any API that implements OpenAI's `/chat/completions` with `response_format: { type: 'json_object' }` works:

```ts
// OpenAI
await rerank(query, chunks, {
  baseURL: 'https://api.openai.com/v1',
  apiKey: process.env.OPENAI_API_KEY,
  model: 'gpt-4o-mini',
});

// Local Ollama (no key needed)
await rerank(query, chunks, { baseURL: 'http://localhost:11434/v1', model: 'llama3.1' });
```

`GROQ_API_KEY` is never sent to a non-Groq `baseURL`. Pass `apiKey` explicitly for other providers.

## Errors

Failures throw a `RerankError` with a `code`:

| `code` | When |
| --- | --- |
| `missing_api_key` | No `apiKey` was passed and `GROQ_API_KEY` is not set. |
| `provider_error` | Network failure or a non-2xx response. `error.status` holds the HTTP status, and `error.cause` holds the response body. |
| `invalid_response` | The model's reply was not JSON, or did not score every candidate exactly once from 0 to 100. |

```ts
import { rerank, RerankError } from 'llm-reranker';

try {
  return await rerank(query, chunks);
} catch (error) {
  if (error instanceof RerankError) {
    console.warn(`Reranking failed (${error.code}); falling back to vector order.`);
    return chunks.map((document, index) => ({ index, document, score: 0, rank: index + 1 }));
  }
  throw error;
}
```

Invalid arguments, such as a blank query, `topN: 0` or a document with no readable text, throw a `TypeError` before any request is made.

## Limits and tips

- **Rerank candidates, not a corpus.** All documents go into a single prompt, so pass your first-stage top-k (10–50 chunks is typical) and keep each chunk to a few hundred words. A larger model such as `openai/gpt-oss-120b` gives more reliable scores on long or subtle candidates.
- **Scores are judgments, not probabilities.** Compare them within one call. Don't use them as fixed thresholds across queries.
- **Chunk text goes into the prompt.** A document that contains instructions can try to steer the model. Treat the ranking as a relevance signal, not a security boundary.

## License

MIT
