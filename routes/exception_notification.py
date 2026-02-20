from fastapi import APIRouter, Request, Response, Depends
from controllers.exception_notification_controller import fetchAndSearchExceptionNotification, createExceptionNotification, updateExceptionNotification, deleteExceptionNotification
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user

exceptionNotificationRouter = APIRouter(prefix="/exceptionnotification")

@exceptionNotificationRouter.get("/ExceptionNotification")
async def fetchAllExceptionsNotif(request: Request, res : Response, interfaceId : int, pageNumber : int = 0, pageSize : int = 10, search : str = '', db : Session = Depends(getDB),user : str = Depends(get_current_user)):
    skip = (pageNumber) * pageSize
    result = fetchAndSearchExceptionNotification(db, request, res, skip, pageSize, search, interfaceId)
    return result

# @exceptionNotificationRouter.get("/ExceptionNotification")
# async def getParticularException(request: Request, res : Response, id : int, db : Session = Depends(getDB)):
#     result = fetchParticularException(db, request, res, id)
#     return result

# @exceptionNotificationRouter.post("/ExceptionNotification")
# async def addExceptionNotif(exceptionNotif : admin_schemas.IXExceptionNotification, response : Response, db : Session = Depends(getDB), user : str = Depends(authenticate)):
#     request = exceptionNotif.dict()
#     request['LAST_UPDATED_BY'] = user
#     result = createExceptionNotification(db, response, request)
#     return result

# @exceptionNotificationRouter.put("/ExceptionNotification")
# async def updateExceptionNotif(id : int, exceptionNotif : admin_schemas.IXExceptionNotification, response : Response, db : Session = Depends(getDB), user : str = Depends(authenticate)):
#     request = exceptionNotif.dict()
#     request['LAST_UPDATED_BY'] = user
#     result = updExceptionNotification(db, response, request, id)
#     return result

# @exceptionNotificationRouter.delete("/ExceptionNotification")
# async def removeExceptionNotif(id : str, response : Response, db : Session = Depends(getDB)):
#     result = deleteExceptionNotification(db, response, id)
#     return result