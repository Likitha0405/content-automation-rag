import sys
import time

from sqlalchemy.orm import Session

from app.core.database import engine
from app.core.errors import ServiceError
from app.models import User
from app.schemas.content import GenerateRequest
from app.services import content_service

# platform, topic, objective, tone, content type
CASES = [
    ("instagram", "A simple daily-care routine", "educational", "friendly", "educational_post"),
    ("facebook", "The Gentle Face Cleanser", "product_promotion", "conversational", "promotional_post"),
    ("linkedin", "Responsible packaging", "educational", "professional", "educational_post"),
    ("x", "Introducing Nivara Botanics", "brand_awareness", "friendly", "brand_story"),
    ("instagram", "Daily Hydration Lotion", "informational", "informative", "product_description"),
    ("facebook", "Our brand and what we value", "brand_awareness", "friendly", "brand_story"),
]
selected = [int(n) for n in sys.argv[2:]]
for number, (platform, topic, objective, tone, content_type) in enumerate(CASES, start=1):
    if selected and number not in selected:
        continue
    print(f"\n===== {number}. {platform}: {topic}")
    data = GenerateRequest(platform=platform, topic=topic, objective=objective,
                           tone=tone, content_type=content_type)
    with Session(engine) as db:
        try:
            reply = content_service.generate_content(db, db.get(User, int(sys.argv[1])), data)
        except ServiceError as error:
            print("ERROR:", error.status_code, error.message)
            continue
    for post in reply["generated_content"]:
        print("HEADLINE:", post["headline"])
        print(post["content"])
        print("CTA:", post["call_to_action"])
        print(" ".join(post["hashtags"]))
        print(f"{post['character_count']}/{reply['character_limit']} characters")
        print("Warnings:", post["warnings"])
    print("Sources:", sorted({s["document_name"] for s in reply["sources"]}))
    if reply["message"]:
        print("Note:", reply["message"])
    time.sleep(15)  # stay within the free rate limit