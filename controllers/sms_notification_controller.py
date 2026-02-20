from managers import queries
from models import admin_models
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from utils.response_formatter import (
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)

def fetchSMSNotif(db, request, response, skip, limit, search):
    try:
        payload = (admin_models.IXSMSTemplates.NAME.contains(search))
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXSMSTemplates, skip, limit, payload, admin_models.IXSMSTemplates.UPDATED_ON)
        count = queries.getCount(db, admin_models.IXSMSTemplates, payload)
        
        # Calculate pagination info
        page = (skip // limit) + 1 if limit > 0 else 1
        page_size = limit if limit > 0 else count
        
        return JSONResponse(
            content=paginated_response(
                data=jsonable_encoder(result),
                total_count=count,
                page=page,
                page_size=page_size,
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
    
def fetchSMSParticularNotif(db, request, response, id):
    try:
        payload = (admin_models.IXSMSTemplates.ID == id)
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXSMSTemplates, 0, 1, payload, admin_models.IXSMSTemplates.UPDATED_ON)
        return JSONResponse(
            content=single_item_response(
                data=jsonable_encoder(result[0]),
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

def createSMSNotif(db, response, payload):
    try:
        result = queries.createSingleEntry(db, payload, admin_models.IXSMSTemplates)
        if(result['status']):
            return JSONResponse(
                content=created_response(
                    data=result.get('data'),
                    entity_name="SMS Notification"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create SMS notification",
                    message="SMS Notification creation failed",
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

def updSMSNotif(db, response, payload, sms_id):
    try:
        payload.pop('id', None)
        result = queries.updateSingleEntry(db, admin_models.IXSMSTemplates, payload, admin_models.IXSMSTemplates.ID, sms_id)
        if(result):
            return JSONResponse(
                content=updated_response(
                    data={"id": sms_id},
                    entity_name="SMS Notification"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="SMS Notification"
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