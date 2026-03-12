from workflows.chat_state import ChatState
from utils.nebula_utils import manager
from config.settings import NEBULA_SPACE
from langsmith import traceable

@traceable
def nebula_retrieval_node(state: ChatState) -> ChatState:
    """
    Node 4: Retrieve file IDs for user's documents from NebulaGraph (Parallel)
    
    Args:
        state: Current chat state
        
    Returns:
        Updated state with file_ids list
    """
    nebula_manager = None



    try:
        print("📊 Retrieving user's documents from NebulaGraph...")
        
        user_id = state['user_id']
        
        # Connect to NebulaGraph
        nebula_manager = manager
        
        # Use the space
        use_query = f"USE {NEBULA_SPACE};"
        result = nebula_manager.session.execute(use_query)
        
        if not result.is_succeeded():
            raise Exception(f"Failed to use space: {result.error_msg()}")
        
        # Query to get all documents owned by user
        # MATCH (user:User)-[owns:OWNS]->(doc:Document) WHERE user.user_id == "user123" RETURN doc.file_id
        query = f'''
        GO FROM "{user_id}" OVER OWNS
        YIELD dst(edge) AS file_id;
        '''

        
        result = nebula_manager.session.execute(query)
        
        if not result.is_succeeded():
            print(f"⚠️ Query failed: {result.error_msg()}")
            return {'file_ids' : []}
        
        # Extract file IDs from results
        file_ids = []
        # filenames = []
        
        if result.row_size() > 0:
            for row in result.rows():
                file_id_val = row.values[0]
                # filename_val = row.values[1]

                # Safe parsing for Nebula 3.x
                file_id = file_id_val.get_sVal().decode("utf-8")
                # filename = filename_val.get_sVal().decode("utf-8")
                file_ids.append(file_id)
                # filenames.append(filename)
        
        # # Close connection
        # nebula_manager.close()
        
        print(f"✅ Found {len(file_ids)} documents for user '{user_id}':")
        
        print("\nfile_ids :: ",file_ids)
        return {'file_ids' : file_ids}
        
    except Exception as e:
        print(f"❌ Error in NebulaGraph retrieval: {e}")
        return {'error' : str(e) , 'file_ids' : []}