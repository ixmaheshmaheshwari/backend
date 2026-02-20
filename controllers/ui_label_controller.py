from managers import queries, raw_queries
from fastapi.responses import JSONResponse
from models import admin_models
from fastapi.encoders import jsonable_encoder
from datetime import datetime
import json
from services import formatters
from utils.response_formatter import (
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)

def fetchUILabel(db, request, response, skip, limit, search, interfaceId):
    try:
        result = raw_queries.fetchUILabelsOnLanding(db, limit, search, skip, interfaceId)
        formatted_result = formatters.formatUILabel(result)
        count = result[0][0] if result and result[0] and result[0][0] is not None else 0
        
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

def createUILabel(db, response, payload):
    try:
        valuesPayload = payload.pop('uiLabelValues')
        label_id = payload['labelId']
        interface_id = payload['interfaceId']
        existing = queries.fetchWithConditions(db, admin_models.IXUILabel, "AND", ( admin_models.IXUILabel.INTERFACE_ID==interface_id) & (admin_models.IXUILabel.LABEL_ID==label_id))
        # existing = db.query(admin_models.IXUILabel).filter_by(admin_models.IXUILabel.LABEL_ID=label_id).first()
        if existing and len(existing)>0:
            return JSONResponse(
                content=error_response(
                    errors="UI Label is already exist",
                    message="UI Label is already exist",
                    status_code="201"
                ),
                media_type="application/json",
                status_code=201
            )
        result = queries.createSingleEntry(db, payload, admin_models.IXUILabel)
        UILabelsValue = [{"UI_LABEL_ID" : result['id'], "LANG_ID" : pay['langId'], "VALUE" : pay['value']} for pay in valuesPayload]
      
        output = queries.createMultipleEntries(db, UILabelsValue, admin_models.IXUILabelValues)

        if(result['status'] and output):
            # return result.get('object')
            return JSONResponse(
                content=created_response(
                    data=result.get('object'),
                    entity_name="UI Label"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create UI Label",
                    message="UI Label creation failed",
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

def updateUILabel(db, response, payload, ui_id):
    try:
        
        payload.pop("id", None)
        
        valuesPayload = payload.pop('uiLabelValues')

        checkUpdate = queries.updateSingleEntry(db, admin_models.IXUILabel, payload, admin_models.IXUILabel.ID, ui_id)

        if(checkUpdate):
            multipleUpdate = queries.bulkUpdate(db, admin_models.IXUILabelValues, valuesPayload)
            return JSONResponse(
                content=updated_response(
                    data={"id": ui_id},
                    entity_name="UI Label"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="UI Label"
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

def deleteUILabel(db, response, ui_id):
    try:
        resp = queries.removeEntry(db, admin_models.IXUILabelValues, admin_models.IXUILabelValues.UI_LABEL_ID, ui_id)
        if(resp):
            result = queries.removeEntry(db, admin_models.IXUILabel, admin_models.IXUILabel.ID, ui_id)
            if(result):
                return JSONResponse(
                    content=deleted_response(
                        entity_name="UI Label"
                    ),
                    media_type="application/json",
                    status_code=200
                )
            else:
                return JSONResponse(
                    content=not_found_response(
                        message="UI Label Values not found",
                        resource_type="UI Label Values"
                    ),
                    media_type="application/json",
                    status_code=404
                )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="UI Label"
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
