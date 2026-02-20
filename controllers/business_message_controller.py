from datetime import datetime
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
def fetchBusinessMessages(db, request, response, skip, limit, search, interfaceId):
    try:
        if limit == 0 or limit is None:
            limit = 1000
        result= raw_queries.fetchBusinessMessagesByInterface(db, search, interfaceId, skip, limit)
        return result
    except Exception as error:
        return JSONResponse(content={"output" : None, "message" : "Something went wrong - {}".format(error)}, media_type="application/json", status_code=500)

def createBusinessMessage(db, response, payload):
    try:
        values_payload = payload.pop('values',None)


        # Insert business message
        result = queries.createSingleEntry(db, payload, admin_models.IXBusinessMessages)

        if not result["status"]:
            db.rollback()
            return JSONResponse(
                content={
                    "output": [],
                    "errors": [
                        {
                            "status": "Failed",
                            "code": 500,
                            "detail": "Business Message creation failed"
                        }
                    ],
                    "pageInfo": {}
                },
                media_type="application/json",
                status_code=500
            )

        bm_id = result["id"]

        # Step 2: Insert associated values
        bm_values = [
        admin_models.IXBusMessageValues(
            BUSINESS_MSG_ID=bm_id,
            LANG_ID=val["langId"],
            VALUE=val["value"]
        )
        for val in values_payload
        ]

        db.bulk_save_objects(bm_values)
        db.commit()

        return JSONResponse(
            content={
                "output": [{"message": "Business Message created"}],
                "errors": [
                    {
                        "status": "Success",
                        "code": 0,
                        "detail": None
                    }
                ],
                "pageInfo": {}
            },
            media_type="application/json",
            status_code=201
        )

    except Exception as error:
        db.rollback()
        return JSONResponse(
            content={
                "output": [],
                "errors": [
                    {
                        "status": "Internal server error",
                        "code": -1,
                        "detail": str(error)
                    }
                ],
                "pageInfo": {}
            },
            media_type="application/json",
            status_code=500
        )
    
def updateBusinessMessage(db, response, payload, bm_id):
    try:
        # Remove read-only/system fields
        payload.pop("id", None)
        payload.pop("createdOn", None)
        payload.pop("createdBy", None)


        valuesPayload = payload.pop("values", None)
        print(payload)

        filtered_payload = {
            "INTERFACE_ID": payload.get("interfaceId"),
            "UPDATED_ON": payload.get("updatedOn"),
            "UPDATED_BY": payload.get("updatedBy")
        }
        print("just",filtered_payload)

        # Remove None values
        filtered_payload = {k: v for k, v in filtered_payload.items() if v is not None}

        print("updated filter",filtered_payload)

        # Update the main business message
        if filtered_payload:
            updated = queries.updateSingleEntry(
                db,
                admin_models.IXBusinessMessages,
                filtered_payload,
                admin_models.IXBusinessMessages.ID,
                bm_id
            )
            if not updated:
                return JSONResponse(
                    content=not_found_response(resource_type="Business Message"),
                    media_type="application/json",
                    status_code=404
                )
            print('afterIf',updated)

        # Update or insert child translations
        if valuesPayload:
            for item in valuesPayload:
                value_id = item.get("id")
                new_lang_id = item.get("langId")
                value = item.get("value")

                if value_id:
                    # Update existing record
                    existing = db.query(admin_models.IXBusMessageValues).filter_by(ID=value_id).first()
                    if existing:
                        # Check for duplicate langId under same business message (excluding self)
                        duplicate_check = db.query(admin_models.IXBusMessageValues).filter(
                            admin_models.IXBusMessageValues.BUSINESS_MSG_ID == bm_id,
                            admin_models.IXBusMessageValues.LANG_ID == new_lang_id,
                            admin_models.IXBusMessageValues.ID != value_id
                        ).first()
                        if duplicate_check:
                            # Skip or raise error
                            continue  # Optionally log or notify user

                        # Update fields
                        existing.LANG_ID = new_lang_id
                        existing.VALUE = value
                else:
                    # Insert new record
                    new_val = admin_models.IXBusMessageValues(
                        BUSINESS_MSG_ID=bm_id,
                        LANG_ID=new_lang_id,
                        VALUE=value
                    )
                    db.add(new_val)

        db.commit()

        return JSONResponse(
            content=updated_response(data={"id": bm_id}, entity_name="Business Message"),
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




def deleteBusinessMessage(db, response, bm_id):
    try:
        resp = queries.removeEntry(db, admin_models.IXBusMessageValues, admin_models.IXBusMessageValues.BUSINESS_MSG_ID, bm_id)
        if(resp):
            result = queries.removeEntry(db, admin_models.IXBusinessMessages, admin_models.IXBusinessMessages.ID, bm_id)
            if(result):
                return JSONResponse(
                    content=deleted_response(
                        entity_name="Business Message"
                    ),
                    media_type="application/json",
                    status_code=200
                )
            else:
                return JSONResponse(
                    content=not_found_response(
                        message="Business message values not found",
                        resource_type="Business Message Values"
                    ),
                    media_type="application/json",
                    status_code=404
                )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Business Message"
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
 