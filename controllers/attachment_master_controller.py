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

def fetchAttachmentMaster(db, request, response, skip, limit, search):
    try:
        # result = raw_queries.fetchAttachmentMasterData(db, limit,search, skip)
        result = raw_queries.getAttachmentWithNames(db,skip,limit,search)
        print(result)
        # formatted_result = formatters.formatAttachmentMaster(result)
        # count = result[0][0] if result and result[0] and result[0][0] is not None else 0
        page={"total_records": str(result['total_records']),
        "current_page": str(int(skip) // int(limit)),
        "page_size":str(limit) }
        return JSONResponse(
            content=success_response(
                data=result['output'] , #jsonable_encoder(result),
                message="Attachment master details fetched successfully",
               **page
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


def createAttachmentMaster(db, response, payload):
    try:
        count = queries.getMaxNVarCharId(db, admin_models.IXAttachmentMaster, "ID", "ATTM_")
        new_id = f"ATTM_{count}"
        payload['ID'] = new_id
        attachmentNames = payload.pop('attachmentNames')
        result = queries.createSingleEntry(db, payload, admin_models.IXAttachmentMaster)

        idcount = queries.getMaxNVarCharId(db, admin_models.IXAttachmentNames, "ID", "ATTN_")

        # newAttachmentNames = [{"ID" : idcount , "ATT_MASTER_ID" : new_id, "LANG_ID" : pay['langId'], "NAME" : pay['name']} for pay in attachmentNames]
        newAttachmentNames = []
        for pay in attachmentNames:
            newAttachmentNames.append({
                "ID": 'ATTN_'+str(idcount),
                "ATT_MASTER_ID": new_id,
                "LANG_ID": pay['langId'],
                "NAME": pay['name']
            })
            idcount += 1
            
        output = queries.createMultipleEntries(db, newAttachmentNames, admin_models.IXAttachmentNames)

        if(output['status']):
            return JSONResponse(
                content=created_response(
                    data=output,
                    entity_name="Attachment Master"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create attachment master",
                    message="Attachment Master creation failed",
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


def updateAttachmentMasterData(db, response, payload, id):
    try:
        payload.pop('ID', None)
        attachmentNames = payload.pop('attachmentNames')
        result = queries.updateSingleEntry(db, admin_models.IXAttachmentMaster, payload, admin_models.IXAttachmentMaster.ID, id)

        if(result):
            queries.bulkUpdate(db, admin_models.IXAttachmentNames, attachmentNames)
            return JSONResponse(
                content=updated_response(
                    data={"id": id},
                    entity_name="Attachment Master"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Attcahment Master"
                ),
                media_type="application/json",
                status_code=404
            )
        
        # if(result):
        #     return JSONResponse(
        #         content=updated_response(
        #             data={"id": id},
        #             entity_name="Attachment Master"
        #         ),
        #         media_type="application/json",
        #         status_code=200
        #     )
        # else:
        #     return JSONResponse(
        #         content=not_found_response(
        #             resource_type="Attachment Master"
        #         ),
        #         media_type="application/json",
        #         status_code=404
        #     )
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