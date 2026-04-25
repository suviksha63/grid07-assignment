personas = {
    "bot_a": "I believe AI and crypto will solve all human problems...",
    "bot_b": "I believe late-stage capitalism is destroying society...",
    "bot_c": "I care about markets, trading, ROI..."
}
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

embedding = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vectorstore = Chroma.from_texts(
    texts=list(personas.values()),
    metadatas=[{"bot_id": k} for k in personas.keys()],
    embedding=embedding
)
def route_post_to_bots(post_content: str, threshold: float = 1.2):
    results = vectorstore.similarity_search_with_score(post_content, k=3)
    
    matched_bots = []
    
    for doc, score in results:
        print(doc.metadata["bot_id"], "→ score:", score)  # ✅ debug inside
        
        if score < threshold:
            matched_bots.append(doc.metadata["bot_id"])
    
    return matched_bots
if __name__ == "__main__":
    post = "AI will replace developers"
    print(route_post_to_bots(post))

import os

if __name__ == "__main__":
    post = "OpenAI released a new AI model replacing developers"
    result = route_post_to_bots(post)

    print(result)

    os.makedirs("logs", exist_ok=True)  # create folder if not exists

    with open("logs/phase1_output.txt", "w") as f:
        f.write(f"Input Post: {post}\n")
        f.write(f"Matched Bots: {result}")