from fastapi import APIRouter, Request, Response, Depends
from controllers.permission_man_controller.menu_controller import fetchMenuOnLanding, createMenu, patchMenuEntry, fetchModuleViaMenu, deleteMenuEntry
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user

innerMenuRouter = APIRouter(prefix="/menu")

@innerMenuRouter.get("/Menu")
async def getMenuOnLanding(request: Request, res : Response, pageNumber : int = 0, pageSize : int = 10, search : str = '', db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    skip = (pageNumber) * pageSize
    result = fetchMenuOnLanding(db, request, res, skip, pageSize, search)
    return result

@innerMenuRouter.post("/Menu")
async def addMenu(menuConfig : admin_schemas.IXMenu, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    request = menuConfig.dict()
    request['createdBy'] = user
    result = createMenu(db, response, request)
    return result

# @innerMenuRouter.put("/Menu")
# async def updateMenu(id : int, menuConfigPayload : admin_schemas.IXMenu, response : Response, db : Session = Depends(getDB), user : str = Depends(authenticate)):
#     request = menuConfigPayload.dict()
#     request['updatedBy'] = user
#     result = updMenu(db, response, request, id)
#     return result

@innerMenuRouter.patch("/Menu")
async def patchMenu(id: int, menuConfigPayload: admin_schemas.IXMenu, response: Response, db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    request = menuConfigPayload.dict()
    request['updatedBy'] = user  # Automatically track who updated it
    result = patchMenuEntry(db, response, request, id)
    return result

@innerMenuRouter.get("/Menu/{id}")
async def getModuleDetailsViaMenu(id : int, request: Request, res : Response, db : Session = Depends(getDB), user: str = Depends(get_current_user)):
    
    result = fetchModuleViaMenu(db, res, id,None)
    return result

@innerMenuRouter.get("/MenuByRole/{id}")
async def getModuleDetailsViaMenu(id : int, request: Request, res : Response, db : Session = Depends(getDB), user: str = Depends(get_current_user)):
    
    result = fetchModuleViaMenu(db, res, id,user)
    return result


@innerMenuRouter.delete("/Menu/{id}")
async def deleteMenu(id: int, response: Response, db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    result = deleteMenuEntry(db, response, id)
    return result
