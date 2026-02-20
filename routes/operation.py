import datetime
from fastapi import APIRouter, Request, Response, Depends
from fastapi.responses import JSONResponse
from controllers.operation_controller import fetchAndSearchOps, fetchParticularOps, createOperation, updOperation, fetchLogLevel
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user
from utils.response_formatter import server_error_response

operationRouter = APIRouter(prefix="/operation")

@operationRouter.get("/LogLevel")
async def fetchAllLogLevels(request: Request, res : Response, db : Session = Depends(getDB),user : str = Depends(get_current_user)):
    result = fetchLogLevel(db, request, res)
    return result

@operationRouter.get("/Operation")
async def fetchAllOperations(request: Request, res : Response, interfaceId : int, pageNumber : int = 0, pageSize : int = 0, search : str = '', db : Session = Depends(getDB),user : str = Depends(get_current_user)):
    skip = (pageNumber) * pageSize
    result = fetchAndSearchOps(db, request, res, skip, pageSize, search, interfaceId)
    return result

@operationRouter.get("/SpecificOperation")
async def getParticularOperation(request: Request, res : Response, id : int, db : Session = Depends(getDB),user : str = Depends(get_current_user)):
    result = fetchParticularOps(db, request, res, id)
    return result

@operationRouter.post("/Operation")
async def addOperation(
    operationPayload: admin_schemas.IXOperation,
    db: Session = Depends(getDB),
    user : str = Depends(get_current_user)
):
    try:
        request = operationPayload.dict()
        request['createdBy'] = user
        request['createdOn'] = datetime.datetime.utcnow()
        request['updatedOn'] = datetime.datetime.utcnow()
        request['updatedBy'] = user
        request['isActive'] = True
        request['isPayload'] = True

        result = createOperation(db, request)
        return result
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"message": "Unexpected error", "detail": str(e)}
        )


@operationRouter.patch("/Operation")
async def updateOperation(
    id: int,
    operationPayload: admin_schemas.IXOperation,
    db: Session = Depends(getDB),
    user : str = Depends(get_current_user)
):
    try:
        request = operationPayload.dict()
        result = updOperation(db, request,id,user)
        return result
    except Exception as e:
        print(f'error: {e}')
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(e)
            ),
            media_type="application/json",
            status_code=500
        )

