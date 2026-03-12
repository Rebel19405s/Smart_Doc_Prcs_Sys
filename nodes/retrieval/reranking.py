from workflows.chat_state import ChatState
from langsmith import traceable

@traceable
def reranking_node(state: ChatState) -> ChatState:
    """
    Node 6: Rerank and select top K chunks
    
    Currently: Simple top-k selection by semantic score
    Future: Can add sophisticated reranking models
    
    Args:
        state: Current chat state
        
    Returns:
        Updated state with top_k_chunks
    """
    try:
        print("🎯 Selecting top chunks...")
        
        retrieved_chunks = state.get('retrieved_chunks', [])
        top_k = 5  # Number of chunks to use for answer generation
        
        if not retrieved_chunks:
            print("⚠️ No chunks to rerank")
            return {"top_k_chunks" : []}
        
        # Sort by semantic score (already sorted, but ensuring)
        sorted_chunks = sorted(
            retrieved_chunks,
            key=lambda x: x.get('semantic_score', 0.0),
            reverse=True
        )
        
        # Select top K
        top_k_chunks = sorted_chunks[:top_k]
        
        print(f"✅ Selected top {len(top_k_chunks)} chunks:")
        for i, chunk in enumerate(top_k_chunks, 1):
            print(f"   {i}. Score: {chunk['semantic_score']:.4f} | {chunk['filename']} (p{chunk['page']})")
        
        return {'top_k_chunks' : top_k_chunks}
        
    except Exception as e:
        print(f"❌ Error in reranking: {e}")
        return {'top_k_chunks':[],'error':str(e)}