from fastapi import APIRouter, Request, Response, Depends
from controllers.interface_master_controller import fetchAndSearchInterfaceMaster, createInterface, updInterface, deleteInterface, fetchInterfaceByID
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user
from utils.general_helpers import map_camelcase_to_snakecase

interfaceMasterRouter = APIRouter(prefix="/interfacemaster")

@interfaceMasterRouter.get("/InterfaceMaster")
async def fetchAllInterfaces(request: Request, res : Response, pageNumber : int = 0, pageSize : int = 0, search : str = '', id : int = None, db : Session = Depends(getDB),user : str = Depends(get_current_user)):
    if(id):
        result = fetchInterfaceByID(db, request, res, id)
    else:
        skip = (pageNumber) * pageSize
        result = fetchAndSearchInterfaceMaster(db, request, res, skip, pageSize, search)
    return result

@interfaceMasterRouter.post("/InterfaceMaster")
async def addInterface(interfaceMaster : admin_schemas.IXInterfaceMasterSchema, response : Response, db : Session = Depends(getDB),user : str = Depends(get_current_user)):
    request = interfaceMaster.dict()
    request['createdBy'] = user
    result = createInterface(db, response, request)
    return result

@interfaceMasterRouter.patch("/InterfaceMaster/{id}")
async def updateInterface(id : int, interfaceMasterPayload : Request, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    request = await interfaceMasterPayload.json()
    request['updatedBy'] = user
    request.pop('id')
    result = updInterface(db, response, request, id)
    return result

@interfaceMasterRouter.delete("/InterfaceMaster")
async def removeInterface(id : str, response : Response, db : Session = Depends(getDB),user : str = Depends(get_current_user)):
    result = deleteInterface(db, response, id)
    return result