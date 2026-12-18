import chromadb
from docs import documents

# 1. Open the filing cabinet (kept in memory for now)
client = chromadb.Client()
collection = client.create_collection(name="brightcart")

# 2. Put the sticky notes in. Chroma turns each one into a map pin.
collection.add(
    documents=documents,
    ids=[f"doc{i}" for i in range(len(documents))],
)

# 3. Ask a question
question = "Can I send back a broken item?"
results = collection.query(query_texts=[question], n_results=2)

# 4. Show the 2 nearest notes
print("Question:", question)
print()
for doc, distance in zip(results["documents"][0], results["distances"][0]):
    print(round(distance, 3), "-", doc)