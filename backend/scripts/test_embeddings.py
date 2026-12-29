from app.services.embedding_service import embed_texts

query = "When is the shop open?"
sentences = [
    "We welcome customers daily from 8 am to 8 pm.",
    "Birthday cakes have a 10 percent discount.",
    "The brand uses recyclable packaging.",
]

vectors = embed_texts([query] + sentences)
print("Vectors:", len(vectors), "| Numbers in each:", len(vectors[0]))

for sentence, vector in zip(sentences, vectors[1:]):
    similarity = sum(a * b for a, b in zip(vectors[0], vector))
    print(f"{similarity:.3f}  {sentence}")