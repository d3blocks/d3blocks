"""Blocks with the bundled icons only: a question-answering assistant (RAG).

Shows a top-to-bottom layout, trust boundaries and two flows in one step list.
Run: python examples/architecture_rag.py [output.html]
"""

import sys

from d3blocks.architecture.blocks import (
    ML,
    Browser,
    Cache,
    Cluster,
    Database,
    Diagram,
    Edge,
    External,
    File,
    Gateway,
    Identity,
    Monitoring,
    Queue,
    Search,
    SecurityZone,
    Service,
    System,
    Worker,
)

output = {"filepath": sys.argv[1], "show": False} if len(sys.argv) > 1 else {}

with Diagram(
    "Document assistant",
    subtitle="Retrieval-augmented generation",
    direction="TB",
    support=None,
    **output,
):
    chat = Browser("Chat", tech="React")
    with SecurityZone("Trust boundary"):
        gateway = Gateway("API gateway", tech="Rate limits")
        identity = Identity("Sign-in", tech="OIDC")
        with Cluster("Assistant") as assistant:
            agent = Service("Orchestrator", tech="FastAPI")
            retriever = Search("Retriever", tech="Hybrid search")
            history = Cache("Chat history", tech="Redis")
        with System("Ingestion"):
            documents = File("Documents", tech="PDF, HTML")
            queue = Queue("Ingest queue")
            embedder = Worker("Chunk and embed", tech="Python")
        vectors = Database("Vector store", tech="pgvector")
        traces = Monitoring("Tracing", tech="OpenTelemetry")
    llm = External("LLM provider", tech="Hosted model")
    embeddings = ML("Embedding model")

    chat >> Edge("Question", protocol="HTTPS", step=1) >> gateway >> agent
    gateway >> Edge("Verify token", kind="security") >> identity
    agent >> Edge("Load context", kind="data", step=2) >> history
    (
        agent
        >> Edge("Find passages", step=3)
        >> retriever
        >> Edge("Top 8", kind="data", step=4)
        >> vectors
    )
    agent >> Edge("Prompt + passages", protocol="HTTPS", step=5) >> llm
    documents >> Edge(kind="async") >> queue >> Edge(kind="async") >> embedder
    embedder >> Edge("Embed") >> embeddings
    embedder >> Edge("Upsert", kind="data") >> vectors
    assistant >> Edge("Spans", kind="operations") >> traces
