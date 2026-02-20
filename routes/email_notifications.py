from fastapi import APIRouter, Request, Response, Depends
from controllers.email_notif_controller import fetchAndSearchEmailNotifications, fetchParticularEmailNotifications, createEmailNotification, updEmailNotification, deleteEmailNotification
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user

emailNotifMasterRouter = APIRouter(prefix="/emailnotifications")

@emailNotifMasterRouter.get("/EmailNotifications")
async def fetchAllEmailNotifi(request: Request, res : Response, id : int = None, interfaceId : int = None, pageNumber : int = 0, pageSize : int = 10, search : str = '', db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    if(id):
        result = fetchParticularEmailNotifications(db, request, res, id, interfaceId)
    else:
        skip = (pageNumber) * pageSize
        result = fetchAndSearchEmailNotifications(db, request, res, skip, pageSize, search, interfaceId)
    return result

@emailNotifMasterRouter.post("/EmailNotifications")
async def addEmailNotif(emailNotif : admin_schemas.IXEmailNotificatons, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    request = emailNotif.dict()
    request['createdBy'] = user
    result = createEmailNotification(db, response, request)
    return result

@emailNotifMasterRouter.patch("/EmailNotifications/{id}")
async def updateEmailNotif(id : int, emailNotif : Request, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    request = await emailNotif.json()
    request['updatedBy'] = user
    result = updEmailNotification(db, response, request, id)
    return result

@emailNotifMasterRouter.delete("/EmailNotifications/{id}")
async def removeEmailNotif(id : int, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    result = deleteEmailNotification(db, response, id)
    return result