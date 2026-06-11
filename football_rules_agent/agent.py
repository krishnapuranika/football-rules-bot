"""Football-rules agent (Google ADK + Vertex AI RAG Engine).

Exposes `root_agent`, which the ADK CLI (`adk run` / `adk web`) discovers.
"""

import os

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.tools.retrieval.vertex_ai_rag_retrieval import VertexAiRagRetrieval
from vertexai.preview import rag

from .prompt import SYSTEM_INSTRUCTION

load_dotenv()

# Full corpus resource name, e.g.
# projects/<project>/locations/us-central1/ragCorpora/<id>
# Produced by setup_corpus.py and pasted into .env as RAG_CORPUS.
RAG_CORPUS = os.environ["RAG_CORPUS"]

# The retrieval tool. Tuning knobs that matter for a deviations bot:
#   similarity_top_k        -> how many rule chunks to pull back (keep small;
#                              the doc is small and atomic).
#   vector_distance_threshold -> stricter (lower) = fewer weak matches slip
#                              through, which reduces the risk of the model
#                              treating an unrelated chunk as a "deviation".
rules_retrieval = VertexAiRagRetrieval(
    name="retrieve_house_rules",
    description=(
        "Search the Riverside Sunday League house-rules document for any rule "
        "relevant to the user's question. Call this for EVERY football-rules "
        "question to check whether a local rule overrides the standard Laws of "
        "the Game."
    ),
    rag_resources=[rag.RagResource(rag_corpus=RAG_CORPUS)],
    similarity_top_k=5,
    vector_distance_threshold=0.5,
)

root_agent = Agent(
    model=os.environ.get("MODEL", "gemini-2.5-flash"),
    name="football_rules_agent",
    instruction=SYSTEM_INSTRUCTION,
    tools=[rules_retrieval],
)
