import weaviate
from weaviate.classes.config import Configure, Property, DataType,VectorDistances
from config.settings import WEAVIATE_URL
from typing import Optional


class WeaviateManager:
    """Manager class for Weaviate vector database operations"""
    
    def __init__(self):
        self.client = None
    
    
    def connect(self) -> weaviate.Client:
        if "weaviate" in WEAVIATE_URL:
            http_host = "weaviate"
            grpc_host = "weaviate"
        else:
            http_host = "localhost"
            grpc_host = "localhost"

        self.client = weaviate.connect_to_custom(
            http_host=http_host,
            http_port=8080,
            http_secure=False,
            grpc_host=grpc_host,
            grpc_port=50051,
            grpc_secure=False,
        )
        return self.client
    
    def create_schema_if_not_exists(self):
        """Create Document class schema in Weaviate if it doesn't exist"""
        try:
            # Check if collection exists
            if not self.client.collections.exists("Document"):
                # Create collection with properties
                self.client.collections.create(
                    name="Document",
                    properties=[
                        Property(name="content", data_type=DataType.TEXT),
                        Property(name="file_id", data_type=DataType.TEXT),
                        Property(name="filename", data_type=DataType.TEXT),
                        Property(name="keywords", data_type=DataType.TEXT_ARRAY),
                        Property(name="page", data_type=DataType.INT),
                        Property(name="chunk_index", data_type=DataType.INT),
                    ],
                    vector_config=Configure.Vectors.self_provided()
                )
                print("Document collection created successfully")
            else:
                print("Document collection already exists")
        except Exception as e:
            print(f"Error creating schema: {e}")
            raise
    
    def close(self):
        """Close Weaviate connection"""
        if self.client:
            self.client.close()



"""Get connected Weaviate client"""
manager = WeaviateManager()
client = manager.connect() # import the following in the workflow
manager.create_schema_if_not_exists()






# required when we host and use remote weaviate service
# def connect(self) -> weaviate.Client:
    #     """Establish connection to Weaviate"""
    #     if WEAVIATE_API_KEY:
    #         auth_config = weaviate.auth.AuthApiKey(api_key=WEAVIATE_API_KEY)
    #         self.client = weaviate.connect_to_custom(
    #             http_host=WEAVIATE_URL.replace("http://", "").replace("https://", ""),
    #             http_port=8080,
    #             http_secure=False,
    #             auth_credentials=auth_config
    #         )
    #     else:
    #         """Establish connection to Weaviate (local default)"""
    #         self.client = weaviate.connect_to_local()

    #     return self.client