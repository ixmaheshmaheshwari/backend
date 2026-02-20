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

def fetchAndSearchAppConfig(db, request, response, skip, limit, search):
    try:
        payload = ((admin_models.IXAppConfiguation.KEY_NAME.contains(search))&(admin_models.IXAppConfiguation.INTERFACE_ID == None))
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXAppConfiguation, skip, limit, payload, admin_models.IXAppConfiguation.UPDATED_ON)
        count = queries.getCount(db, admin_models.IXAppConfiguation, payload)
        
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

def fetchAppConfigViaInterface(db, request, response, interface_id, search, limit, skip):
    try:
        payload = ((admin_models.IXAppConfiguation.INTERFACE_ID == interface_id)&(admin_models.IXAppConfiguation.KEY_NAME.contains(search)))
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXAppConfiguation, skip, limit, payload, admin_models.IXAppConfiguation.UPDATED_ON)
        count = queries.getCount(db, admin_models.IXAppConfiguation, payload)
        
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

def createAppConfiguration(db, response, payload):
    try:
        result = queries.createSingleEntry(db, payload, admin_models.IXAppConfiguation)
        if(result['status']):
            return JSONResponse(
                content=created_response(
                    data=result.get('data'),
                    entity_name="App Configuration"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create app configuration",
                    message="App Configuration creation failed",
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

def updAppConfig(db, response, payload, id):
    try:
        payload.pop('ID', None)
        result = queries.updateSingleEntry(db, admin_models.IXAppConfiguation, payload, admin_models.IXAppConfiguation.ID, id)
        if(result):
            return JSONResponse(
                content=updated_response(
                    data={"id": id},
                    entity_name="App Configuration"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="App Configuration"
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
    
def deleteAppConfig(db, response, id):
    try:
        result = queries.removeEntry(db, admin_models.IXAppConfiguation, admin_models.IXAppConfiguation.ID, id)
        if(result):
            return JSONResponse(
                content=deleted_response(
                    entity_name="App Configuration"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="App Configuration"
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
