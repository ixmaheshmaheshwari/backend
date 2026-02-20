from managers import queries, raw_queries
from fastapi.responses import JSONResponse
from models import admin_models
from fastapi.encoders import jsonable_encoder

from services import formatters
from utils.response_formatter import (
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)

# MODIFY RESPONSE
def fetchDropdownByInterface(db, request, response, interface_id, skip, limit, search):
    
    try:
        result = raw_queries.fetchDropdownInfoByInterface(db, search, interface_id, skip, limit)

        formated_result = formatters.formateDropdownByInterface(result)
        count = result[0][0] if result and result[0] and result[0][0] is not None else 0
        return JSONResponse(content={"output" : list(formated_result), "errors":[{"status": "Success", "code": "0", "detail": "null"}], 
                "pageInfo" : {"currentPageNo" : (skip//limit), "pageSize" : limit,"totalRecords" : count},
                "message" : "Notification Logs fetched successfully"}, media_type="application/json", status_code=200)
    except Exception as error:
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            media_type="application/json",
            status_code=500
        )
    

def createDropdownMapping(db, response, payload):
    try:
        payload = jsonable_encoder(payload)
        result = queries.createMultipleEntries(db, payload, admin_models.IXDropdownMapping)
        if(result['status']):
            return JSONResponse(
                content=created_response(
                    data=result.get('data'),
                    entity_name="Dropdown Mapping"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create dropdown mapping",
                    message="Dropdown Mapping creation failed",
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
    

def deleteDropdownMapping(db, response, id, interface_id):
    try:
        result = queries.deleteDropdownMapping(db, admin_models.IXDropdownMapping, admin_models.IXDropdownMapping.DROPDOWN_MASTER_ID, id, admin_models.IXDropdownMapping.INTERFACE_ID, interface_id)
        if(result):
            return JSONResponse(
                content=deleted_response(
                    entity_name="Dropdown Mapping"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Dropdown Mapping"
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