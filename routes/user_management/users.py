from fastapi import APIRouter, Request, Response, Depends
from controllers.users_controller import fetchUser, fetchAllLDAPUsers, get_user, updateUser, createUser, \
    fetchAndSearchUserDetails, fetchUsersByUserType , fetchUsersByFilter,  fetchDeptUserRoleData, removeUserRole
from schemas  import admin_schemas
from utils.auth_decode import authenticate,get_current_user
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from connections.ldap_connection import ldapConnect
from ldap3 import Connection

usersRouter = APIRouter(prefix="/user")

@usersRouter.get("/Users")
async def readUsers(request: Request, res: Response,   userType: str = None, pageNumber : int = 0, 
                    pageSize : int = 10, search : str = '', userId : str = None, emailId:str= None,  
                    name:str=None , phone:str=None , nationality:str=None , address:str=None , source:str=None,
                    conn: Connection = Depends(ldapConnect), db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    # response = get_user(db, request, res)
    paylaodobj={}
    if userType:
        paylaodobj['DIRECTORY_TYPE']=userType
    if source:
        paylaodobj['SOURCE']=source
    if userId:
        paylaodobj['USER_ID']=userId
    if emailId:
        paylaodobj['PERSON_EMAIL,EMAIL_ID']=emailId
    if name:
        paylaodobj['FULL_NAME,FULL_NAME_AR']=name
    if phone:
        paylaodobj['CONTACT_NUMBER,PERSON_NUMBER']=phone
    if nationality:
        paylaodobj['NATIONALITY_EN,NATIONALITY_AR']=nationality
    if address:
        paylaodobj['ADDRESS,ADDRESS_AR']=address
    if len(paylaodobj)>0:
        result = fetchUsersByFilter(db, paylaodobj)
    else:
        skip = (pageNumber) * pageSize
        result = fetchAndSearchUserDetails(db, request, res, skip, pageSize, search)
    # else : 
    #     result = fetchUsersByUserType(db, userType)

    return result


    return response

@usersRouter.post("/Users")
async def readUsers(request: admin_schemas.IXUserDetails, res: Response, conn: Connection = Depends(ldapConnect), db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    userRequest =  request.dict()
    userRequest['createdBy'] = user
    response = createUser(db, userRequest)
    return response


@usersRouter.patch("/Users/{id}")
async def readUsers( id: str , request: admin_schemas.IXUserDetails, res: Response, conn: Connection = Depends(ldapConnect), db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    userRequest =  request.dict()
    userRequest['updatedBy'] = user
    response = updateUser(db, userRequest, id)
    return response


@usersRouter.get("/LDAPusers")
async def getLDAPUserList(request: Request, res: Response, uid: str = None, search:str=None, conn: Connection = Depends(ldapConnect), user : str = Depends(get_current_user)):
    if(uid):
        response = fetchUser(conn, request, res, uid)
        if type(response)==list and len(response)>0:
            response=response[0]
    else:
        response = fetchAllLDAPUsers(conn, request, res, search)
    return response

@usersRouter.get("/Users/{user_id}")
async def getUser(user_id: str, db: Session = Depends(getDB), user : str = Depends(get_current_user)):
    return get_user(db, user_id)

@usersRouter.get("/dept-user/{user_id}")
async def getDeptUserRoleInfo(user_id: str, db: Session=Depends(getDB), user: str=Depends(get_current_user)):
    return fetchDeptUserRoleData(db, user_id)

@usersRouter.patch("/delete-Role/{user_id}")
async def deassignUserRole(user_id: str, request: Request, res: Response, db: Session=Depends(getDB), user: str=Depends(get_current_user)):
    payload = await request.json()
    return removeUserRole(db, user_id, payload)

