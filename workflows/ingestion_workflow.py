from langgraph.graph import StateGraph, END
from workflows.state import DocState
from nodes.document_loading import document_loading_node
from nodes.keyword_extraction import keyword_extraction_node
from nodes.nebula_insert import nebula_insert_node
from nodes.chunking import chunking_node
from nodes.vector_embed_db_write import vector_embed_and_db_write_node


def create_ingestion_workflow():
    """
    Create the document ingestion workflow using LangGraph
    
    Workflow:
    1. DocumentLoading (loads PDF and adds file_id to metadata)
       ├─> 2. KeywordExtraction (extracts keywords in parallel)
       └─> 3. NebulaInsert (creates graph relationships in parallel)
    4. Chunking (waits for both KeywordExtraction and NebulaInsert)
    5. VectorEmbAndDBWrite (generates embeddings and stores in Weaviate)
    """
    
    # Create the state graph
    workflow = StateGraph(DocState)
    
    # Add nodes
    workflow.add_node("document_loading", document_loading_node)
    workflow.add_node("keyword_extraction", keyword_extraction_node)
    workflow.add_node("nebula_insert", nebula_insert_node)
    workflow.add_node("chunking", chunking_node)
    workflow.add_node("vector_embed_db_write", vector_embed_and_db_write_node)
    
    # Set entry point
    workflow.set_entry_point("document_loading")
    
    # Add edges for parallel processing after document_loading
    workflow.add_edge("document_loading", "keyword_extraction")
    workflow.add_edge("document_loading", "nebula_insert")
    
    # Both parallel nodes feed into chunking
    workflow.add_edge("keyword_extraction", "chunking")
    workflow.add_edge("nebula_insert", "chunking")
    
    # Chunking leads to vector embedding and DB write
    workflow.add_edge("chunking", "vector_embed_db_write")
    
    # End after vector embedding
    workflow.add_edge("vector_embed_db_write", END)
    
    # Compile the workflow
    app = workflow.compile()
    
    return app


def run_ingestion_workflow(user_id: str, file_id: str, filename: str, file_path: str):
    """
    Run the document ingestion workflow
    
    Args:
        user_id: ID of the user uploading the document
        file_id: Unique ID for the file
        filename: Name of the file
        file_path: Path to the uploaded PDF file
        
    Returns:
        Final state after workflow completion
    """
    # Create workflow
    app = create_ingestion_workflow()
    
    # Initialize state
    initial_state = {
        "user_id": user_id,
        "file_id": file_id,
        "filename": filename,
        "file_path": file_path,
        "documents": [],
        "keywords": [],
        "chunks": [],
        "vectors": [],
        "ingestion_status": "Starting ingestion...",
        "error": None
    }
    
    # Run workflow
    print(f"Starting ingestion workflow for file: {filename}")
    final_state = app.invoke(initial_state)
    
    return final_state


# For streaming status updates (used by Streamlit)
def stream_ingestion_workflow(user_id: str, file_id: str, filename: str, file_path: str):
    """
    Run the document ingestion workflow and stream status updates
    
    Args:
        user_id: ID of the user uploading the document
        file_id: Unique ID for the file
        filename: Name of the file
        file_path: Path to the uploaded PDF file
        
    Yields:
        State updates during workflow execution
    """
    # Create workflow
    app = create_ingestion_workflow()
    
    # Initialize state
    initial_state = {
        "user_id": user_id,
        "file_id": file_id,
        "filename": filename,
        "file_path": file_path,
        "documents": [],
        "keywords": [],
        "chunks": [],
        "vectors": [],
        "ingestion_status": ["Starting ingestion..."],
        "error": None
    }
    
    # Stream workflow execution
    print(f"Starting ingestion workflow for file: {filename}")
    for state in app.stream(initial_state):
        yield state