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

def fetchAllDynamicForms(db, response, search, limit, skip):
    try:
        result = raw_queries.fetchDynamicFormByLatestVersion(db, search, limit, skip)
        formatted_result = formatters.formatDynamicForm(result)
        count = result[0][0] if result and result[0] and result[0][0] is not None else 0
        
        # Calculate pagination info
        page = (skip // limit) + 1 if limit > 0 else 1
        page_size = limit if limit > 0 else count
        
        return JSONResponse(
            content=paginated_response(
                data=formatted_result,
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

def fetchParticularDynamicForm(db, request, response, form_id, version):
    try:
        payload = ((admin_models.IXDynamicForm.VERSION == version)&(admin_models.IXDynamicForm.FORM_ID == form_id))
        result = queries.fetchWithConditions(db, admin_models.IXDynamicForm, "AND", payload)
        return JSONResponse(
            content=single_item_response(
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

def createDynamicForm(db, response, payload):
    try:
        result = queries.createSingleEntry(db, payload, admin_models.IXDynamicForm)
        if(result['status']):
            return JSONResponse(
                content=created_response(
                    data=result.get('data'),
                    entity_name="Dynamic Form"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create dynamic form",
                    message="Dynamic Form creation failed",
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
    
#Adding new entry, Versioning.
def updateDynamicForm(db, response, payload, form_id):
    try:
        payload.pop('ID', None)
        params = (admin_models.IXDynamicForm.FORM_ID == form_id)
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXDynamicForm, 0, 1, params, admin_models.IXDynamicForm.VERSION)
        output = jsonable_encoder(result)
        if(len(output)):
            createCheck = queries.createSingleEntry(db, payload, admin_models.IXDynamicForm)
            if(createCheck['status']):
                return JSONResponse(
                    content=updated_response(
                        data={"id": form_id},
                        entity_name="Dynamic Form"
                    ),
                    media_type="application/json",
                    status_code=200
                )
            else:
                return JSONResponse(
                    content=error_response(
                        errors="Request failed while creating form",
                        message="Dynamic Form update failed",
                        status_code="500"
                    ),
                    media_type="application/json",
                    status_code=500
                )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Dynamic Form"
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