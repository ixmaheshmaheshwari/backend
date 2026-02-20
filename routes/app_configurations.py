from fastapi import APIRouter, Request, Response, Depends
from controllers.app_config_controller import fetchAndSearchAppConfig, fetchAppConfigViaInterface, updAppConfig, deleteAppConfig, createAppConfiguration
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user

appConfigRouter = APIRouter(prefix="/appconfig")

@appConfigRouter.get("/AppConfiguration")
async def fetchAppConfigAtLanding(request: Request, res : Response, interfaceId : int = None, pageNumber : int = 0, pageSize : int = 10, search : str = '', db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    skip = (pageNumber) * pageSize
    if(interfaceId):
        result = fetchAppConfigViaInterface(db, request, res, interfaceId, search, pageSize, skip)
    else:
        result = fetchAndSearchAppConfig(db, request, res, skip, pageSize, search)
    return result

@appConfigRouter.post("/AppConfiguration")
async def addAppconfig(appconfig : admin_schemas.IXAppConfiguation, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    request = appconfig.dict()
    request['createdBy'] = user
    result = createAppConfiguration(db, response, request)
    return result

@appConfigRouter.patch("/AppConfiguration/{id}")
async def updateAppConfig(id : int, appconfigPayload : admin_schemas.IXAppConfiguation, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    request = appconfigPayload.dict(exclude={"id", "ID"})
    print("-----------------",request, id)
    request['updatedBy'] = user
    result = updAppConfig(db, response, request, id)
    return result

@appConfigRouter.delete("/AppConfiguration/{id}")
async def removeAppConfig(id : int, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    result = deleteAppConfig(db, response, id)
    return result