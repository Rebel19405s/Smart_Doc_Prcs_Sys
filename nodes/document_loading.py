from langchain_community.document_loaders import PyPDFLoader
from langchain.schema import Document
from workflows.state import DocState
import os
from langsmith import traceable

@traceable
def document_loading_node(state: DocState) -> DocState:
    """
    Node 1: Load PDF document and add file_id to metadata
    
    Args:
        state: Current workflow state containing file_path and file_id
        
    Returns:
        Updated state with loaded documents
    """
    try:
        print(f"Loading document from: {state['file_path']}")
        # state['ingestion_status'] = "Loading document..."
        
        # Check if file exists
        if not os.path.exists(state['file_path']):
            raise FileNotFoundError(f"File not found: {state['file_path']}")
        
        # Load PDF using LangChain's PyPDFLoader
        loader = PyPDFLoader(state['file_path'])
        documents = loader.load()
        
        print(f"Loaded {len(documents)} pages from PDF")
        
        # Add file_id to metadata of each document
        for doc in documents:
            if doc.metadata is None:
                doc.metadata = {}
            doc.metadata['file_id'] = state['file_id']
            doc.metadata['filename'] = state['filename']
        
        # Update state
        # state['documents'] = documents
        # state['ingestion_status'] = f"Document loaded: {len(documents)} pages"
        state['error'] = None
        
        print(f"Successfully loaded {len(documents)} documents")
        return {"documents" : documents , 'ingestion_status' : [f"Document loaded: {len(documents)} pages"], "error": None}
        
    except Exception as e:
        print(f"Error in document_loading_node: {e}")
        return {
            "documents": [],
            "ingestion_status": [f"Error loading document: {str(e)}"],
            "error": str(e)
        }