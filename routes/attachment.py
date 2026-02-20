from fastapi import APIRouter, Request, Response, Depends, Form
from controllers.attachment_controller import uploadFileAsAttachment, deleteFileAsAttachment, downloadFile
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user

attachmentInfoRouter = APIRouter(prefix="/attachment")

@attachmentInfoRouter.post("/Attachment")
async def addAttachmentAndInfo(response : Response, request : admin_schemas.IXAttachmentInfo, db : Session = Depends(getDB), user: str = Depends(get_current_user)):
    result = await uploadFileAsAttachment(db, request.dict(), response, user)
    return result


@attachmentInfoRouter.delete("/Attachment")
async def removeAttachmentAndInfo(request : Request, response : Response, id : str, source: str = None,db : Session = Depends(getDB), user: str = Depends(get_current_user)):
    result = deleteFileAsAttachment(db, request, response, id, source)
    return result

@attachmentInfoRouter.get("/Attachment")
async def downloadAttachment(request : Request, response : Response, id : str, db : Session = Depends(getDB), user: str = Depends(get_current_user)):
    result = downloadFile(db, request, response, id)
    return result