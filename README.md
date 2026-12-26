# Knowledge Assistant

[Explore the system design library](https://knowledge-assistant-1215harsha.vercel.app/)

Compare **horizontal vs vertical scaling**, open each numbered source and select **Show trade-offs**. The follow-up uses the topics from the previous question. Search the sidebar to explore all 14 notes.

## How the live app works

- The browser sends a question and the current source titles to a Node.js function. Recent questions stay on the device.
- The function scores matches using inverse document frequency, title weighting and explicit topic matches. It returns up to three sources.
- Each note includes a definition, a practical example and a trade-off. The app selects passages according to the question and provides an explicit fallback when it finds no supporting evidence.

## Run and evaluate

Deploy `live/` as a Vercel project with `public/` as the output directory. Run `node live/check.mjs` with Node.js 24 from the repository root to exercise the 15 supplied questions and a comparison follow-up.

## Python backend

The repository also contains a separate FastAPI pipeline for sentence embeddings, FAISS retrieval and OpenRouter generation. Its configuration and tests are described in [Backend setup](BACKEND.md). The public site uses the extractive Node.js service.
