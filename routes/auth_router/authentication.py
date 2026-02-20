from fastapi import APIRouter, Request, Response, Depends, HTTPException
from fastapi.responses import JSONResponse
from connections.ldap_connection import ldapConnect
from connections.sql_db_connection import getDB
from ldap3 import Connection
from sqlalchemy.orm import Session
import base64
from controllers.auth_controller import authenticate_user
from utils.response_formatter import server_error_response

authenticationRouter = APIRouter()

@authenticationRouter.get("/Login")
async def Login(request: Request, res: Response,ldapClient : Connection = Depends(ldapConnect), db: Session = Depends(getDB)):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Basic '):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    
    try:
        # Decode Basic Auth token
        auth_token = auth_header.split(' ')[1]
        decoded_token = base64.b64decode(auth_token).decode('utf-8')
        username, password = decoded_token.split(':')
        # Use the authentication controller
        return await authenticate_user(db, ldapClient,username, password)
        
    except Exception as e:
        return JSONResponse(
            content=server_error_response(
                message=e.detail,
                error_details=str(e)
            ),
            media_type="application/json",
            status_code=e.status_code
        )

