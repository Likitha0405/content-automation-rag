from app.core.platforms import PLATFORMS, clean_hashtags, compose, post_length

print("Limits:", {key: p.max_chars for key, p in PLATFORMS.items()})
print("Hashtags:", clean_hashtags(["#Daily Care", "DailyCare", "a", "b", "c", "d", "e"], 5))
print("Joined:", repr(compose("Hello", "", ["#a"])))
print("X rupee price:", post_length("x", "₹299"))
print("X link:", post_length("x", "See https://example.com/a/very/long/path"))