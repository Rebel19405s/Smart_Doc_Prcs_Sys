from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.types import interrupt
from workflows.chat_state import ChatState
from pydantic import BaseModel, Field
from typing import Annotated , Literal
from utils.ollama_utils import llm
from langsmith import traceable

class ValidationResult(BaseModel):
    verdict: Annotated[Literal["VALID", "VAGUE"] , Field(description="VALID or VAGUE")]


@traceable
def query_validation_node(state: ChatState) -> ChatState:
    """
    Node 1: Validate if query is appropriate and clear
    Implements human-in-the-loop for vague queries
    
    Args:
        state: Current chat state
        
    Returns:
        Updated state with is_vague flag
    """
    try:
        print("🔍 Validating query...")
        
        query = state['query']
        
        # Initialize LLM
        structured_llm = llm.with_structured_output(ValidationResult)
        
        # Validation prompt
        validation_prompt = f"""You are a query validator. Analyze if the following query is clear and appropriate for a document search system.

Query: "{query}"

Evaluate:
1. Is the query meaningful and specific enough?
2. Does it have clear intent?
3. Can it be used to search documents effectively?

Rules:
- Too vague: "this", "that thing", "something"
- Too short: Single words without context (unless it's a specific term)
- Unclear: Incomplete sentences, unclear pronouns
- Good: Clear questions, specific topics, complete thoughts

Respond with ONLY one of these:
- "VALID" -> if the query is clear and searchable
- "VAGUE" -> if the query needs clarification

Response (VALID or VAGUE):"""
        
        messages = [
            SystemMessage(content="You are a query validation expert."),
            HumanMessage(content=validation_prompt)
        ]
        
        response = structured_llm.invoke(messages)
        result = response.verdict.strip().upper()
        
        if "VAGUE" in result:
            print(f"⚠️ Query is vague: '{query}'")
            state['is_vague'] = True
            
            # Human-in-the-loop: Request clarification
            clarification_prompt = f"""The query "{query}" is not clear enough. Please provide more context or rephrase your question.

For example:
- Instead of "this", specify what you're referring to
- Instead of "explain", mention what topic to explain
- Add context about what you want to know

Please provide a clearer question:"""
            
            # Interrupt for human input
            clarified_query = interrupt(clarification_prompt)
            
            # Update query and recurse
            print(f"🔄 Received clarification: '{clarified_query}'")
            
            return {"query" : clarified_query, "is_vague" : False, "messages": [HumanMessage(content=clarified_query)]}
        else:
            print(f"✅ Query is valid: '{query}'")
            return {"is_vague" : False}
            
    except Exception as e:
        print(f"❌ Error in query validation: {e}")
        return {'error':str(e),'is_vague' : False}