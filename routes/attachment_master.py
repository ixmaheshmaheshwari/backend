from fastapi import APIRouter, Request, Response, Depends
from controllers.attachment_master_controller import fetchAttachmentMaster, createAttachmentMaster, updateAttachmentMasterData
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user

attachmentMasterRouter = APIRouter(prefix="/attachmentmaster")

@attachmentMasterRouter.get("/AttachmentMaster")
async def getAllAttachmentMaster(request: Request, res : Response, pageNumber : int = 0, pageSize : int = 10, search : str = '', db : Session = Depends(getDB), user: str = Depends(get_current_user)):
    skip = (pageNumber) * pageSize
    result = fetchAttachmentMaster(db, request, res, skip, pageSize, search)
    return result

@attachmentMasterRouter.post("/AttachmentMaster")
async def addAttachmentMaster(request : admin_schemas.IXAttachmentMaster, response : Response, db : Session = Depends(getDB), user: str = Depends(get_current_user)):
    payload = request.dict()
    payload['createdBy'] = user
    payload['status'] = 1
    
    

    result = createAttachmentMaster(db, response, payload)
    return result

@attachmentMasterRouter.patch("/AttachmentMaster/{id}")
async def updateAttachmentMaster(id : str, request : admin_schemas.IXAttachmentMaster, response : Response, db : Session = Depends(getDB), user: str = Depends(get_current_user)):
    payload = request.dict()
    payload['updatedBy'] = user
    result = updateAttachmentMasterData(db, response, payload, id)
    return result