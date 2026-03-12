from langchain.text_splitter import RecursiveCharacterTextSplitter
from workflows.state import DocState
from config.settings import CHUNK_SIZE, CHUNK_OVERLAP
from langsmith import traceable

@traceable
def chunking_node(state: DocState) -> DocState:
    """
    Node 4: Split documents into chunks
    
    Args:
        state: Current workflow state containing documents
        
    Returns:
        Updated state with document chunks
    """
    try:
        print("Chunking documents...")
        
        if not state.get('documents'):
            raise ValueError("No documents found in state")
        
        # Initialize text splitter
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
        
        # Split all documents into chunks
        chunks = text_splitter.split_documents(state['documents'])
        
        # Add chunk index to metadata (not needed marked for review)
        for i, chunk in enumerate(chunks):
            if chunk.metadata is None:
                chunk.metadata = {}
            chunk.metadata['chunk_index'] = i
        
        # Update state
        print(f"Created {len(chunks)} chunks from {len(state['documents'])} documents")
        return {
            "chunks": chunks,
            "ingestion_status": [f"Documents chunked: {len(chunks)} chunks created"]
        }

        
    except Exception as e:
        print(f"Error in chunking_node: {e}")
        return {'ingestion_status' : [f"Error chunking documents: {str(e)}"] ,'error' : str(e) , "chunks" : [] }