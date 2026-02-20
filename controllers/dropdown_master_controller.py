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

def fetchAllDropdowns(db, request, response, skip, limit, search):
    try:
        if not limit or limit== 0:
            limit = 1000
        payload = (admin_models.IXDropdownMaster.NAME.contains(search))
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXDropdownMaster, skip, limit, payload, admin_models.IXDropdownMaster.UPDATED_ON)
        count = queries.getCount(db, admin_models.IXDropdownMaster, payload)
        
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

def fetchParticularDropdownDetails(db, request, response, dd_id, skip, limit, search):
    try:
        dropdown_master_result =queries.fetchWithConditions(db, admin_models.IXDropdownMaster, "None", (admin_models.IXDropdownMaster.ID == dd_id))
        dropdown_details_result = raw_queries.fetchDropdownDetails(db, skip, limit, dd_id, search)
        print("detail",dropdown_details_result)
        formatted_result = formatters.formatParticularDropdownDetails(dropdown_master_result, dropdown_details_result)
        count = dropdown_details_result[0][0] if dropdown_details_result and dropdown_details_result[0] and dropdown_details_result[0][0] is not None else 0
        
        # Calculate pagination info
        page = (skip // limit) + 1 if limit > 0 else 1
        page_size = limit if limit > 0 else count
        
        return JSONResponse(
            content=paginated_response(
                data=jsonable_encoder(formatted_result),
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

def createDropdown(db, response, payload):
    try:
        result = queries.createSingleEntry(db, payload, admin_models.IXDropdownMaster)
        if(result['status']):
            return JSONResponse(
                content=created_response(
                    data=result.get('data'),
                    entity_name="Dropdown"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create dropdown",
                    message="Dropdown creation failed",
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
    
def updateDropdown(db, response, payload, dd_id):
    try:
        payload.pop("id", None)
        createCheck = queries.updateSingleEntry(db, admin_models.IXDropdownMaster, payload, admin_models.IXDropdownMaster.ID, dd_id)
        if(createCheck):
            return JSONResponse(
                content=updated_response(
                    data={"id": dd_id},
                    entity_name="Dropdown"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Dropdown"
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

def deleteDropdown(db, response, dd_id):
    try:
        result = queries.removeEntry(db, admin_models.IXDropdownMaster, admin_models.IXDropdownMaster.ID, dd_id)
        if(result):
            return JSONResponse(
                content=deleted_response(
                    entity_name="Dropdown"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Dropdown"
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