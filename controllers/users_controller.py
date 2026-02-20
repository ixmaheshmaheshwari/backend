from datetime import datetime
from managers import ldap_manager, queries, raw_queries
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException
from models import admin_models
from utils.response_formatter import (
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)
from fastapi.encoders import jsonable_encoder
from sqlalchemy import and_, text

def fetchAndSearchUserDetails(db, request, response, skip, limit, search):
    try:
        non_ldap_user = (admin_models.IXUserDetails.SOURCE != "LDAP")
        search_filer = admin_models.IXUserDetails.USER_ID.contains(search) if search else True
        payload = and_(non_ldap_user, search_filer)
        #payload = (admin_models.IXUserDetails.USER_ID.contains(search))
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXUserDetails, skip, limit, payload, admin_models.IXUserDetails.UPDATED_ON)
        count = queries.getCount(db, admin_models.IXUserDetails, payload)
        
        # Calculate pagination info
        page = (skip // limit) + 1 if limit > 0 else 1
        page_size = limit if limit > 0 else count

        # Add roles to each user
        for user in result:
            user_id = user.get('userId')
            if user_id:
                roles_result = raw_queries.fetchUserRoles(db, user_id)
                # roles_result is a list of dicts with 'name' key
                roles_list = [role.get('name') for role in roles_result if role.get('name')]
                user['roles'] = roles_list
                # user['roles_str'] = ','.join(roles_list)
            else:
                user['roles'] = []
                # user['roles_str'] = ''

        return JSONResponse(
            content=paginated_response(
                data=jsonable_encoder(result),
                total_count=count,
                page=page,
                page_size=page_size,
                message="Success"
            ),
            media_type="application/json",
            status_code=200
        )
    except Exception as error:
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            media_type="application/json",
            status_code=500
        )
   
def fetchUser(conn, request, response, uid):
    try:
        result = ldap_manager.getParticularUser(conn, uid)
        if isinstance(result, HTTPException):
            return JSONResponse(
                content=not_found_response(
                    resource_type="User"
                ),
                status_code=404
            )
        return JSONResponse(
            content=success_response(
                data=result,
                message="User details fetched from LDAP"
            ),
            status_code=200
        )
    except Exception as error:
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            status_code=500
        )

def fetchAllLDAPUsers(conn, request, response, search):
    try:
        result = ldap_manager.getAllUsers(conn,search)
        return JSONResponse(
            content=success_response(
                data=result,
                message="All LDAP users fetched"
            ),
            status_code=200
        )
    except Exception as error:
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            status_code=500
        )

def get_user(db, user_id):
    try:
        users = queries.fetchWithConditions(db,admin_models.IXUserDetails, None, (admin_models.IXUserDetails.USER_ID == user_id))
        if not users:
            return JSONResponse(content=not_found_response(resource_type="User"), status_code=404)
        user=None
        if type(users) == list:
            user = users[0]
        else:
            user = users
        # user = db.query(admin_models.IXUserDetails).filter(admin_models.IXUserDetails.USER_ID == user_id).first()
        roles_result = raw_queries.fetchUserRoles(db, user_id)
                # roles_result is a list of dicts with 'name' key
        roles_list = [role.get('name') for role in roles_result if role.get('name')]
        user['roles'] = roles_list
        user_data = jsonable_encoder(user)

        return JSONResponse(content=success_response(data=user_data, message="User fetched successfully"), status_code=200)
    except Exception as error:
        return JSONResponse(content=server_error_response(message="Internal server error", error_details=str(error)), status_code=500)

def fetchUsersByUserType(db, userType):
    try:
        users = queries.fetchWithConditions(db,admin_models.IXUserDetails, None, (admin_models.IXUserDetails.DIRECTORY_TYPE == userType))
        if not users:
            return JSONResponse(content=not_found_response(resource_type="User"), status_code=404)
        
        newlist=[]
        # Add roles to each user
        for user in users:
            user_id = user.get('userId')
            if user_id:
                roles_result = raw_queries.fetchUserRoles(db, user_id)
                # roles_result is a list of dicts with 'name' key
                roles_list = [role.get('name') for role in roles_result if role.get('name')]
                user['roles'] = roles_list
                # user['roles_str'] = ','.join(roles_list)
            else:
                user['roles'] = []
                # user['roles_str'] = ''
            newlist.append(user)

        # usersList=[]
        # if type(users) == list:
        #     for user in users:
        #         user_data = jsonable_encoder(user)
        #         usersList.append(user_data)
        # else:
        #     usersList = jsonable_encoder(users)

        return JSONResponse(content=success_response(data=newlist, message="User fetched successfully"), status_code=200)
    except Exception as error:
        return JSONResponse(content=server_error_response(message="Internal server error", error_details=str(error)), status_code=500)

def fetchUsersByFilter(db, filters):
    try:
        # payload = generateFilterPayload(filters)
        payload = queries.build_or_filter_ilike(admin_models.IXUserDetails,filters)
        users = queries.fetchWithConditions(db,admin_models.IXUserDetails, None, (payload))
        if not users:
            return JSONResponse(content=not_found_response(resource_type="User"), status_code=201)
        
        newlist=[]
        # Add roles to each user
        for user in users:
            user_id = user.get('userId')
            if user_id:
                roles_result = raw_queries.fetchUserRoles(db, user_id)
                # roles_result is a list of dicts with 'name' key
                roles_list = [role.get('name') for role in roles_result if role.get('name')]
                user['roles'] = roles_list
                # user['roles_str'] = ','.join(roles_list)
            else:
                user['roles'] = []
                # user['roles_str'] = ''
            newlist.append(user)

        return JSONResponse(content=success_response(data=newlist, message="User fetched successfully"), status_code=200)
    except Exception as error:
        return JSONResponse(content=server_error_response(message="Internal server error", error_details=str(error)), status_code=500)

