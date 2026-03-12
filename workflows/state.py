from typing import TypedDict, Annotated
from langchain.schema import Document
import operator


class DocState(TypedDict):
    """State definition for document ingestion workflow"""
    user_id: str
    file_id: str
    filename: str
    file_path: str
    documents: list[Document]
    keywords: list[str]
    chunks: Annotated[list[Document], operator.add]
    vectors: Annotated[list[list[float]], operator.add]
    ingestion_status: Annotated[list[str], operator.add]
    error: str | None