from nebula3.gclient.net import ConnectionPool
from nebula3.Config import Config
from config.settings import NEBULA_HOST, NEBULA_PORT, NEBULA_USER, NEBULA_PASSWORD, NEBULA_SPACE
import time


class NebulaGraphManager:
    """Manager class for NebulaGraph operations"""
    
    def __init__(self):
        self.connection_pool = None
        self.session = None
    
    def connect(self):
        """Establish connection to NebulaGraph"""
        config = Config()
        config.max_connection_pool_size = 10
        
        self.connection_pool = ConnectionPool()
        
        # Initialize connection pool
        if not self.connection_pool.init([(NEBULA_HOST, NEBULA_PORT)], config):
            raise Exception("Failed to initialize NebulaGraph connection pool")
        
        # Get session
        self.session = self.connection_pool.get_session(NEBULA_USER, NEBULA_PASSWORD)
        
        return self.session
    
    def create_space_if_not_exists(self):
        """Create graph space and schema if not exists"""
        try:
            # 1️⃣ Create space
            create_space_query = f"""
            CREATE SPACE IF NOT EXISTS {NEBULA_SPACE}(
                vid_type=FIXED_STRING(64)
            );
            """
            result = self.session.execute(create_space_query)

            if not result.is_succeeded():
                print(f"Failed to create space: {result.error_msg()}")
                return

            # ⚠️ CRITICAL: Wait for meta propagation
            time.sleep(10)

            # 2️⃣ Use space
            result = self.session.execute(f"USE {NEBULA_SPACE};")

            if not result.is_succeeded():
                raise Exception(f"Failed to use space: {result.error_msg()}")

            # 3️⃣ Create schema
            self.session.execute("""
            CREATE TAG IF NOT EXISTS User(
                user_id string
            );
            """)

            self.session.execute("""
            CREATE TAG IF NOT EXISTS Document(
                file_id string,
                filename string,
                upload_date datetime
            );
            """)

            self.session.execute("""
            CREATE EDGE IF NOT EXISTS OWNS(
                uploaded_at datetime
            );
            """)

            # ⚠️ CRITICAL: Wait for tag/edge creation
            time.sleep(6)

            # 4️⃣ Create indexes (required for MATCH, optional for GO)
            self.session.execute("""
            CREATE TAG INDEX IF NOT EXISTS user_id_index
            ON User(user_id(64));
            """)

            self.session.execute("""
            CREATE TAG INDEX IF NOT EXISTS doc_file_id_index
            ON Document(file_id(64));
            """)

            # 5️⃣ Rebuild indexes (must be done once after creation)
            self.session.execute("REBUILD TAG INDEX user_id_index;")
            self.session.execute("REBUILD TAG INDEX doc_file_id_index;")

            # ⚠️ Wait for index rebuild
            time.sleep(5)

            print("NEBULAGRAPH SCHEMA CREATED SUCCESSFULLY !!")

        except Exception as e:
            print(f"Error creating schema: {e}")
            raise

    
    def add_user_document_relationship(self, user_id: str, file_id: str, filename: str):
        """Add relationship between user and document"""
        try:
            # Use the space
            result = self.session.execute(f"USE {NEBULA_SPACE};")
            if not result.is_succeeded():
                raise Exception(f"Failed to use space in relationship insert: {result.error_msg()}")

            
            # Insert or update user vertex
            insert_user_query = f"""
            INSERT VERTEX User(user_id) VALUES 
            "{user_id}":("{user_id}");
            """
            result = self.session.execute(insert_user_query)
            
            if not result.is_succeeded():
                print(f"Warning: User vertex insert: {result.error_msg()}")
            
            # Insert document vertex
            insert_doc_query = f"""
            INSERT VERTEX Document(file_id, filename, upload_date) VALUES 
            "{file_id}":("{file_id}", "{filename}", datetime());
            """
            result = self.session.execute(insert_doc_query)
            
            if not result.is_succeeded():
                raise Exception(f"Failed to insert document vertex: {result.error_msg()}")
            
            # Create edge from user to document
            insert_edge_query = f"""
            INSERT EDGE OWNS(uploaded_at) VALUES 
            "{user_id}"->"{file_id}":(datetime());
            """
            result = self.session.execute(insert_edge_query)
            
            if not result.is_succeeded():
                raise Exception(f"Failed to create ownership edge: {result.error_msg()}")
            
            print(f"Successfully created relationship: {user_id} -> {file_id}")
            return True
            
        except Exception as e:
            print(f"Error adding relationship: {e}")
            raise
    
    def close(self):
        """Close NebulaGraph connection"""
        if self.session:
            self.session.release()
        if self.connection_pool:
            self.connection_pool.close()


"""Get NebulaGraph session"""
manager = NebulaGraphManager()
session = manager.connect()
manager.create_space_if_not_exists()
    