def createUser(db, payload):
    try:
        # Generate unique USER_ID if not provided
        if not payload.get('userId') and payload.get('directoryType') == 'EXTERNAL':
            count = queries.getMaxNVarCharId(db, admin_models.IXUserDetails, "USER_ID", "EXT_")
            new_user_id = f"EXT_{count}"
            payload['userId'] = new_user_id
        if 'userId' not in payload:
            return JSONResponse(content=error_response(errors="userId not found", message="userId not found", status_code="201"), status_code=201)
        exist = db.query(admin_models.IXUserDetails).filter(admin_models.IXUserDetails.USER_ID == payload['userId']).first()
        if exist:
            return JSONResponse(content=error_response(errors=f"User {payload['userId']} already exist", message=f"User {payload['userId']} already exist", status_code="201"), status_code=201)
        payload['fullName'] = ((payload['firstName'] or "" ) + " " + (payload['lastName'] or "")).strip()
        payload['fullNameAr'] = ((payload['firstNameAr'] or "") + " " + (payload['lastNameAr'] or "")).strip()
        if payload.get('directoryType') == 'INTERNAL' and payload.get('source') != 'LDAP':
            payload['password'] = 'MTIz'
            payload['directoryType']='EXTERNAL'
        result = queries.createSingleEntry(db, payload, admin_models.IXUserDetails)
        if result['status']:
            deptLevelData=getDeptLevelData(db,result['object'])
            if deptLevelData:
                userId=result.get('object').get('userId')
                deptUserPayload={
                    "deptId":deptLevelData[0].get('deptId'),
                    "levelId":deptLevelData[0].get('id'),
                    "userId":userId,
                    "updatedBy":result.get('object').get('createdBy'),
                    "updatedDate":datetime.utcnow(),
                    "isActive":True
                }
                db.add(admin_models.DepartmentUsers(**deptUserPayload))
                db.commit()
       
            return JSONResponse(content=created_response(data=result.get('object'), entity_name="User"), status_code=201)
        else:
            db.rollback()
            return JSONResponse(content=error_response(errors="Failed to create user", message="User creation failed", status_code="201"), status_code=201)
    except Exception as error:
        db.rollback()
        return JSONResponse(content=server_error_response(message="Internal server error", error_details=str(error)), status_code=500)
 
def updateUser(db,  payload,user_id):
    try:
        check = db.query(admin_models.IXUserDetails).filter(admin_models.IXUserDetails.USER_ID == user_id).first()
        payload['fullName'] = ((payload['firstName'] or "" ) + " " + (payload['lastName'] or "")).strip()
        payload['fullNameAr'] = ((payload['firstNameAr'] or "") + " " + (payload['lastNameAr'] or "")).strip()
 
        if not check:
            return JSONResponse(content=not_found_response(resource_type="User"), status_code=404)
        result = queries.updateSingleEntry(db, admin_models.IXUserDetails, payload, admin_models.IXUserDetails.USER_ID, user_id)
        if result:
            return JSONResponse(content=updated_response(data={"user_id": user_id}, entity_name="User"), status_code=200)
        else:
            return JSONResponse(content=not_found_response(resource_type="User"), status_code=404)
    except Exception as error:
        db.rollback()
        return JSONResponse(content=server_error_response(message="Internal server error", error_details=str(error)), status_code=500)
   
def fetchDeptUserRoleData(db, user_id):
    try:
        data = raw_queries.DeptUserData(db, user_id)
 
        return JSONResponse(content=success_response(data=data, message="Department information fetched successfully"),status_code=200)
   
    except Exception as error:
        return JSONResponse(content=server_error_response(message="Internal server error", error_details=str(error)), status_code=500)
 
def removeUserRole(db, user_id, payload):
    try:
        role_ids = []
        if "roleID" in payload:
            if isinstance(payload["roleID"], list):
                role_ids.extend(payload["roleID"])
            else:
                role_ids.append(payload["roleID"])
 
        role_ids = list(set(role_ids))
        deleted_roles = []
        for role_id in role_ids:
            user_role = db.query(admin_models.IXUserRole).filter(admin_models.IXUserRole.USER_ID == user_id, admin_models.IXUserRole.ROLE_ID == role_id).first()
            if user_role:
                db.delete(user_role)
                deleted_roles.append(role_id)
        db.commit()
        return JSONResponse(
            content=success_response(data={"deletedRoles": deleted_roles}, message = "Roles processed successfully"), status_code=200)
           
    except Exception as error:
        db.rollback()
        return JSONResponse(content=server_error_response(message="Internal server error", error_details=str(error)), status_code=500)
   
 
def getDeptLevelData(db,user):
    print(user)
    query=text('''
 
select dl.DEPT_ID as deptId,dl.ID as id from
DEPARTMENT_LEVELS dl
left join LEVELS_MASTER lm on lm.ID = dl.LEVEL_ID
left join DEPARTMENT_MASTER dm on dl.DEPT_ID = dm.ID
where dm.NAME_EN ='TAQA-WS' and lm.LEVEL_CODE='RAI'
               ''')
 
   
    result=db.execute(query).mappings().fetchall()
    checkQuery = text('''
    SELECT COUNT(*) FROM DEPARTMENT_USERS
    WHERE DEPT_ID = :dept_id
      AND LEVEL_ID = :level_id
      AND USER_ID = :user_id
''')
 
    dept_id = result[0].deptId
    level_id = result[0].id
 
    checkResult = db.execute(
        checkQuery,
        {"dept_id": dept_id, "level_id": level_id, "user_id": user["userId"]}
    ).scalar()
    if checkResult != 0:
        return None
    return result