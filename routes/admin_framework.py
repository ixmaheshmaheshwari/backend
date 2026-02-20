from fastapi import APIRouter, Request, Response, Depends
from sqlalchemy.orm import Session
from controllers.users_controller import fetchUser
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from controllers.admin_framework_controller import fetchAttachmentServiceDetails,fetchInterfaceDetails
from controllers.document_master_controller import fetchParticularDoc, deleteDocument
from controllers.attachment_controller import  downloadFile
from utils.db_migration_script_prod import main as db_migration_script_prod
from utils.db_migration_script_dev import main as db_migration_script_dev
import os
from utils.auth_decode import authenticate, get_current_user
import json 
import config
from connections.ldap_connection import ldapConnect
from utils.db_migration_script_prod import execute_sql_script
from ldap3 import Connection
from utils.db_migration_script_prod import write_to_file
from fastapi.responses import JSONResponse
import sys
inneradminfwRouter = APIRouter(prefix="/adminfw")

@inneradminfwRouter.get("/interfacedetail/{id}")
async def getInterfaceDetails(id: int, mrequest : Request, response : Response, db : Session = Depends(getDB)):
    result = fetchInterfaceDetails(db,id)
    return result


@inneradminfwRouter.get("/documentdetails/{id}")
async def getDocumentDetails(id: str, request : Request, response : Response, db : Session = Depends(getDB)):
    result = None
    # result = fetDocumentDetail(db,id)
    print('documentdetails', id)
    result = fetchParticularDoc(db, request, response, id)
    return result

@inneradminfwRouter.get("/attachmentbyserviceid/{id}")
async def getAttachmentDetailByServiceId(id: str, mrequest : Request, response : Response, db : Session = Depends(getDB)):
    print('attachmentbyserviceid ', id)
    result = fetchAttachmentServiceDetails(db,id)
    return result

@inneradminfwRouter.delete("/deletedoc/{id}")
async def removeDocument(id : str, response : Response, db : Session = Depends(getDB), user:str=Depends(get_current_user)):
    print('deletedoc ', id)
    result = deleteDocument(db, response, id)
    print('result ', result)
    return result


@inneradminfwRouter.api_route("/ldapuser/{id}", methods=["GET","POST"])
async def ldapUserDetail(id : str, request:Request,  res : Response, db : Session = Depends(getDB), user:str=Depends(get_current_user),conn: Connection = Depends(ldapConnect)):
    response = fetchUser(conn, request, res, id)
    if type(response)==list and len(response)>0:
        response=response[0]
    return response

@inneradminfwRouter.get("/downloadattachment/{id}")
async def downloadAttachment(request : Request, response : Response, id : str, db : Session = Depends(getDB), user: str = Depends(get_current_user)):
    result = downloadFile(db, request, response, id)
    return result

@inneradminfwRouter.get("/dbmigrationprodread")
async def dbMigration(request : Request, response : Response):
    result = db_migration_script_prod()
    return result

# if sys.platform == "win32":
#     sys.stdout.reconfigure(encoding='utf-8')
#     sys.stderr.reconfigure(encoding='utf-8')
    
if sys.platform == "win32":  # Windows-specific setup
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

@inneradminfwRouter.post("/dbmigrationdev")
async def dbMigrationDev(request: Request, response: Response):
    try:
        request_data = await request.body()
        request_data = request_data.decode('utf-8')  # Decode request as UTF-8
        print('request_data ', request_data)  # Debugging
        result = db_migration_script_dev(request_data)  # Get the result
        
        if isinstance(result, str):
            result_encoded = result.encode('utf-8').decode('utf-8', errors='replace')  # Encode and handle errors
        else:
            result_encoded = str(result).encode('utf-8').decode('utf-8', errors='replace')
        
        return JSONResponse(content={"result": result_encoded}, media_type="application/json; charset=utf-8")  # Force UTF-8 in JSON
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500, media_type="application/json; charset=utf-8")


@inneradminfwRouter.post("/dbmigrationprodwrite")
async def dbMigrationWrite(request : Request, response : Response):
    body_bytes = await request.body()
    request_data = body_bytes.decode('utf-8')  # Decodes the bytes to a string using UTF-8 encoding
    print('Request data as plain text:', request_data)  # For debugging
    result  = execute_sql_script(request_data)
    # result = (write_to_file(None, request_data))
    return result
