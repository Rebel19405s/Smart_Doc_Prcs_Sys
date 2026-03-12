from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from workflows.chat_state import ChatState
from utils.ollama_utils import llm
from langsmith import traceable

@traceable
def query_expansion_node(state: ChatState) -> ChatState:
    """
    Node 2: Expand query to increase keyword coverage and clarity
    
    Args:
        state: Current chat state
        
    Returns:
        Updated state with expanded_query
    """
    try:
        print("📝 Expanding query...")
        
        query = state['query']
        
        # Expansion prompt
        expansion_prompt = f"""You are a query expansion expert. Expand the following query to make it more comprehensive for document search.

Original Query: "{query}"

Instructions:
1. Identify the main topic and intent
2. Add related terms, synonyms, and variations
3. Include context that might help find relevant documents
4. Keep it concise but comprehensive (2-4 sentences max)
5. Do NOT change the core meaning
6. Focus on searchable terms and concepts

Example:
Original: "machine learning algorithms"
Expanded: "machine learning algorithms including supervised learning, unsupervised learning, neural networks, deep learning models, classification techniques, regression methods, and AI model training approaches"

Provide the expanded query (ONLY the expanded text, no explanations):"""
        
        messages = [
            SystemMessage(content="You are a query expansion specialist for document retrieval."),
            HumanMessage(content=expansion_prompt)
        ]
        
        response = llm.invoke(messages)
        expanded_query = response.content.strip()
        
        print(f"✅ Query expanded:")
        print(f"   Original: {query}")
        print(f"   Expanded: {expanded_query[:100]}...")
        
        return {'expanded_query' : expanded_query}
        
    except Exception as e:
        print(f"❌ Error in query expansion: {e}")
        return {'error':str(e) , 'expanded_query' : state["query"]}