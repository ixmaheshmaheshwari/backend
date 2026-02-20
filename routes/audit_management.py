from fastapi import APIRouter, Request, Response, Depends
from controllers.audit_management_controller import fetchAllAuditLogs, fetchParticularAuditLogDetail, getPayload
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from datetime import datetime

from services import formatters
from utils.auth_decode import get_current_user

auditManagementRouter = APIRouter(prefix="/auditlogs")

@auditManagementRouter.get("/GetAllAuditLogs")
async def getAllAuditLogs(request: Request,
                            res : Response,
                            pageNumber : int = 0,
                            pageSize : int = 0,
                            search : str = '',
                            interfaceId : str = '',
                            operationId : str = '',
                            startTime : str = '',
                            endTime : str = '',
                            transactionState : str = '',
                            user:str=Depends(get_current_user),
                            db : Session = Depends(getDB)):
    skip = (pageNumber) * pageSize 
    result = fetchAllAuditLogs(db, request, res, skip, pageSize, search, interfaceId, operationId, startTime, endTime, transactionState)
    return result

@auditManagementRouter.get("/GetLogDetails/{id}")
async def getParticularLogDetail(id: int, db: Session = Depends(getDB), user:str=Depends(get_current_user)):
    try:
        response = fetchParticularAuditLogDetail(db, id)
        return response
    except Exception as e:
        print(f"Unexpected error: {e}")

@auditManagementRouter.get("/GetPayloadById/{id}")
async def getPayLoadByid(id:int,db:Session=Depends(getDB), user:str=Depends(get_current_user)):
    response = getPayload(db,id)
    return response

