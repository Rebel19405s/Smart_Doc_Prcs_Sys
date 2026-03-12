from workflows.state import DocState
from utils.nebula_utils import manager
from langsmith import traceable

@traceable
def nebula_insert_node(state: DocState) -> DocState:
    """
    Node 3: Insert user-document relationship into NebulaGraph
    
    Args:
        state: Current workflow state containing user_id and file_id
        
    Returns:
        Updated state after inserting relationship
    """
    try:
        print("Inserting relationship into NebulaGraph...")
        
        if not state.get('user_id'):
            raise ValueError("user_id not found in state")
        if not state.get('file_id'):
            raise ValueError("file_id not found in state")
        
        # Connect to NebulaGraph
        nebula_manager = manager

        # Add relationship
        nebula_manager.add_user_document_relationship(
            user_id=state['user_id'],
            file_id=state['file_id'],
            filename=state['filename']
        )
        
        # # Close connection
        # nebula_manager.close() # this would shift to server close part
        
        
        print(f"Successfully created relationship: {state['user_id']} -> {state['file_id']}")
        return {
            "ingestion_status": ["Graph relationship created"]
        }

        
    except Exception as e:
        print(f"Error in nebula_insert_node: {e}")
        return {'ingestion_status' : [f"Error creating graph relationship: {str(e)}" ], "error" : str(e)}