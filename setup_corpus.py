"""One-time setup: create (or reuse) the RAG corpus and upload the rules doc.

Run once before starting the agent:

    python setup_corpus.py

It prints the corpus resource name — paste that into .env as RAG_CORPUS.
Re-running it reuses the existing corpus and re-uploads the document, which is
exactly the "edit the doc, re-ingest, no retraining" update path.
"""

import os

from dotenv import load_dotenv
import vertexai
from vertexai.preview import rag

load_dotenv()

PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
DISPLAY_NAME = "football-house-rules"
DOC_PATH = os.path.join(os.path.dirname(__file__), "data", "house_rules.md")

vertexai.init(project=PROJECT, location=LOCATION)


def get_or_create_corpus():
    for corpus in rag.list_corpora():
        if corpus.display_name == DISPLAY_NAME:
            print(f"Reusing existing corpus: {corpus.name}")
            return corpus

    embedding_model_config = rag.RagEmbeddingModelConfig(
        vertex_prediction_endpoint=rag.VertexPredictionEndpoint(
            publisher_model="publishers/google/models/text-embedding-005"
        )
    )
    corpus = rag.create_corpus(
        display_name=DISPLAY_NAME,
        description="Riverside Sunday League deviations from the Laws of the Game",
        backend_config=rag.RagVectorDbConfig(
            rag_embedding_model_config=embedding_model_config
        ),
    )
    print(f"Created corpus: {corpus.name}")
    return corpus


def main():
    corpus = get_or_create_corpus()

    # upload_file ingests a single local file directly (no GCS bucket needed).
    # For precise one-chunk-per-rule control on larger docs, stage the file in
    # GCS and use rag.import_files(..., transformation_config=...) instead.
    rag.upload_file(
        corpus_name=corpus.name,
        path=DOC_PATH,
        display_name="house_rules.md",
        description="Riverside Sunday League house rules (deviations).",
    )
    print("Uploaded house_rules.md\n")
    print("Add this line to your .env:")
    print(f"RAG_CORPUS={corpus.name}")


if __name__ == "__main__":
    main()
