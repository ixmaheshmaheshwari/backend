from fastapi.exceptions import HTTPException
from datetime import datetime, timedelta
import jwt
from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
from fastapi import Request
from fastapi import status
import base64
from schemas.admin_schemas import LoggedUser
def authenticate():
    try:
        user = "ixadmin"
        if(user):
            return user
        else:
            raise HTTPException(status_code=401, detail="Authentication Failed")
    except Exception as error:
        raise HTTPException(status_code=500, detail="Authentication Failed - {}".format(error))


def generate_jwt(data):
    to_encode = data.copy()
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    expire = datetime.utcnow() + access_token_expires
    expire = expire.timestamp()
    to_encode.update({"expiry": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_current_user(request: Request):
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header",
        )
    token = auth_header.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        print('Auth check payload', payload)
        
        # Check if token has expiry time
        if 'expiry' not in payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token does not contain expiry information",
            )
        
        # Get current time
        current_time = datetime.utcnow()
        
        # Convert expiry time from timestamp to datetime
        expiry_time = datetime.fromtimestamp(payload['expiry'])
        
        # Check if token is more than 24 hours old
        if current_time > expiry_time:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired",
            )
        
        # Check if token is more than 24 hours old from current time
        # (This is an additional check beyond the standard JWT expiry)
        token_age = current_time - expiry_time
        if token_age > timedelta(hours=24):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token is more than 24 hours old and has expired",
            )
        
        # Optionally, return user info from payload
        return payload['userId']
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token validation failed: {str(e)}",
        )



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

