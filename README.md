# Self-Correcting RAG with LangGraph

A question-answering system built with LangGraph. It routes each question, retrieves documents, grades them, falls back to web search when needed, and checks its own answer before returning it (Adaptive + Corrective RAG).

## How it works

```
              ┌── route_question ──┐
              ▼                    ▼
          retrieve             websearch
              ▼                    │
       grade_documents             │
          │        │               │
   all relevant   some irrelevant  │
          │        └─► websearch ──┤
          ▼                        ▼
       generate ◄──────────────────┘
          │
   grade the generation
    ├─ not grounded   → generate again
    ├─ doesn't answer → websearch
    └─ good           → END
```

1. **Route**: an LLM picks the vector store or web search.
2. **Retrieve**: fetch chunks from a local Chroma index.
3. **Grade documents**: drop irrelevant chunks. If any are dropped, add a web search.
4. **Generate**: answer in at most 3 sentences from the documents.
5. **Grade the answer**: check it is grounded in the documents and answers the question. Retry or search the web if not.

## Stack
LangGraph, LangChain, Chroma, OpenAI (`gpt-6-luna` and OpenAI embeddings), Tavily, Unstructured, pytest, uv.

## Setup

Requires Python 3.13 or newer and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

Create a `.env` file with your keys:

```
OPENAI_API_KEY=...
TAVILY_API_KEY=...
```

## Run

```bash
uv run main.py
```

The first run builds the Chroma index in `.chroma/` from three Lilian Weng blog posts. This needs network access and uses OpenAI embeddings. Later runs reuse the index. To rebuild it, delete `.chroma/`.

Change the question in `main.py`.

## Tests

```bash
uv run pytest -s -v
```

The tests call the real LLM, so they need an API key, cost a little, and can vary between runs.

## Project layout

```
main.py                    entry point
ingestion.py               build and load the Chroma retriever
graph/
  graph.py                 graph wiring and routing logic
  state.py                 shared state (question, generation, web_search, documents)
  consts.py                node names
  nodes/                   retrieve, grade_documents, web_search, generate
  chains/                  router, retrieval/hallucination/answer graders, generation
  chains/tests/            pytest tests
LEARNING_LOG.md            notes on what I learned
```

## Known limits
- No retry cap on the generate loops. LangGraph stops them at its default `recursion_limit` of 25.
- Only the retrieval grader and the generation chain have tests.
