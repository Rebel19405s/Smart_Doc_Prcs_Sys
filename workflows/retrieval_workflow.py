from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import HumanMessage
from workflows.chat_state import ChatState
from nodes.retrieval.query_validation import query_validation_node
from nodes.retrieval.query_expansion import query_expansion_node
from nodes.retrieval.keyword_extraction import keyword_extraction_node
from nodes.retrieval.nebula_retrieval import nebula_retrieval_node
from nodes.retrieval.weaviate_search import weaviate_search_node
from nodes.retrieval.reranking import reranking_node
from nodes.retrieval.response_generation import stream_response_generation


def create_retrieval_workflow():
    """
    Create the information retrieval workflow using LangGraph
    
    Workflow:
    1. QueryValidation (with human-in-the-loop for vague queries)
    2. QueryExpansion
       ├─> 3. KeywordExtraction (parallel)
       └─> 4. NebulaRetrieval (parallel)
    5. WeaviateSearch (waits for both parallel nodes)
    6. Reranking
    7. ResponseGeneration
    """
    
    # Create memory saver for checkpointing
    checkpointer = MemorySaver()
    
    # Create the state graph
    workflow = StateGraph(ChatState)
    
    # Add nodes
    workflow.add_node("query_validation", query_validation_node)
    workflow.add_node("query_expansion", query_expansion_node)
    workflow.add_node("keyword_extraction", keyword_extraction_node)
    workflow.add_node("nebula_retrieval", nebula_retrieval_node)
    workflow.add_node("weaviate_search", weaviate_search_node)
    workflow.add_node("reranking", reranking_node)
    workflow.add_node("response_generation", stream_response_generation)
    
    # Set entry point
    workflow.set_entry_point("query_validation")
    
    # Define edges
    workflow.add_edge("query_validation", "query_expansion")
    
    # Parallel processing after query expansion
    workflow.add_edge("query_expansion", "keyword_extraction")
    workflow.add_edge("query_expansion", "nebula_retrieval")
    
    # Both parallel nodes feed into weaviate search
    workflow.add_edge("keyword_extraction", "weaviate_search")
    workflow.add_edge("nebula_retrieval", "weaviate_search")
    
    # Sequential processing after search
    workflow.add_edge("weaviate_search", "reranking")
    workflow.add_edge("reranking", "response_generation")
    
    # End after response generation
    workflow.add_edge("response_generation", END)
    
    # Compile with memory
    return workflow.compile()
    
# global declaration of workflow. it loads when module is
app = create_retrieval_workflow()


def stream_retrieval_workflow(user_id: str, query: str):
    """
    Stream the retrieval workflow execution
    
    Args:
        user_id: User identifier
        query: User's question
        
    Yields:
        State updates during workflow execution
    """
    # Create workflow
    app = create_retrieval_workflow()
    
    # Initialize state
    initial_state = {
        "messages": [HumanMessage(content=query)],
        "user_id": user_id,
        "query": query,
        "expanded_query": "",
        "keywords": [],
        "is_vague": False,
        "file_ids": [],
        "retrieved_chunks": [],
        "reranked_chunks": [],
        "top_k_chunks": [],
        "answer": "",
        "error": None
    }
    
    # Configuration with thread_id
    config = {"configurable": {"thread_id": user_id}}
    
    # Stream workflow
    print(f"🚀 Starting  streaming retrieval workflow for user: {user_id}")
    return app.stream(
        initial_state,
        config=config,
        stream_mode="messages",
    )



'''
without streaming

def run_retrieval_workflow(user_id: str, query: str):
    """
    Run the retrieval workflow for a user query
    
    Args:
        user_id: User identifier
        query: User's question
        
    Returns:
        Final state with answer
    """
    # Create workflow
    app = create_retrieval_workflow()
    
    # Initialize state
    initial_state = {
        "messages": [HumanMessage(content=query)],
        "user_id": user_id,
        "query": query,
        "expanded_query": "",
        "keywords": [],
        "is_vague": False,
        "file_ids": [],
        "retrieved_chunks": [],
        "reranked_chunks": [],
        "top_k_chunks": [],
        "answer": "",
        "error": None
    }
    
    # Configuration with thread_id
    config = {"configurable": {"thread_id": user_id}}
    
    # Run workflow
    print(f"🚀 Starting retrieval workflow for user: {user_id}")
    final_state = app.invoke(initial_state, config)
    
    return final_state

'''