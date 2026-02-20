from fastapi import APIRouter, Request, Response, Depends
from controllers.dynamic_form_controller import createDynamicForm, fetchParticularDynamicForm, fetchAllDynamicForms, updateDynamicForm
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate

dynamicFormRouter = APIRouter(prefix="/dynamicform")

@dynamicFormRouter.get("/DynamicForm")
async def getAllDynamicForms(request: Request, res : Response, limit : int = 10, search : str = '', page : int = 1, id : str = None, version : int = None, db : Session = Depends(getDB)):
    if(id and version):
        result = fetchParticularDynamicForm(db, request, res, id, version)
    else:
        skip = (page - 1) * limit
        result = fetchAllDynamicForms(db, res, search, limit, skip)
    return result

@dynamicFormRouter.get("/SpecificDynamicForm")
async def getParticularDynamicForm(request: Request, res : Response, version : int, id : str, db : Session = Depends(getDB)):
    result = fetchParticularDynamicForm(db, request, res, id, version)
    return result

@dynamicFormRouter.post("/DynamicForm")
async def addDynamicForm(dynamicForm : admin_schemas.IXDynamicFormSchema, response : Response, db : Session = Depends(getDB), user : str = Depends(authenticate)):
    request = dynamicForm.dict()
    request['createdBy'] = user
    result = createDynamicForm(db, response, request)
    return result

@dynamicFormRouter.put("/DynamicForm")
async def updDynamicForm(id : str, dynamicFormPayload : admin_schemas.IXDynamicFormSchema, response : Response, db : Session = Depends(getDB), user : str = Depends(authenticate)):
    request = dynamicFormPayload.dict()
    request['updatedBy'] = user
    result = updateDynamicForm(db, response, request, id)
    return result

# @dynamicFormRouter.delete("/DynamicForm")
# async def removeInterface(id : str, response : Response, db : Session = Depends(getDB)):
#     result = deleteInterface(db, response, id)
#     return result