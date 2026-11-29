
import jwt

from src.services.token_service import (
    create_access_token,
    SECRET_KEY,
    ALGORITHM
)

token = create_access_token({"sub": "83"})

print("Generated token:", token)

decoded = jwt.decode(
    token,
    SECRET_KEY,
    algorithms=[ALGORITHM]
)

print("Decoded payload:", decoded)
