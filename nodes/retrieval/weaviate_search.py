from workflows.chat_state import ChatState
from utils.weaviate_utils import client
from utils.embedding_utils import embedding_object
import weaviate.classes as wvc
from langsmith import traceable

@traceable
def weaviate_search_node(state: ChatState) -> ChatState:
    """
    Node 5: Search Weaviate with filters and semantic similarity
    
    Flow:
    1. Filter by file_ids and keywords (pre-filter)
    2. Semantic similarity search with expanded query
    3. Return scored results
    
    Args:
        state: Current chat state
        
    Returns:
        Updated state with retrieved_chunks
    """
    wvclient = None
    try:
        print("🔍 Searching Weaviate database...")
        
        file_ids = state.get('file_ids', [])
        keywords = state.get('keywords', [])
        expanded_query = state.get('expanded_query', state['query'])
        
        if not file_ids:
            print("⚠️ No documents found for this user")
            return {'retrieved_chunks' : []}
        
        # Connect to Weaviate
        wvclient = client
        collection = wvclient.collections.get("Document")
        
        # Generate query embedding
        embedding_model = embedding_object
        query_vector = embedding_model.embed_query(expanded_query)
        
        print(f"   Filtering by {len(file_ids)} files and {len(keywords)} keywords")
        
        # Build filter: file_id IN file_ids AND (keywords contains ANY of our keywords)
        # Weaviate filter structure
        filters = wvc.query.Filter.by_property("file_id").contains_any(file_ids)
        
        # Add keyword filter if keywords exist
        if keywords:
            keyword_filter = wvc.query.Filter.by_property("keywords").contains_any(keywords)
            filters = filters & keyword_filter
        
        # Perform vector search with filters
        response = collection.query.near_vector(
            near_vector=query_vector,
            limit=20,  # Retrieve top 20 chunks
            return_metadata=wvc.query.MetadataQuery(distance=True),
            filters=filters
        )
        
        # Extract results with scores
        retrieved_chunks = []
        
        for obj in response.objects:
            chunk = {
                'content': obj.properties.get('content', ''),
                'file_id': obj.properties.get('file_id', ''),
                'filename': obj.properties.get('filename', ''),
                'keywords': obj.properties.get('keywords', []),
                'page': obj.properties.get('page', 0),
                'chunk_index': obj.properties.get('chunk_index', 0),
                'semantic_score': 1 - obj.metadata.distance if obj.metadata.distance else 0.0,  # Convert distance to similarity
                'uuid': str(obj.uuid)
            }
            retrieved_chunks.append(chunk)
        
        # Sort by semantic score (highest first) (UNNECESSARY STEP : weaviate sorts result in dec order)
        retrieved_chunks.sort(key=lambda x: x['semantic_score'], reverse=True)
        
        print(f"✅ Retrieved {len(retrieved_chunks)} chunks")
        if retrieved_chunks:
            print(f"   Top chunk score: {retrieved_chunks[0]['semantic_score']:.4f}")
            print(f"   From: {retrieved_chunks[0]['filename']} (page {retrieved_chunks[0]['page']})")
        
        return {'retrieved_chunks' : retrieved_chunks}
        
    except Exception as e:
        print(f"❌ Error in Weaviate search: {e}")
        state['error'] = str(e)
        state['retrieved_chunks'] = []
        return {"error" : str(e) , 'retrieved_chunks' : []}
    