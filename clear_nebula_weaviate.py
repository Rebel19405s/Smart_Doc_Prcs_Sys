"""
Clear script for:
1. Nebula Graph → drops and recreates space
2. Weaviate → deletes Document collection

⚠️ USE ONLY IN DEV (this deletes ALL data)
"""

# =========================
# 🔵 Nebula Graph Clear
# =========================
from nebula3.gclient.net import ConnectionPool
from nebula3.Config import Config

NEBULA_HOST = "127.0.0.1"
NEBULA_PORT = 9669
SPACE_NAME = "document_graph"   # 🔁 change this


def clear_nebula():
    print("🔵 Clearing Nebula Graph...")

    config = Config()
    config.max_connection_pool_size = 10

    pool = ConnectionPool()
    ok = pool.init([(NEBULA_HOST, NEBULA_PORT)], config)

    if not ok:
        raise Exception("Failed to connect to Nebula")

    session = pool.get_session("root", "nebula")

    # Drop space (removes all nodes + edges)
    session.execute(f"DROP SPACE IF EXISTS {SPACE_NAME};")

    # Recreate space (adjust vid_type & partition as per your schema)
    session.execute(
        f"""
        CREATE SPACE {SPACE_NAME}
        (partition_num=10, replica_factor=1, vid_type=FIXED_STRING(64));
        """
    )

    print("✅ Nebula Graph cleared")

    session.release()
    pool.close()


# =========================
# 🟣 Weaviate Clear
# =========================
import weaviate

WEAVIATE_HTTP_HOST = "localhost"
WEAVIATE_HTTP_PORT = 8080
WEAVIATE_GRPC_HOST = "localhost"
WEAVIATE_GRPC_PORT = 50051


def clear_weaviate():
    print("🟣 Clearing Weaviate...")

    client = weaviate.connect_to_custom(
        http_host=WEAVIATE_HTTP_HOST,
        http_port=WEAVIATE_HTTP_PORT,
        http_secure=False,
        grpc_host=WEAVIATE_GRPC_HOST,
        grpc_port=WEAVIATE_GRPC_PORT,
        grpc_secure=False,
    )

    # Delete collection (removes all vectors)
    if client.collections.exists("Document"):
        client.collections.delete("Document")
        print("🗑️ Deleted 'Document' collection")

    else:
        print("ℹ️ Document collection does not exist")

    client.close()
    print("✅ Weaviate cleared")


# =========================
# 🚀 Run
# =========================
if __name__ == "__main__":
    clear_nebula()
    clear_weaviate()
    print("\n🎯 All data cleared successfully")
