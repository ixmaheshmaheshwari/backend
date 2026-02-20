from fastapi import HTTPException
from sqlalchemy import func
from managers.ldap_manager import authenticate_ldap_user
from managers import queries, raw_queries
from models import admin_models
from fastapi.encoders import jsonable_encoder
from utils.auth_decode import generate_jwt
from fastapi.responses import JSONResponse
from utils.response_formatter import error_response, success_response
from utils.auth_decode import get_current_user,encode_password,decode_password

async def authenticate_user(db, ldapClient, username: str, password: str):
    try:
        # First check if user exists in IX_USER_DETAILS
        normalized_username = username.lower()  
        user = queries.fetchWithConditions(
            db,
            admin_models.IXUserDetails,
            "None",
            func.lower(admin_models.IXUserDetails.USER_ID) == normalized_username
        )
        user_data = jsonable_encoder(user)

        if not user_data:
            raise HTTPException(status_code=200, detail="User not found")
        
        user_info = user_data[0]
        # Check user source type
        if user_info.get('source', '').upper() == 'LDAP':
            return JSONResponse(
            content=error_response(
                errors="Invalid User",
                message="Success"
            ),
            media_type="application/json",
            status_code=200
        )
            # LDAP Authentication
            # try:
            #     authenticate_ldap_user(ldapClient, username, password)
            # except HTTPException as he:
            #     raise he
            # except Exception as e:
            #     raise HTTPException(status_code=200, detail=f"LDAP authentication failed: {str(e)}")
        else:
            # Database Authentication
            if user_info.get('password') != encode_password(password):  # In production, use proper password hashing
                raise HTTPException(status_code=200, detail="Invalid credentials")
        
        # Get user roles
        assigned_roles = raw_queries.getAssignedRoles(db, user_info['userId'])
        deptIds = raw_queries.getDepartmentsIdsForUser(db,user_info['userId'])
        keys = [ "NAME", "USER_TYPE"]
        json_result = [dict(zip(keys, row)) for row in assigned_roles]
        roles =  [] # [role['NAME'] for role in json_result]
        if type(json_result) == list and len(json_result) > 0:
            roles = [role['NAME'] for role in json_result]
        
        # Create JWT payload
        token_payload = {
            "userId": user_info['userId'],
            "userName": user_info['firstName'],
            "fullNameEN": user_info['fullName'],
            "fullNameAr": user_info['fullNameAr'],
            'departmentsIds':deptIds,
            "roles": ",".join(roles)
        }
        # Generate JWT token
        token = generate_jwt(token_payload)
        return JSONResponse(
            content=success_response(
                data={"message": "Login Successful", "token": token},
                message="Success"
            ),
            media_type="application/json",
            status_code=200
        )
   
        
    except HTTPException as he:
        raise he
    except Exception as error:
        raise HTTPException(status_code=401, detail=f"Authentication failed: {str(error)}")

# async def authenticate_ldap_user(username: str, password: str):
#     # This function should be implemented to handle LDAP authentication
#     # You can use the existing LDAP connection and verification logic here
#     try:
#         # Add your LDAP authentication logic here
#         # For example:
#         # 1. Connect to LDAP server
#         # 2. Search for user
#         # 3. Verify password using verify_ssha_password
#         return True
#     except Exception:
#         return False 