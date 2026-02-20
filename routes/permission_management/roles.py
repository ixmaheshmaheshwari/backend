from fastapi import APIRouter, Request, Response, Depends
from controllers.permission_man_controller.module_controller import createModule, updModule
from controllers.permission_man_controller.roles_controller import getPermissionsByMenyRoleIdSql, createRolePermission, deleteRolePermission
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import get_current_user

innerRolePermissionRouter = APIRouter(prefix="/roles")

@innerRolePermissionRouter.get("/PermByMenuAndRole")
async def getPermissionByMenuAndRoleRoute(menuId: int, roleId: str, response: Response, db: Session = Depends(getDB), user : str = Depends(get_current_user)):
    print('menuId', menuId , roleId)
    result = getPermissionsByMenyRoleIdSql(db, menuId, roleId)
    return result

@innerRolePermissionRouter.post("/AddRolePermission")
async def addRolePermission(request : admin_schemas.IXRolePermission, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    request = request.dict()
    result = createRolePermission(db,  request)
    return result

@innerRolePermissionRouter.post("/DeleteRolePermission")
async def addRolePermission(request : admin_schemas.IXRolePermission, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    request = request.dict()
    result = deleteRolePermission(db,  request)
    return result
