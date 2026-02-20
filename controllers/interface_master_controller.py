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

def fetchAndSearchInterfaceMaster(db, request, response, skip, limit, search):
    try:
        if not limit or limit== 0:
            limit = 1000
        payload = (admin_models.IXInterfaceMaster.NAME.contains(search))
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXInterfaceMaster, skip, limit, payload, admin_models.IXInterfaceMaster.UPDATED_ON)
        count = queries.getCount(db, admin_models.IXInterfaceMaster, payload)
        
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

def fetchInterfaceByID(db, request, response, interface_id):
    try:
        payload = (admin_models.IXInterfaceMaster.ID == interface_id)
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXInterfaceMaster, 0, 1, payload, admin_models.IXInterfaceMaster.UPDATED_ON)
        
        if result:
            return JSONResponse(
                content=single_item_response(
                    data=jsonable_encoder(result[0]) if result else None,
                    message="Success"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Interface"
                ),
                media_type="application/json",
                status_code=404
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

def createInterface(db, response, payload):
    try:
        # Check for duplicate name (case-insensitive)
        existing = db.query(admin_models.IXInterfaceMaster).filter(
            admin_models.IXInterfaceMaster.NAME.ilike(payload.get("name") or payload.get("NAME"))
        ).first()
        if existing:
            return JSONResponse(
                content=error_response(
                    errors="Interface with the same name already exists.",
                    message="Duplicate interface name not allowed",
                    status_code="400"
                ),
                media_type="application/json",
                status_code=400
            )
        result = queries.createSingleEntry(db, payload, admin_models.IXInterfaceMaster)
        if(result['status']):
            return JSONResponse(
                content=created_response(
                    data=result.get('data'),
                    entity_name="Interface"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors=result.get('message', 'Failed to create interface'),
                    message="Interface creation failed",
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

def updInterface(db, response, payload, interface_id):
    try:
        payload.pop("id", None)
        result = queries.updateSingleEntry(db, admin_models.IXInterfaceMaster, payload, admin_models.IXInterfaceMaster.ID, interface_id)
        if(result):
            return JSONResponse(
                content=updated_response(
                    data={"id": interface_id},
                    entity_name="Interface"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Interface"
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

def deleteInterface(db, response, interface_id):
    try:
        result = queries.removeEntry(db, admin_models.IXInterfaceMaster, admin_models.IXInterfaceMaster.ID, interface_id)
        if(result):
            return JSONResponse(
                content=deleted_response(
                    entity_name="Interface"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Interface"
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
