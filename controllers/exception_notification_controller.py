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

def fetchAndSearchExceptionNotification(db, request, response, skip, limit, search, interface_id):
    try:
        payload = ((admin_models.IXExceptionNotification.EXCEPTION_NAME.contains(search))&(admin_models.IXExceptionNotification.INTERFACE_ID == interface_id))
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXExceptionNotification, skip, limit, payload, admin_models.IXExceptionNotification.UPDATED_ON)
        count = queries.getCount(db, admin_models.IXExceptionNotification, payload)
        formatted_result = formatters.formatExceptionNotification(result)
        return JSONResponse(
            content=success_response(
                data=jsonable_encoder(formatted_result),
                message="Exception Notification fetched successfully"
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

# def fetchParticularExceptionNotification(db, request, response, id):
#     try:
#         payload = (admin_models.IXExceptionMaster.ID == id)
#         result = queries.fetchWithConditions(db, admin_models.IXExceptionMaster, "NONE", payload)
#         response.status_code = status.HTTP_200_OK
#         return JSONResponse(content={"output" : jsonable_encoder(result), "message" : "Exception details fetched successfully"}, media_type="application/json")
#     except Exception as error:
#         response.status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
#         return JSONResponse(content={"output" : None, "message" : "Something went wrong - {}".format(error)}, media_type="application/json")

def createExceptionNotification(db, response, payload):
    try:
        result = queries.createSingleEntry(db, payload, admin_models.IXExceptionNotification)
        if(result['status']):
            return JSONResponse(
                content=created_response(
                    data=result.get('data'),
                    entity_name="Exception Notification"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create exception notification",
                    message="Exception Notification creation failed",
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
    

def updateExceptionNotification(db, response, payload, id):
    try:
        payload.pop('ID', None)
        result = queries.updateSingleEntry(db, admin_models.IXExceptionNotification, payload, admin_models.IXExceptionNotification.ID, id)
        if(result):
            return JSONResponse(
                content=updated_response(
                    data={"id": id},
                    entity_name="Exception Notification"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Exception Notification"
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
    
def deleteExceptionNotification(db, response, id):
    try:
        result = queries.removeEntry(db, admin_models.IXExceptionNotification, admin_models.IXExceptionNotification.ID, id)
        if(result):
            return JSONResponse(
                content=deleted_response(
                    entity_name="Exception Notification"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Exception Notification"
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