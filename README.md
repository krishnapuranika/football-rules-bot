# Football house-rules bot (ADK + Vertex AI RAG Engine)

A grounded Q&A agent that answers football-rules questions for a league whose
rules **deviate** from the standard Laws of the Game. The deviations live in a
document; the agent retrieves them at query time (RAG) and is instructed so that
**the document overrides the model's built-in knowledge whenever they conflict** —
while falling back to standard football when the document is silent.

Built with Google's Agent Development Kit (ADK), Vertex AI RAG Engine for
retrieval, and Gemini for reasoning. The same agent package deploys to Vertex AI
Agent Engine unchanged.

## Project layout

```
football-rules-bot/
├── data/house_rules.md          # the deviations doc (your source of truth)
├── setup_corpus.py              # one-time: create corpus + upload the doc
├── football_rules_agent/
│   ├── __init__.py
│   ├── agent.py                 # root_agent: RAG tool + the doc-wins logic
│   └── prompt.py                # the system instruction (precedence + fallback)
├── requirements.txt
└── .env.example
```

## Prerequisites

- A Google Cloud project with billing enabled.
- `gcloud` CLI installed and authenticated.
- Python 3.10+.

## Setup

1. Enable the API and authenticate:

   ```bash
   gcloud services enable aiplatform.googleapis.com
   gcloud auth application-default login
   ```

2. Install dependencies (a virtualenv is recommended):

   ```bash
   pip install -r requirements.txt
   OR
   python3 -m pip install -r requirements.txt
   ```

3. Create your env file and fill in your project id:

   ```bash
   cp .env.example .env
   # edit .env -> GOOGLE_CLOUD_PROJECT=...
   ```

4. Build the knowledge base (creates the corpus, uploads `house_rules.md`):

   ```bash
   python setup_corpus.py
   ```

   Copy the `RAG_CORPUS=...` line it prints into your `.env`.

## Run it

Interactive in the terminal:

```bash
adk run football_rules_agent
```

Or the local web UI:

```bash
adk web
```

## Try these questions (they exercise the design)

These contrast the league's deviations against standard football, so you can see
the "doc wins" behaviour and the fallback both working:

- "Is there offside in our league?" → should use **Rule 3** (no offside) and note
  it differs from standard football.
- "How long is a match?" → **Rule 2** (two 25-minute halves).
- "Can the keeper pick up a back-pass?" → **Rule 6** (yes here; opposite of the
  standard rule).
- "How many subs can we make?" → **Rule 4** (unlimited, rolling).
- "What size is the goal?" → not in the doc → should fall back to the **standard**
  rule and say the house rules don't cover it (and must NOT invent a deviation).
- "What's the capital of France?" → out of scope → polite redirect.

## How the design works (the parts that matter)

- **Doc-wins precedence + fallback** live in `football_rules_agent/prompt.py`.
  The agent always retrieves first; if a house rule is found it follows it
  exactly even against standard football; if nothing relevant comes back it
  answers from standard knowledge and says so — and never fabricates a rule.
- **Hallucination guard:** `vector_distance_threshold` in `agent.py` filters weak
  matches so an unrelated chunk isn't treated as a deviation. Tune it: lower =
  stricter.
- **Chunking:** `house_rules.md` is written one rule per section so chunks stay
  atomic and each carries its rule number for citation. For larger docs, stage in
  GCS and use `rag.import_files(..., transformation_config=...)` for explicit
  chunk control.
- **Updating rules:** edit `data/house_rules.md` and re-run `python
  setup_corpus.py`. No retraining — the corpus is the single source of truth.

## Cost note

Vertex AI RAG Engine bills across ingestion, embedding, vector storage
(RagManagedDb, Spanner-backed), and retrieval; Gemini bills per token. The
managed DB has a low-cost Basic tier suitable for a sample like this. New
accounts get $300 in free credits. Delete the corpus when finished to stop
storage charges.

## Deploy to Agent Engine (optional)

The agent package is deployment-ready. With ADK:

```bash
adk deploy agent_engine football_rules_agent
```

This packages the agent, deploys it to a managed Agent Engine runtime, and gives
you a query endpoint your application can call.
