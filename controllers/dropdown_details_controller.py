from managers import queries
from fastapi.responses import JSONResponse
from models import admin_models
from fastapi.encoders import jsonable_encoder
from utils.response_formatter import (
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)
from managers import raw_queries
from services import formatters
# WRITE RAW QUERY
def fetchDropdownValues(db, request, response, detail_id):
    try:
        result = raw_queries.fetchDropdownDetailsWithValues(db, detail_id)
        formatted_result = formatters.formatDropdownDetailsWithValues(result)
        return JSONResponse(
            content=formatted_result,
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

def createDropdownDetail(db, response, payload):
    try:
        valuesPayload = payload.pop('dropdownValues')
        check = db.query(admin_models.IXDropdownDetails).filter(
            (admin_models.IXDropdownDetails.DROPDOWN_MASTER_ID == payload['dropdownMasterId']) &
            (admin_models.IXDropdownDetails.DROPDOWN_KEY == payload['dropdownKey'])
        ).first()

        if check:
            return JSONResponse(
                content=error_response(
                    errors="Dropdown detail already exists",
                    message="Dropdown detail already exists"
                ),
                media_type="application/json",
                status_code=201

            )
        result = queries.createSingleEntry(db, payload, admin_models.IXDropdownDetails)
        dropdownValues = [{"DROPDOWN_DETAILS_ID" : result['id'], "LANG_ID" : pay['langId'], "VALUE" : pay['value']} for pay in valuesPayload]
        output = queries.createMultipleEntries(db, dropdownValues, admin_models.IXDropdownValues)
        if(result['status'] and output):
            return JSONResponse(
                content=created_response(
                    data=result.get('object'),
                    message="Dropdown Detail created successfully",
                    entity_name="Dropdown Detail"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create dropdown detail",
                    message="Dropdown Detail creation failed",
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
    
def updateDropdownDetail(db, response, payload, dd_id):
    try:
        payload.pop("id", None)
        valuesPayload = payload.pop('dropdownValues')
        checkUpdate = queries.updateSingleEntry(db, admin_models.IXDropdownDetails, payload, admin_models.IXDropdownDetails.ID, dd_id)
        if(checkUpdate):
            queries.bulkUpdate(db, admin_models.IXDropdownValues, valuesPayload)
            return JSONResponse(
                content=updated_response(
                    data={"id": dd_id},
                    entity_name="Dropdown Detail"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Dropdown Detail"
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
    