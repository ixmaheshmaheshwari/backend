import redis
from fastapi import HTTPException

def redisConnect():
    conn = redis.Redis(host="localhost", port=6379, db=0)
    if not conn.ping():
        raise HTTPException(status_code=503, detail="Error with redis connection")
    return conn