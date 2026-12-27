from app.core import security

hashed = security.hash_password("apple12345")
print("Argon2 hash:", hashed.startswith("$argon2"))
print("Right password:", security.verify_password("apple12345", hashed))
print("Wrong password:", security.verify_password("mango12345", hashed))

token = security.create_access_token(7)
print("Valid token:", security.decode_access_token(token))
print("Changed token:", security.decode_access_token(token + "x"))
print("Expired token:", security.decode_access_token(security.create_access_token(7, minutes=-1)))