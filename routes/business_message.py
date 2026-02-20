from datetime import datetime
from fastapi import APIRouter, Request, Response, Depends
from controllers.business_message_controller import fetchBusinessMessages, createBusinessMessage, updateBusinessMessage, deleteBusinessMessage
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user

BMRouter = APIRouter(prefix="/businessmessage")

@BMRouter.get("/BusinessMessage")
async def getAllBM(request: Request, res : Response, interfaceId : int, pageNumber : int = 0, pageSize : int = 0, search : str = '', db : Session = Depends(getDB), user:str=Depends(get_current_user)):
    skip = (pageNumber) * pageSize
    result = fetchBusinessMessages(db, request, res, skip, pageSize, search, interfaceId)
    return result

@BMRouter.post("/BusinessMessage")
async def addBM(
    request: admin_schemas.IXBusinessMessages,
    response: Response,
    db: Session = Depends(getDB),
    user:str=Depends(get_current_user)
):
    try:
        payload = request.dict()
        payload['createdBy'] = user
        payload['createdOn'] = datetime.now()
        payload['updatedBy'] = user
        payload['updatedOn'] = datetime.now()
        return createBusinessMessage(db, response, payload)
    except Exception as e:
        print(f"error",e)

@BMRouter.patch("/BusinessMessage")
async def updBM(id : int, request : admin_schemas.IXBusinessMessages, response : Response, db : Session = Depends(getDB),  user:str=Depends(get_current_user)):    
    bmRequest = request.dict()   
    bmRequest['updatedBy'] = user      
    bmRequest['updatedOn']=datetime.now()    
    result = updateBusinessMessage(db, response, bmRequest, id)   
    return result

@BMRouter.delete("/BusinessMessage")
async def removeBM(id : str, response : Response, db : Session = Depends(getDB), user:str=Depends(get_current_user)):
    result = deleteBusinessMessage(db, response, id)
    return result
