from typing import TypedDict, Annotated, Any
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class ChatState(TypedDict):
    """State definition for information retrieval workflow"""
    messages: Annotated[list[BaseMessage], add_messages]
    user_id: str
    query: str
    expanded_query: str
    keywords: list[str]
    is_vague: bool
    file_ids: list[str]
    retrieved_chunks: list[Any]
    reranked_chunks: list[Any]
    top_k_chunks: list[Any]
    answer: str
    error: str | None