from fastapi import HTTPException,status
from sqlalchemy import null
from managers import raw_queries, queries
from models import admin_models
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import joinedload

from utils.response_formatter import (
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)

from services import formatters

def fetchAllAuditLogs(db, request, res, pageNumber, pageSize, search, interfaceId, operationId, start_datetime, end_datetime, transactionState):
    try:
        if pageSize ==0 or pageSize == None:
            pageSize=1000
        generateWhere = []
        if(search):
            generateWhere.append("ALI.MESSAGE LIKE '%{0}%' or ALI.TRANSACTION_STATE LIKE '%{0}%' or O.OPERATION_NAME LIKE '%{0}%' or IM.NAME LIKE '%{0}%' or ALI.SERVER_NODE LIKE '%{0}%'".format(search))
        if(interfaceId):
            generateWhere.append("IM.ID = {}".format(interfaceId))
        if(operationId):
            generateWhere.append("O.ID = {}".format(operationId))
        if(start_datetime and end_datetime):
            generateWhere.append("(ALI.START_TIME >= '{}' AND ALI.END_TIME <= '{}')".format(start_datetime, end_datetime))
        if(transactionState):
            generateWhere.append("ALI.TRANSACTION_STATE LIKE '%{}%'".format(transactionState))
        where_clasue = ' AND '.join(generateWhere) if generateWhere else "1=1"
        result, totalCount= raw_queries.fetchAuditLogs(db, pageNumber, pageSize,where_clasue)
        count=1
        for row in result:
            print("count no :",count," row:",row)
            count+=1
        formatedResult=formatters.formatAuditLog(result)
        return JSONResponse(
    content={
        "output": jsonable_encoder(formatedResult),
        "errors": [
            {
                "status": "Success",
                "code": 0,
                "detail": None
            }
        ],
        "pageInfo": {
            "totalCount": str(totalCount),
            "currentPageNo": str(int(pageNumber) // int(pageSize)),
            "pageSize": str(pageSize)
        },
    },
    media_type="application/json",
    status_code=200
)

    except Exception as error:
        return JSONResponse(content={"output" : None, "message" : "Something went wrong - {}".format(error)}, media_type="application/json", status_code=500)
    

def fetchParticularAuditLogDetail(db,id):
    audit_log = (
        db.query(admin_models.IXAuditLogsInfo)
        .options(joinedload(admin_models.IXAuditLogsInfo.details))
        .filter(admin_models.IXAuditLogsInfo.ID == id)
        .first()
    )
    if not audit_log:
        raise HTTPException(status_code=404, detail=f"Audit log with ID {id} not found")
    response = formatters.formatAuditLogResponse(audit_log)
    return response


def getPayload(db,id):
    payload = db.query(admin_models.IXAuditLogPayload).filter(admin_models.IXAuditLogPayload.AUDIT_LOG_DETAIL_ID == id).first()
    if payload is None:
       return JSONResponse(
       content={
            "errors": [
            {
                "status": "Success",
                "code": 0,
                "detail": None
            }
        ],
         "output": {
             "id":None,
             "auditLogDetailId":id,
             "payload":None
         },
        }
    )
    return JSONResponse(
        content={
            "errors": [
            {
                "status": "Success",
                "code": 0,
                "detail": None
            }
        ],
         "output": {
             "id":payload.ID,
             "auditLogDetailId":payload.AUDIT_LOG_DETAIL_ID,
             "payload":payload.PAYLOAD
         },
        }
    )


