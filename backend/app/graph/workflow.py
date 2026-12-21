from langgraph.graph import END, START, StateGraph

from app.graph.nodes import make_generate_node, make_retrieve_node
from app.graph.state import RAGState
from app.retrieval.hybrid import HybridRetriever


def build_graph(retriever: HybridRetriever, checkpointer):
    builder = StateGraph(RAGState)

    builder.add_node("retrieve", make_retrieve_node(retriever))
    builder.add_node("generate", make_generate_node())

    builder.add_edge(START, "retrieve")
    builder.add_edge("retrieve", "generate")
    builder.add_edge("generate", END)

    return builder.compile(checkpointer=checkpointer)
