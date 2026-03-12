from utils.weaviate_utils import client

collection = client.collections.get("Document")

for obj in collection.query.fetch_objects(limit=5).objects:
    print(obj.properties)

client.close()

print("*"*30)
# from nebula3.gclient.net import ConnectionPool
# from nebula3.Config import Config

# config = Config()
# config.max_connection_pool_size = 10

# pool = ConnectionPool()
# pool.init([("127.0.0.1", 9669)], config)

# session = pool.get_session("root", "nebula")
# session.execute("USE your_space_name")

# result = session.execute("MATCH (v)-[e]->(w) RETURN v,e,w LIMIT 5;")
# print(result)

# session.release()
# pool.close()
