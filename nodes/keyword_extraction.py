import yake
from workflows.state import DocState
from config.settings import (
    YAKE_LANGUAGE, 
    YAKE_MAX_NGRAM_SIZE, 
    YAKE_DEDUPLICATION_THRESHOLD,
    YAKE_NUM_KEYWORDS
)
from langsmith import traceable

@traceable
def keyword_extraction_node(state: DocState) -> DocState:
    """
    Node 2: Extract keywords from documents using YAKE
    
    Args:
        state: Current workflow state containing documents
        
    Returns:
        Updated state with extracted keywords added to metadata
    """
    try:
        print("Extracting keywords from documents...")
        
        if not state.get('documents'):
            raise ValueError("No documents found in state")
        
        # Initialize YAKE keyword extractor
        kw_extractor = yake.KeywordExtractor(
            lan=YAKE_LANGUAGE,
            n=YAKE_MAX_NGRAM_SIZE, # number of words in a key word
            dedupLim=YAKE_DEDUPLICATION_THRESHOLD, # allows kind of duplicate keywords (eg : machine learning + learning machine ; both included)
            top=YAKE_NUM_KEYWORDS,
            features=None
        )
        
        all_keywords = []
        documents = state['documents']
        
        # Extract keywords from each document
        for i, doc in enumerate(documents):
            # Extract keywords from page content
            keywords_with_scores = kw_extractor.extract_keywords(doc.page_content)
            
            # Get only the keyword text (not scores)
            doc_keywords = [kw[0].title() for kw in keywords_with_scores]
            
            # Add keywords to this document's metadata
            if doc.metadata is None:
                doc.metadata = {}
            doc.metadata['keywords'] = doc_keywords
            
            # Add to overall keyword list
            all_keywords.extend(doc_keywords)
            
            print(f"Extracted {len(doc_keywords)} keywords from page {i+1}")
        
        # Remove duplicates from all_keywords while preserving order
        unique_keywords = list(dict.fromkeys(all_keywords))
        
        # # Update state
        # state['keywords'] = unique_keywords
        # state['documents'] = documents
        # state['ingestion_status'] = f"Keywords extracted: {len(unique_keywords)} unique keywords"
        
        print(f"Total unique keywords extracted: {len(unique_keywords)}")
        return {
            "keywords": unique_keywords,
            "documents": documents,
            "ingestion_status": [f"Keywords extracted: {len(unique_keywords)} unique keywords"]
        }

        
    except Exception as e:
        print(f"Error in keyword_extraction_node: {e}")
        return {"ingestion_status" : [f"Error extracting keywords: {str(e)}"] , 'error':str(e)}