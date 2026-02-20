from fastapi import APIRouter, Request, Response, Depends
from controllers.notification_logs_controller import fetchAllNotificationLogs
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from datetime import datetime

from utils.auth_decode import get_current_user

notificationLogsRouter = APIRouter(prefix="/notificationLogs")

@notificationLogsRouter.get("/NotificationLogs")
async def getNotificationLogs(request: Request,
                            res : Response,
                            pageNumber : int = 0,
                            pageSize : int = 10,
                            status: str = '',
                            search : str = '',
                            startDate : str = '',
                            endDate : str = '',
                            db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    skip = (pageNumber) * pageSize
    result = fetchAllNotificationLogs(db, request, res, skip, pageSize, search, status, startDate, endDate)
    return result


