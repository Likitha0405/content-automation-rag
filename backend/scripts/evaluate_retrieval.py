import sys

from sqlalchemy.orm import Session

from app.core.database import engine
from app.models import User
from app.services import retrieval_service

# question, and a phrase that a correct passage must contain
ANSWERABLE = [
    ("What products does Nivara Botanics sell?", "face cleanser"),
    ("Who is the target audience?", "students"),
    ("What tone should social media content use?", "fear-based"),
    ("What are the brand's content pillars?", "behind-the-brand"),
    ("What are the product prices?", "299"),
    ("What type of content is suitable for Instagram?", "instagram:"),
    ("Does the company make medical claims?", "medical claims"),
    ("What is the company's contact email?", "@"),
]
UNANSWERABLE = [
    "What is the capital of France?",
    "How do I repair a car engine?",
    "Who won the cricket world cup?",
    "Does the brand sell mobile phones?",
    "What is the name of the chief executive?",
]

answers, noise = [], []
with Session(engine) as db:
    user = db.get(User, int(sys.argv[1]))

    def find(question):
        return retrieval_service.search(db, user, question, top_k=10, max_distance=2.0)

    for question, phrase in ANSWERABLE:
        results = find(question)
        match = next(((rank, r) for rank, r in enumerate(results, 1)
                      if phrase in " ".join(r.content.lower().split())), None)
        print(f"\nQ: {question}\n  closest passage: {results[0].distance:.3f}")
        if match:
            rank, result = match
            answers.append(result.distance)
            print(f"  answer: rank {rank}, distance {result.distance:.3f}, {result.filename}")
        else:
            print(f"  '{phrase}' not found in the top 10")

    print("\n--- Questions the documents cannot answer ---")
    for question in UNANSWERABLE:
        best = find(question)[0].distance
        noise.append(best)
        print(f"{best:.3f}  {question}")

print(f"\nFarthest real answer: {max(answers):.3f}")
print(f"Closest unanswerable: {min(noise):.3f}")
print("\n--- With the final settings ---")
with Session(engine) as db:
    user = db.get(User, int(sys.argv[1]))
    for question, phrase in ANSWERABLE + [(q, None) for q in UNANSWERABLE]:
        results = retrieval_service.search(db, user, question)
        found = phrase and any(phrase in " ".join(r.content.lower().split()) for r in results)
        note = ("answer found" if found else "answer missing") if phrase else "should be empty"
        print(f"{len(results)} results, {note}: {question}")