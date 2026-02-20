from fastapi import APIRouter, Request, Response, Depends, Form
from controllers.email_template_controller import fetchAndSearchEmailTemplates, fetchParticularEmailTemplate, createEmailTemplate, updateEmailTemplate
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user

emailTemplateMasterRouter = APIRouter(prefix="/emailtemplate")

@emailTemplateMasterRouter.get("/EmailTemplate")
async def fetchAllEmailTemplates(request: Request, res : Response, pageNumber : int = 0, pageSize : int = 10, search : str = '', id : int = None, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    if(id):
        result = fetchParticularEmailTemplate(db, request, res, id)
    else:
        skip = (pageNumber) * pageSize
        result = fetchAndSearchEmailTemplates(db, request, res, skip, pageSize, search)
    return result

@emailTemplateMasterRouter.post("/EmailTemplate")
async def addEmailTemplate(response : Response, emailTemplateMaster : admin_schemas.IXEmailTemplateMaster, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    request = emailTemplateMaster.dict()
    request['createdBy'] = user
    result = createEmailTemplate(db, response, request)
    return result

@emailTemplateMasterRouter.patch("/EmailTemplate/{id}")
async def updateEmailTemplates(id : int, response : Response, emailTemplateMaster : admin_schemas.IXEmailTemplateMaster, db : Session = Depends(getDB),user : str = Depends(get_current_user)):
    # request.pop('id')
    request = emailTemplateMaster.dict()
    request['updatedBy'] = user
    result = updateEmailTemplate(db, response, request, id)
    return result