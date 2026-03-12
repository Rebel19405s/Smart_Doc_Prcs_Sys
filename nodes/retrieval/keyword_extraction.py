import yake
from workflows.chat_state import ChatState
from langsmith import traceable
from config.settings import (
    YAKE_LANGUAGE,
    YAKE_MAX_NGRAM_SIZE,
    YAKE_DEDUPLICATION_THRESHOLD,
    YAKE_NUM_KEYWORDS
)


@traceable
def keyword_extraction_node(state: ChatState) -> ChatState:
    """
    Node 3: Extract keywords from expanded query using YAKE (Parallel)
    
    Args:
        state: Current chat state
        
    Returns:
        Updated state with extracted keywords
    """
    try:
        print("🔑 Extracting keywords from expanded query...")
        
        expanded_query = state.get('expanded_query', state['query'])
        
        # Initialize YAKE keyword extractor
        kw_extractor = yake.KeywordExtractor(
            lan=YAKE_LANGUAGE,
            n=YAKE_MAX_NGRAM_SIZE,
            dedupLim=YAKE_DEDUPLICATION_THRESHOLD,
            top=YAKE_NUM_KEYWORDS,
            features=None
        )
        
        # Extract keywords
        keywords_with_scores = kw_extractor.extract_keywords(expanded_query)
        
        # Get only keyword text (not scores)
        keywords = [kw[0].title() for kw in keywords_with_scores]
        print(keywords)
        print(f"✅ Extracted {len(keywords)} keywords:")
        print(f"   {', '.join(keywords[:10])}")
        if len(keywords) > 10:
            print(f"   ... and {len(keywords) - 10} more")
        
        return {'keywords':keywords}
        
    except Exception as e:
        print(f"❌ Error in keyword extraction: {e}")
        return {"error" : str(e) , "keywords" : []}