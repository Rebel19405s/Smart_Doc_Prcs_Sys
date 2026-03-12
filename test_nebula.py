from nebula3.gclient.net import ConnectionPool
from nebula3.Config import Config
import time

# Configuration
config = Config()
config.max_connection_pool_size = 10

print("Connecting to NebulaGraph...")
connection_pool = ConnectionPool()

if not connection_pool.init([('127.0.0.1', 9669)], config):
    print("❌ Failed to connect")
    exit(1)

session = connection_pool.get_session('root', 'nebula')
print("✅ Connected!")

# Show storage hosts
print("\n📊 Storage Hosts:")
result = session.execute('SHOW HOSTS;')
print(result)

# Use your space
print("\n📂 Using space...")
result = session.execute('USE document_graph;')
print(result)

# --------------------------------------------------
# 🔹 Show schema (tags = nodes, edges = relationships)
# --------------------------------------------------
print("\n🧩 Tags (Node types):")
result = session.execute('SHOW TAGS;')
print(result)

print("\n🔗 Edges (Relationships):")
result = session.execute('SHOW EDGES;')
print(result)

# --------------------------------------------------
# 🔹 Show sample vertices (nodes)
# Requires that tags already exist
# Replace `your_tag` with actual tag name
# --------------------------------------------------
print("\n🟢 Sample Nodes:")
query_nodes = """
MATCH (v)
RETURN v
LIMIT 10;
"""
result = session.execute(query_nodes)
print(result)

# --------------------------------------------------
# 🔹 Show edges (connections)
# --------------------------------------------------
print("\n🔗 Sample Edges:")
query_edges = """
MATCH ()-[e]->()
RETURN e
LIMIT 10;
"""
result = session.execute(query_edges)
print(result)

# --------------------------------------------------
# 🔹 Traverse connections (1-hop neighbors)
# Replace EDGE_NAME with your actual edge
# Replace "vertex_id" with a real VID
# --------------------------------------------------
print("\n🧭 Traversing from a vertex:")
traverse_query = """
GO 1 STEPS FROM "vertex_id" OVER EDGE_NAME
YIELD src(edge) AS from, dst(edge) AS to;
"""
result = session.execute(traverse_query)
print(result)

# Cleanup
session.release()
connection_pool.close()
print("\n✅ Test complete!")
