import redis
import json
from fastapi import Depends
from sqlalchemy.orm import Session
from connections.redis_connection import redisConnect
from connections.sql_db_connection import getDB
from schemas.admin_schemas import IXNotificationLog


class customException(Exception):
    def __init__(self, message):
        self.message = message
        print("Custom Exception occurred in Notification Logging Service - Server")

def saveNotificationLogsToDB(logData, db: Session = Depends(getDB)):
    try:
        notificationLog = IXNotificationLog(
            TYPE = logData.get("TYPE"),
            SENDER_ID = logData.get("SENDER_ID"),
            SUBJECT = logData.get("SUBJECT"),
            MESSAGE = logData.get("MESSAGE"),
            DATE_TIME = logData.get("DATE_TIME"),
            TO_LIST = logData.get("TO_LIST"),
            CC_LIST = logData.get("CC_LIST"),
            EMAIL_NOTIFICATION_ID = logData.get("EMAIL_NOTIFICATION_ID"),
            MESSAGE_AR = logData.get("MESSAGE_AR"),
            REQUEST_ID = logData.get("REQUEST_ID"),
            PAYLOAD = logData.get("PAYLOAD"),
            STATUS = logData.get("STATUS"),
        )
        
        db.add(notificationLog)
        db.commit()
        db.refresh(notificationLog)

    except Exception as e:
        db.rollback()
        raise customException("Error while inserting notification logs")
    finally:
        db.close()

def listenNotificationLogs():
    redis_client = redisConnect()
    pubsub = redis_client.pubsub()
    pubsub.subscribe("NOTIFICATION")

    print("Listening for Notification Logs...")

    for message in pubsub.listen():
        if message and message['type'] == "message":
            logData = json.loads(message["data"])
            saveNotificationLogsToDB(logData)
