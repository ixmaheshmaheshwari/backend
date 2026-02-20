import os
import redis
import time

class RedisClient:
    def __init__(self, host=None, port=None, db=0, password=None, ssl=False, max_retries=3, retry_delay=2, socket_timeout=5):
        self.host = host or os.getenv('REDIS_SERVER', 'localhost')
        self.port = port or int(os.getenv('REDIS_PORT', 6379))
        self.db = db
        self.password = password or os.getenv('REDIS_PASSWORD', None)
        self.ssl = ssl or os.getenv('REDIS_SSL', 'False') == 'True'
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.socket_timeout = socket_timeout
        # print(self.host, self.port, self.db, self.password , self.ssl)
        self.pool = redis.ConnectionPool(
            host=self.host,
            port=self.port,
            db=self.db,
            password=self.password,
            # ssl=self.ssl,
            decode_responses=True,
            socket_timeout=self.socket_timeout
        )

    def get_client(self):
        retries = 0
        while retries < self.max_retries:
            try:
                client = redis.Redis(connection_pool=self.pool)
                # Test connection
                client.ping()
                return client
            except redis.ConnectionError as e:
                # print(f"Redis connection failed (attempt {retries+1}/{self.max_retries}): {e}")
                retries += 1
                time.sleep(self.retry_delay)
        raise redis.ConnectionError(f"Failed to connect to Redis after {self.max_retries} attempts.")

    def test_connection(self):
        try:
            client = self.get_client()
            client.ping()
            # print("Redis connection successful.")
            return True
        except Exception as e:
            # print(f"Redis connection test failed: {e}")
            return False

