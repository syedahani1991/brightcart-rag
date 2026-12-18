import chromadb
import time 
from google import genai
from google.genai import types
from docs import documents

# If you get "model not found", change this name (see the fix below)
MODEL = "gemini-3.5-flash-lite"

# Filing cabinet
db = chromadb.Client()
collection = db.create_collection(name="brightcart")
collection.add(
    documents=documents,
    ids=[f"doc{i}" for i in range(len(documents))],
)

llm = genai.Client()  # reads GEMINI_API_KEY automatically

MAX_DISTANCE = 1.6  # farther than this = not a good match  

def ask(question):
    # 1. RETRIEVE
    results = collection.query(query_texts=[question], n_results=2)
    pairs = list(zip(results["documents"][0], results["distances"][0]))
    for doc, dist in pairs:
        print(f"  distance {round(dist, 3)}: {doc[:40]}...")
    good = [(doc, dist) for doc, dist in pairs if dist <= MAX_DISTANCE]

    print("\nQuestion:", question)
    for doc, dist in good:
        print(f"  found ({round(dist, 3)}): {doc[:50]}...")

    # 2. If nothing is close enough, don't guess
    if not good:
        return "I don't have information on that."

    # 3. AUGMENT
    context = "\n".join(doc for doc, _ in good)
    prompt = (
        "You are a BrightCart support assistant. "
        "Answer ONLY from the notes below. "
        "If the answer is not in the notes, say you don't know.\n\n"
        f"Notes:\n{context}\n\nQuestion: {question}"
    )

        # 4. GENERATE (retry if Google is busy)
    for attempt in range(4):
        try:
            reply = llm.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0),
            )
            return reply.text
        except Exception as e:
            if "503" in str(e) and attempt < 3:
                print("  Google is busy, retrying in 10 seconds...")
                time.sleep(10)
            else:
                raise

if __name__ == "__main__":
    for q in [
        "Can I send back a broken item?",
        "Can I pay with UPI?",
        "What is the capital of France?",
    ]:
        print("Answer:", ask(q))