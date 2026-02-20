import redis

class customException(Exception):
    def __init__(self, message):
        self.message = message
        print("Custom Exception occurred in Notification Logging Service - Client")

def publishNotificationLog(redisClient: redis.Redis, log_data):
    try:
        redisClient.publish("NOTIFICATION", log_data)
    except Exception as error:
        raise customException("Error in publishing notification log")
