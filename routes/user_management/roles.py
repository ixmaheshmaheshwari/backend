import datetime
from fastapi import APIRouter, Request, Response, Depends
from connections.sql_db_connection import getDB
from sqlalchemy.orm import Session
from controllers.role_management_controller import fetchAllRoles, createNewRole, updateRole, deleteRole, fetchRolesByUserTypes,  addAccess,getRolesByUserIdNested,fetchRolesById,getrolesbyuserid,getuserbyroleid
from controllers.role_management_controller import getRolesByUserType, getRolesListByParent, createRoleToRoleMapping, deleteRoleToRoleMapping, fetchUserAvailRoles,createUserToRoleMapping, removeUserFromRoleList
from schemas import admin_schemas
from utils.auth_decode import authenticate,get_current_user
from connections.ldap_connection import ldapConnect
from ldap3 import Connection
from models import admin_models

rolesRouter = APIRouter(prefix="/roles")

@rolesRouter.get("/Roles")
async def getAllRoles(request: Request, res : Response, userType: str = None,  db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    if (userType):
        result = fetchRolesByUserTypes(db, request, res, userType)
    else:
        result = fetchAllRoles(db, request, res)
    return result

@rolesRouter.get("/Roles/{id}")
async def getAllRoles(request: Request, res : Response, id: int = None,  db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    result = fetchRolesById(db, request, res,id)
    return result


@rolesRouter.post("/Roles")
async def addRoles(request : admin_schemas.IXRoles, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    roleRequest =  request.dict()
    roleRequest['createdBy'] = user
    result = createNewRole(db, response, roleRequest)
    return result

# @rolesRouter.put("/Roles")
# async def updateRoles(id : int, request : admin_schemas.IXRoles, response : Response, db : Session = Depends(getDB), user : str = Depends(authenticate)):
#     roleRequest = await request.json()
#     roleRequest['updatedBy'] = user

#     result = updateRole(db, response, roleRequest, id)
#     return result


@rolesRouter.patch("/Roles/{id}")
async def updateRoles(id : int, request : admin_schemas.IXRoles, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    roleRequest =  request.dict()
    roleRequest['updatedBy'] = user

    roleRequest.pop('id')
    result = updateRole(db, response, roleRequest, id)
    return result

@rolesRouter.delete("/Roles")
async def removeRoles(id : str, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    # roleRequest['updatedBy'] = user
    result = deleteRole(db, response, id)
    return result

@rolesRouter.put("/AssignRoles")
async def assignRoles(request : admin_schemas.IXUserRole, response : Response, db : Session = Depends(getDB), conn : Connection = Depends(ldapConnect), user : str = Depends(authenticate)):
    roleRequest = request.dict()
    roleRequest['updatedBy'] = user

    result = addAccess(db, conn, response, roleRequest)
    return result


@rolesRouter.get("/GetAllChildRoles")
async def getAllChildRoles(roleId : str, userType : str, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    result = getRolesByUserType(db,  roleId, userType)
    return result

@rolesRouter.get("/GetChildRolesByParent")
async def getChildRolesByParent(id : str, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    result = getRolesListByParent(db,  id)
    return result


@rolesRouter.post("/AddRoleToRole")
async def addRoleToRole(request:Request, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    roleRequest =  await request.json()
    roleRequest= roleRequest['roleToRole']
    result = createRoleToRoleMapping(db, response,  roleRequest)
    return result

@rolesRouter.post("/AddUserRole")
async def addUserRole(request:Request, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
        roleRequest =  await request.json()
        roleRequest["created_by"]= user
        # roleRequest= roleRequest['userRole']
        # for role in roleRequest:
        #     role['createdBy'] = user
        

        result = createUserToRoleMapping(db, response,  roleRequest)
        return result

@rolesRouter.delete("/deleteRoleToRole/{parentid}")
async def deleteRoleToRole(parentid:int , id:str ,response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):

    result = deleteRoleToRoleMapping(db, parentid,  id)
    return result



@rolesRouter.get("/GetRolesToAddUserRole")
async def getRolesToAddUserRole(userId : str, userType : str,request : Request, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    result = getRolesByUserIdNested(db,userId,userType)
    return result



@rolesRouter.get("/GetAllParentRolesByUserId")
async def getAllParentRolesByUserId(userId : str, request : Request, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    result = fetchUserAvailRoles(db, request, response, userId)
    return result


@rolesRouter.get("/user/{userId}")
async def get_user_by_id(request: Request,response: Response,userId: str,db: Session = Depends(getDB),user: str = Depends(get_current_user)):
    result = getrolesbyuserid(db, request, userId)
    return result

@rolesRouter.get("/userlist/{roleId}")
async def get_users_by_role_id(request: Request, response: Response, roleId: int, db: Session = Depends(getDB), user : str = Depends(get_current_user)):
    result = getuserbyroleid(db, request, roleId)
    return result

@rolesRouter.patch("/userList/deleteUser")
async def remove_user_from_roleList(request: Request, response: Response, db: Session = Depends(getDB), user : str= Depends(get_current_user)):
    body = await request.json()
    userId = body.get("userId")
    roleId = body.get("roleId")
    user_source = body.get("user_source")
    result = removeUserFromRoleList(db, request, userId, roleId, user_source)
    return result