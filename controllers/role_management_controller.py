from managers import queries, raw_queries, ldap_manager
from fastapi.responses import JSONResponse
from models import admin_models
from fastapi.encoders import jsonable_encoder
from services import formatters
from sqlalchemy import text
from utils.response_formatter import (
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)
from utils.general_helpers import map_snakecase_to_camelcase


def fetchAllRoles(db, request, response):
    try:
        result = queries.fetchAll(db, admin_models.IXRoles)
        return JSONResponse(
            content=list_response(
                data=jsonable_encoder(result),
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
    
def fetchUserAvailRoles(db, request, response, user_id):
    try:

        # roles = (
        #         db.query(admin_models.IXRoles)
        #         .join(admin_models.IXUserRole, admin_models.IXRoles.ID == admin_models.IXUserRole.ROLE_ID)
        #         .filter(admin_models.IXUserRole.USER_ID == user_id)
        #         .all()
        #     )
        roles = raw_queries.fetchroleslist(db, request, user_id)
        print("roles", roles)
        mylist= jsonable_encoder(roles)
        newlist = []
        for role in mylist:
            obj  = map_snakecase_to_camelcase(role)
            newlist.append(obj)
        
        return JSONResponse(
            content=success_response(
                data=newlist,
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

def fetchRolesByUserTypes(db, request, response, user_type):
    try:
        roleslist = queries.fetchWithConditions(db, admin_models.IXRoles, "None", (admin_models.IXRoles.USER_TYPE == user_type))
        print(roleslist, 'roleslist')
        return JSONResponse(
            content=success_response(
                data=roleslist,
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
    

def fetchRolesById(db, request, response, role_id):
    try:
        roleslist = queries.fetchWithConditions(db, admin_models.IXRoles, "None", (admin_models.IXRoles.ID == role_id))
        if roleslist and len(roleslist)>0:
            roleslist=roleslist[0]
        return JSONResponse(
            content=success_response(
                data=roleslist,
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
    
def createNewRole(db, response, payload):
    try:
        result = queries.createSingleEntry(db, payload, admin_models.IXRoles)
        if(result['status']):
            return JSONResponse(
                content=created_response(
                    data=result.get('data') , 
                    entity_name="Role"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create role",
                    message="Role creation failed",
                    status_code="500"
                ),
                media_type="application/json",
                status_code=500
            )
    except Exception as error:
        db.rollback()
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            media_type="application/json",
            status_code=500
        )

def createUserToRoleMapping(db, response, payload):
    try:
        user_id = payload["userId"]
        role_ids = payload["roleID"]
        created_by = payload.get("created_by", None)
        new_mappings = set((user_id, role_id) for role_id in role_ids)
        

        # Fetch all existing mappings for these users
        existing_mappings = (
            db.query(admin_models.IXUserRole)
            .filter(admin_models.IXUserRole.USER_ID == user_id)
            .all()
        )
        # Build a set of (userID, roleID) for existing mappings
        existing_mapping_set = set(
            (mapping.USER_ID, mapping.ROLE_ID) for mapping in existing_mappings
        )

        # Find mappings to add (in new_mappings but not in existing_mapping_set)
        to_add_payload = new_mappings - existing_mapping_set


        # Find mappings to remove (in existing_mapping_set but not in new_mappings)
        # to_remove_payload = existing_mapping_set - new_mappings


        to_add_dicts = [{"userId": user_id, "roleId": role_id, "createdBy":created_by} for user_id, role_id in to_add_payload]

        # to_remove_dicts = []
        # for user_id, role_id in to_remove_payload:
        #     if role_id not in to_remove_dicts:
        #         to_remove_dicts.append(role_id)

        if len(to_add_dicts)>0:
            result = queries.createMultipleEntries(db, to_add_dicts, admin_models.IXUserRole)
        db.flush()
        # if len(to_remove_dicts)>0:
        #     deleted = db.query(admin_models.IXUserRole).filter(
        #         admin_models.IXUserRole.USER_ID == user_id,
        #         admin_models.IXUserRole.ROLE_ID.in_(to_remove_dicts)
        #     ).delete(synchronize_session=False)
        #     db.commit()

        return JSONResponse(
            content=created_response(
                data= 'User Roles mapped successfully',
                entity_name="User Roles Mapping"
            ),
            media_type="application/json",
            status_code=201
        )
    except Exception as error:
        db.rollback()
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            media_type="application/json",
            status_code=500
        )


def createRoleToRoleMapping(db, response, payload):
    try:
        newpayload = []
        for role in payload:
            newpayload.append({
                "PARENT_ID" : role['parentId'],
                "CHILD_ID" : role['child']
            })  
        result = queries.createMultipleEntries(db, newpayload, admin_models.IXRoleMap)
        print('Role To Role result ' , result)
        if(result['status']):
            return JSONResponse(
                content=created_response(
                    data=result.get('data') or 'Roles mapped successfully',
                    entity_name="Roles Mapping"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create role",
                    message="Role creation failed",
                    status_code="500"
                ),
                media_type="application/json",
                status_code=500
            )
    except Exception as error:
        db.rollback()
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            media_type="application/json",
            status_code=500
        )


def updateRole(db, response, payload, role_id):
    try:
        payload.pop("ID", None)
        checkUpdate = queries.updateSingleEntry(db, admin_models.IXRoles, payload, admin_models.IXRoles.ID, role_id)
        if(checkUpdate):
            return JSONResponse(
                content=updated_response(
                    data={"id": role_id},
                    entity_name="Role"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Role"
                ),
                media_type="application/json",
                status_code=404
            )
    except Exception as error:
        db.rollback()
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            media_type="application/json",
            status_code=500
        )

def deleteRole(db, response, role_id):
    try:
        resp = queries.removeEntry(db, admin_models.IXRoles, admin_models.IXRoles.ID, role_id)
        if(resp):
            return JSONResponse(
                content=deleted_response(
                    entity_name="Role"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Role"
                ),
                media_type="application/json",
                status_code=404
            )
    except Exception as error:
        db.rollback()
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            media_type="application/json",
            status_code=500
        )


def deleteRoleToRoleMapping(db, parent_id, child_id):
    try:
        map_list = queries.fetchWithConditions(db, admin_models.IXRoleMap, "AND", (admin_models.IXRoleMap.PARENT_ID == parent_id) & (admin_models.IXRoleMap.CHILD_ID == child_id))
        print(type(map_list) , map_list)
        if map_list and type(map_list) == list:
            print(type(map_list[0]))
            map_id = map_list[0]['id']
            resp = queries.removeEntry(db, admin_models.IXRoleMap, admin_models.IXRoleMap.ID, map_id)
            if(resp):
                return JSONResponse(
                    content=deleted_response(
                        entity_name="Role Mapping"
                    ),
                    media_type="application/json",
                    status_code=200
                )
            else:
                return JSONResponse(
                    content=not_found_response(
                        resource_type="Role Mapping"
                    ),
                    media_type="application/json",
                    status_code=404
                )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Role Mapping"
                ),
                media_type="application/json",
                status_code=404
            )
    except Exception as error:
        db.rollback()
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            media_type="application/json",
            status_code=500
        )


