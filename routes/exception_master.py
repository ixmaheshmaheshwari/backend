from fastapi import APIRouter, Request, Response, Depends
from controllers.exception_master_controller import fetchAndSearchExceptionMaster, createException, updException, deleteException, fetchParticularException
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate

exceptionMasterRouter = APIRouter(prefix="/exceptionmaster")

@exceptionMasterRouter.get("/ExceptionMaster")
async def fetchAllExceptions(request: Request, res : Response, pageNumber : int = 0, pageSize : int = 10, search : str = '', id : int = None, db : Session = Depends(getDB)):
    if(id):
        result = fetchParticularException(db, request, res, id)
    else:
        skip = (pageNumber) * pageSize
        result = fetchAndSearchExceptionMaster(db, request, res, skip, pageSize, search)
    return result

@exceptionMasterRouter.post("/ExceptionMaster")
async def addException(exceptionMaster : admin_schemas.IXExceptionMaster, response : Response, db : Session = Depends(getDB), user : str = Depends(authenticate)):
    request = exceptionMaster.dict()
    request['createdBy'] = user
    result = createException(db, response, request)
    return result

@exceptionMasterRouter.put("/ExceptionMaster")
async def updateException(id : int, exceptionMasterPayload : Request, response : Response, db : Session = Depends(getDB), user : str = Depends(authenticate)):
    request = await exceptionMasterPayload.json()
    request['updatedBy'] = user
    result = updException(db, response, request, id)
    return result

@exceptionMasterRouter.delete("/ExceptionMaster")
async def removeException(id : str, response : Response, db : Session = Depends(getDB)):
    result = deleteException(db, response, id)
    return result