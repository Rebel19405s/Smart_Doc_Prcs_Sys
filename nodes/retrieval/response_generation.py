from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from workflows.chat_state import ChatState
from utils.ollama_utils import llm
from langsmith import traceable

def response_generation_node(state: ChatState) -> ChatState:
    """
    Node 7: Generate response using top K chunks with LLM
    Supports streaming for real-time response display
    
    Args:
        state: Current chat state
        
    Returns:
        Updated state with generated answer
    """
    try:
        print("💬 Generating response...")
        
        query = state['query']
        top_k_chunks = state.get('top_k_chunks', [])
        
        if not top_k_chunks:
            answer = "I couldn't find any relevant information in your documents to answer this question. Please try rephrasing or upload more documents."
            return {"answer" : answer, 'messages' : [AIMessage(content=answer)]}
        
        # Build context from top chunks
        context_parts = []
        for i, chunk in enumerate(top_k_chunks, 1):
            context_parts.append(
                f"[Document {i}: {chunk['filename']}, Page {chunk['page']}]\n{chunk['content']}\n"
            )
        
        context = "\n---\n".join(context_parts)
        
        # Create prompt
        system_prompt = """You are a helpful AI assistant that answers questions based on provided document excerpts.

Rules:
1. Answer ONLY based on the provided context
2. If the context doesn't contain the answer, say so
3. Be concise but complete
4. Cite which document/page you're referencing
5. If multiple documents have relevant info, synthesize them
6. Use a natural, conversational tone"""
        
        user_prompt = f"""Context from documents:

{context}

---

Question: {query}

Based on the above context, please provide a detailed answer. Remember to cite which document(s) you're using."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        # Generate response (non-streaming for state)
        response = llm.invoke(messages)
        answer = response.content
        
        
        print(f"✅ Response generated ({len(answer)} chars)")
        
        return {"answer" : answer , "messages" : [AIMessage(content=answer)]}
        
    except Exception as e:
        print(f"❌ Error in response generation: {e}")
        error_msg = f"I encountered an error while generating the response: {str(e)}"
        return {'error' : str(e) , 'answer' : error_msg , 'messages' : [AIMessage(content=error_msg)]}

@traceable
def stream_response_generation(state: ChatState):
    """
    Stream response generation for real-time display
    
    Args:
        state: Current chat state
        
    Yields:
        Chunks of generated response
    """
    try:
        query = state['query']
        top_k_chunks = state.get('top_k_chunks', [])
        
        if not top_k_chunks:
            msg = "I couldn't find any relevant information in your documents to answer this question."
            yield {
                "messages": [AIMessage(content=msg)],
                "answer": msg,
            }
            return
        
        # Build context
        context_parts = []
        for i, chunk in enumerate(top_k_chunks, 1):
            context_parts.append(
                f"[Document {i}: {chunk['filename']}, Page {chunk['page']}]\n{chunk['content']}\n"
            )
        
        context = "\n---\n".join(context_parts)
        
        # Create prompt
        system_prompt = """You are a helpful AI assistant that answers questions based on provided document excerpts.

Rules:
1. Answer ONLY based on the provided context
2. If the context doesn't contain the answer, say so
3. Be concise but complete
4. Cite which document/page you're referencing
5. If multiple documents have relevant info, synthesize them
6. Use a natural, conversational tone
"""
        
        user_prompt = f"""Context from documents:

{context}

---

Question: {query}

Based on the above context, please provide a detailed answer. Remember to cite which document(s) you're using."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        full_answer = ""

        # 🔴 STREAM TOKENS THROUGH LANGGRAPH
        for chunk in llm.stream(messages):
            if chunk.content:
                full_answer += chunk.content
                yield {"messages": [AIMessage(content=chunk.content)]}

        # Final state update for checkpointing
        yield {
            "answer": full_answer,
        }

    except Exception as e:
        error_msg = f"I encountered an error while generating the response: {str(e)}"
        yield {
            "messages": [AIMessage(content=error_msg)],
            "answer": error_msg,
            "error": str(e),
        }