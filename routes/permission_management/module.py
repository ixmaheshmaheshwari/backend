from fastapi import APIRouter, Request, Response, Depends
from controllers.permission_man_controller.module_controller import createModule, updModule, updateModuleOrderEntry
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import get_current_user

innerModuleRouter = APIRouter(prefix="/module")

@innerModuleRouter.post("/Module")
async def addModule(moduleConfig : admin_schemas.IXModule, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    request = moduleConfig.dict()
    result = createModule(db, response, request)
    return result

@innerModuleRouter.patch("/Module/{id}")
async def updateModule(id : int, moduleConfig : admin_schemas.IXModule, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    request = moduleConfig.dict()
    print('request',request)
    result = updModule(db, response, request, id)
    return result

@innerModuleRouter.post("/ModuleOrder")
async def updateModuleOrder(payload: dict, response: Response, db: Session = Depends(getDB)):
    result = updateModuleOrderEntry(db, response, payload)
    return result