from concurrent.futures import ThreadPoolExecutor , as_completed
from workflows.state import DocState
from utils.embedding_utils import embedding_object
from utils.weaviate_utils import client
from config.settings import BATCH_SIZE, MAX_WORKERS
import weaviate
from langsmith import traceable

@traceable
def vector_embed_and_db_write_node(state: DocState) -> DocState:
    """
    Node 5: Generate embeddings and write to Weaviate using parallel processing
    
    Args:
        state: Current workflow state containing chunks
        
    Returns:
        Updated state after writing vectors to database
    """
    try:
        print("Generating embeddings and writing to Weaviate...")
        
        if not state.get('chunks'):
            raise ValueError("No chunks found in state")
        
        chunks = state['chunks']
        
        # Initialize embedding model
        embedding_model = embedding_object
        
        # Connect to Weaviate
        wvclient = client
        
        # Get the Document collection
        document_collection = wvclient.collections.get("Document")
        
        # Function to embed and prepare data for a single document
        def embed_document(doc):
            try:
                # Generate embedding
                vector = embedding_model.embed_query(doc.page_content)
                
                # Prepare data object
                data_object = {
                    "content": doc.page_content,
                    "file_id": doc.metadata.get('file_id', ''),
                    "filename": doc.metadata.get('filename', ''),
                    "keywords": doc.metadata.get('keywords', []),
                    "page": doc.metadata.get('page', 0),
                    "chunk_index": doc.metadata.get('chunk_index', 0)
                }
                
                return (data_object, vector)
            except Exception as e:
                print(f"Error embedding document: {e}")
                return None
        
        # Process embeddings in parallel
        print(f"Processing {len(chunks)} chunks with {MAX_WORKERS} workers...")
        

        futures = []
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            for doc in chunks:
                futures.append(executor.submit(embed_document, doc))

            current_batch = []
            inserted_count = 0

            with document_collection.batch.dynamic() as batch:
                for future in as_completed(futures):
                    try :
                        result = future.result()
                    except Exception as e: 
                        print("thread crash : ",e)
                        continue

                    if result is None:
                        continue

                    current_batch.append(result)

                    # When batch is full → push to weaviate
                    if len(current_batch) >= BATCH_SIZE:
                        for data_object, vector in current_batch:
                            batch.add_object(
                                properties=data_object,
                                vector=vector
                            )
                            inserted_count += 1

                        print(f"Inserted {inserted_count} / {len(chunks)}")

                        current_batch = []

                # Insert remaining items
                for data_object, vector in current_batch:
                    batch.add_object(
                        properties=data_object,
                        vector=vector
                    )
                    inserted_count += 1
                print(f"Inserted {inserted_count} / {len(chunks)}")

        print(f"Successfully inserted {inserted_count} vectors into Weaviate")
        
        # Close Weaviate connection (no need)
        # client.close() 
        
        return {
            "ingestion_status": [f"Ingestion complete: {inserted_count} vectors stored"],
            "error": None
        }

        
    except Exception as e:
        print(f"Error in vector_embed_and_db_write_node: {e}")
        return {
            "ingestion_status": [f"Error writing to database: {str(e)}"],
            "error": str(e)
        }