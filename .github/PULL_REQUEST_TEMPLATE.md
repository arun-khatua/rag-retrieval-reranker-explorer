## What and why

<!-- What does this change, and why is it needed? Link the issue it resolves, for example: Fixes #123 -->

## How I tested it

<!-- Commands you ran, cases you tried. For UI changes, add before/after screenshots with any keys hidden. -->

## Checklist

- [ ] I ran the checks for every part I changed (see [CONTRIBUTING.md](https://github.com/jus-a-dev/rag-retrieval-reranker-explorer/blob/main/CONTRIBUTING.md#checks-to-run-before-opening-a-pull-request)).
- [ ] I added or updated tests for any change in behaviour.
- [ ] I updated the docs. For `llm-reranker` API changes, that means the package README and the "Unreleased" section of its CHANGELOG.
- [ ] If I changed how reranking prompts or validates, I kept `backend/retrieval/services.py` and `packages/llm-reranker/src/rerank.ts` in sync, or I explain the difference above.
- [ ] The diff, screenshots and logs contain no API keys, tokens or `.env` contents.
