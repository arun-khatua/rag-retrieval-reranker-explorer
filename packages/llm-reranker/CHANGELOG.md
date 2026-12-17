# Changelog

All notable changes to `llm-reranker` are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the package uses [semantic versioning](https://semver.org).

## [Unreleased]

## [0.1.0] - 2026-12-17

First release.

### Added

- `rerank(query, documents, options)` scores each document from 0 to 100 with an LLM and returns them best first, as `{ index, document, score, rank }`.
- `createReranker(defaults)` reuses one configuration across calls.
- Groq by default (`openai/gpt-oss-20b`), and any OpenAI-compatible API through `baseURL`. `GROQ_API_KEY` is only read for Groq, never sent to other hosts.
- Documents can be strings, objects with `text` or `pageContent` (LangChain `Document`), or any shape with `getText`.
- Strict checking of the model's reply: every candidate must be scored exactly once with a number from 0 to 100.
- A typed `RerankError` with the codes `missing_api_key`, `provider_error` and `invalid_response`, keeping the original error as `cause`.
- Retries after network errors, HTTP 429 and 5xx responses, and malformed replies, honouring `Retry-After`.
- `topN`, `signal` (`AbortSignal`) and custom `fetch` options.
- Tolerates replies wrapped in a markdown code fence or preceded by a `<think>` reasoning block.
- ESM, CommonJS and TypeScript declarations. Runs on Node 18+ and other runtimes with a global `fetch`. No runtime dependencies.

[Unreleased]: https://github.com/jus-a-dev/rag-retrieval-reranker-explorer/compare/llm-reranker-v0.1.0...HEAD
[0.1.0]: https://github.com/jus-a-dev/rag-retrieval-reranker-explorer/releases/tag/llm-reranker-v0.1.0
