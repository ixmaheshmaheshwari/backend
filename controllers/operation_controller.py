from managers import queries, raw_queries
from models import admin_models
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from services import formatters
from datetime import datetime
from utils.response_formatter import (
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)

def fetchLogLevel(db, request, response):
    try:
        result = queries.fetchAll(db, admin_models.IXLogLevel)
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

def fetchAndSearchOps(db, request, response, skip, limit, search, interfaceId):
    try:
        if not limit or limit == 0:
            limit = 1000
        if search.isdigit():
            payload=((admin_models.IXOperation.ID==int(search)) & (admin_models.IXOperation.INTERFACE_ID == interfaceId))
        else:
            payload = (
                ((admin_models.IXOperation.OPERATION_NAME.contains(search)) |
                (admin_models.IXOperation.DESCRIPTION.contains(search))) &
                (admin_models.IXOperation.INTERFACE_ID == interfaceId)
            )
        result = queries.fetchWithPaginationAndSearch(
            db,
            admin_models.IXOperation,
            skip,
            limit,
            payload,
            admin_models.IXOperation.UPDATED_ON
            )
        count = queries.getCount(db, admin_models.IXOperation, payload)
        page = (skip // limit) + 1 if limit > 0 else 1
        page_size = limit if limit > 0 else count
        print("result",result)

        # Cleanly format each record
        transformed_result = [formatters.format_operation_record(op) for op in result]
         
        response_content = {
            "output": transformed_result,
            "errors": [
                {
                    "status": "Success",
                    "code": 0,
                    "detail": None
                }
            ],
            "pageInfo": {
                "totalRecords": str(count),
                "currentPageNo": str(page),
                "pageSize": str(page_size)
            }
        }

        return JSONResponse(
            content=response_content,
            media_type="application/json",
            status_code=200
        )

    except Exception as error:
        return JSONResponse(
            content={
                "errors": [
                    {
                        "status": "Error",
                        "code": 500,
                        "detail": str(error)
                    }
                ],
                "output": [],
                "pageInfo": {
                    "totalRecords": "0",
                    "currentPageNo": "1",
                    "pageSize": "0"
                }
            },
            media_type="application/json",
            status_code=500
        )
    
def fetchParticularOps(db, request, response, id):
    try:
        result = raw_queries.fetchOperationDetails(db, id)
        filter_payload = (admin_models.IXLogLevelConfig.OPERATION_ID == id)
        log_config = queries.fetchWithConditions(db, admin_models.IXLogLevelConfig,"None",filter_payload)
        formatted_result = formatters.formatParticularOps(result,log_config)
        return JSONResponse(
            content=single_item_response(
                data=jsonable_encoder(formatted_result),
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

def createOperation(db, opsPayload):
    try:
        result = queries.createSingleEntry(db, opsPayload, admin_models.IXOperation, False)
        print("result", result)
        if result.get('status'):
            db.commit()
            return JSONResponse(
                content=created_response(
                    data=result.get('data'),
                    entity_name="Operation"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create operation",
                    message="Operation creation failed",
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

def updOperation(db, opsPayload,op_id,user):
    try:
        opsPayload.pop('id', None)
        opsPayload.pop('createdBy',None)
        opsPayload.pop('createdOn',None)
        opsPayload.pop('createdBy',None)
       # opsPayload.pop('isActive',None)
        opsPayload.pop('isPayload',None)
        opsPayload['updatedBy']=user
        opsPayload['updatedOn']=datetime.utcnow()
        print('patload;',opsPayload)
        # Update entry by matching op_id
        isactive=opsPayload.get('isActive')
        if isactive is None:
            opsPayload.pop('isActive',None)

        result = queries.updateSingleEntry(
        db,
        admin_models.IXOperation,
        opsPayload,
        admin_models.IXOperation.ID,
        op_id
    )

        if not result:
            return JSONResponse(
                content={
                    "output": [],
                    "errors": [{
                        "status": "Failed",
                        "code": 404,
                        "detail": "Operation not found"
                    }],
                    "pageInfo": {}
                },
                media_type="application/json",
                status_code=404
            )

        return JSONResponse(
            content=updated_response(
                data={"id": op_id},
                entity_name="Operation"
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


