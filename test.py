import base64

def encode_password(password: str) -> str:
    """Encode a password using base64."""
    password_bytes = password.encode('utf-8')
    encoded_bytes = base64.b64encode(password_bytes)
    return encoded_bytes.decode('utf-8')

def decode_password(encoded_password: str) -> str:
    """Decode a base64-encoded password."""
    encoded_bytes = encoded_password.encode('utf-8')
    password_bytes = base64.b64decode(encoded_bytes)
    return password_bytes.decode('utf-8')

if __name__ == "__main__":
    original_password = "123"
    print("Original password:", original_password)

    encoded = encode_password(original_password)
    print("Encoded password:", encoded)

    decoded = decode_password(encoded)
    print("Decoded password:", decoded)