def get_next_user_id(db):
    result = db.execute(text("SELECT TOP 1 USER_ID FROM IX_USER_DETAILS WHERE USER_ID LIKE 'USER_%' ORDER BY CAST(SUBSTRING(USER_ID, 6, LEN(USER_ID)) AS INT) DESC"))
    last_user_id = result.scalar()

    if last_user_id:
        last_number = int(last_user_id.replace("USER_", ""))
        next_user_id = f"USER_{last_number + 1}"
    else:
        next_user_id = "USER_1"

    return next_user_id

def addAccess(db, ldap, response, payload):
    try:
        checkUser = queries.fetchWithConditions(db, admin_models.IXUserDetails, "None", (admin_models.IXUserDetails.USER_NAME == payload['USER_NAME']))
        userData = jsonable_encoder(checkUser)
        if(len(userData) == 0):
            user_id = get_next_user_id(db)
            userDetails = ldap_manager.getParticularUser(ldap, payload['USER_NAME'])
            newUser = admin_models.IXUserDetails(USER_ID = user_id, FIRST_NAME = userDetails[0]["cn"], LAST_NAME = userDetails[0]["sn"], USER_NAME = userDetails[0]["uid"])
            db.add(newUser)
            db.commit()
            db.refresh(newUser)
        else:
            user_id = userData[0]['USER_ID']
            queries.removeEntry(db, admin_models.IXUserRole, admin_models.IXUserRole.USER_ID, user_id)
        rolesPayload = []
        for role in payload['ROLES']:
            rolesPayload.append({
                "USER_ID" : user_id,
                "ROLE_ID" : role['ID'],
                "USER_TYPE" : role['USER_TYPE'] if role['USER_TYPE'] else None
            })
        queries.createMultipleEntries(db, rolesPayload, admin_models.IXUserRole)
        return JSONResponse(
            content=success_response(
                data={"message": "Access successfully given"},
                message="Success"
            ),
            media_type="application/json",
            status_code=200
        )
    except Exception as error:
        db.rollback()
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            media_type="application/json",
            status_code=500
        )

def getRolesByUserType(db, role_id,user_type):
    try:
        result = raw_queries.getNestedParentRoles(db, role_id,user_type)
        print(result)
        return JSONResponse(
            content=list_response(
                data=jsonable_encoder(result),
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

def getRolesListByParent(db, parent_id):
    try:
        result = raw_queries.getChildRolesByParent(db, parent_id)
        print(result)
        return JSONResponse(
            content=list_response(
                data=jsonable_encoder(result),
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

def getRolesByUserIdNested(db, user_id,user_type):
    try:
        result = raw_queries.getNestedUserRoles(db, user_id,user_type)
        return JSONResponse(
            content=list_response(
                data=jsonable_encoder(result),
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
    



def getrolesbyuserid(db, request, user_id):
    try:
        result = raw_queries.fetchroleslist(db, request, user_id)
        return JSONResponse(
            content=list_response(
                data=jsonable_encoder(result),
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
        
        
def getuserbyroleid(db, request, role_id):
    try:
        result = raw_queries.fetchusersbyroleid(db, request,role_id)
        return JSONResponse(
            content=list_response(
                data=jsonable_encoder(result),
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
    
def removeUserFromRoleList(db, request, userId, roleId, user_source):
    try:
        if user_source == "dept":
            data = raw_queries.removeUserFromDU(db, userId, roleId)
        elif user_source == "ixuser":
            data = raw_queries.removeUserFromIUR(db, userId, roleId)
        else:
            return JSONResponse(content=list_response(data=None, message="Invalid user_source"),status_code=400)

        if data:
            db.commit()
            return JSONResponse(content=list_response(data=jsonable_encoder(data), message = "Success"), media_type="application/json", status_code=200)
        
        db.rollback()
        return JSONResponse(content=list_response(data=None, message="No matching record found"), media_type="application/json",status_code=404)
        
    except Exception as error:
        db.rollback()
        return JSONResponse(content={"message": f"Internal Server Error: {str(error)}"}, status_code=500)
