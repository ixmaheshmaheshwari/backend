from fastapi import APIRouter, Request, Response, Depends
from controllers.sms_notification_controller import fetchSMSNotif, createSMSNotif, updSMSNotif, fetchSMSParticularNotif
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user

SMSRouter = APIRouter(prefix="/smstemplate")

@SMSRouter.get("/SmsTemplate")
async def fetchAllSMS(request: Request, res : Response, pageNumber : int = 0, pageSize : int = 10, search : str = '', id : int = None, db : Session = Depends(getDB), user: str = Depends(get_current_user)):
    if(id):
        result = fetchSMSParticularNotif(db, request, res, id)
    else:
        skip = (pageNumber) * pageSize
        result = fetchSMSNotif(db, request, res, skip, pageSize, search)
    return result

@SMSRouter.post("/SmsTemplate")
async def addSMSNotif(smsSchema : admin_schemas.IXSMSTemplates, response : Response, db : Session = Depends(getDB), user: str = Depends(get_current_user)):
    request = smsSchema.dict()
    request['createdBy'] = user
    result = createSMSNotif(db, response, request)
    return result

@SMSRouter.patch("/SmsTemplate/{id}")
async def updateSMSNotif(id : int, smsPayload : admin_schemas.IXSMSTemplates, response : Response, db : Session = Depends(getDB), user: str = Depends(get_current_user)):
    request = smsPayload.dict()
    request['updatedBy'] = user
    request.pop('id')
    result = updSMSNotif(db, response, request, id)
    return result