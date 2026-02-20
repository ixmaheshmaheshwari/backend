from sqlalchemy import and_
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

def fetchAndSearchDocs(db, request, response, skip, limit, search):
    try:
        payload = (admin_models.IXDocumentMaster.NAME.contains(search))
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXDocumentMaster, skip, limit, payload, admin_models.IXDocumentMaster.UPDATED_ON)
        count = queries.getCount(db, admin_models.IXDocumentMaster, payload)
        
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

def fetchParticularDoc(db, request, response, doc_id):
    try:
        result = queries.fetchWithConditions(db, admin_models.IXDocumentMaster, "None", (admin_models.IXDocumentMaster.ID == str(doc_id)))
        formatOutput = jsonable_encoder(result)
        if(len(formatOutput)):
            attachmentPayload = and_(
        admin_models.IXAttachmentInfo.REQUEST_ID == formatOutput[0]['id'],
        admin_models.IXAttachmentInfo.IS_LINKED == True
    )
            attachmentResult = queries.fetchWithConditions(db, admin_models.IXAttachmentInfo, "None", attachmentPayload)
            if(len(attachmentResult)):
                formatOutput[0]['attachments'] = jsonable_encoder(attachmentResult)
            return JSONResponse(
                content=single_item_response(
                    data=formatOutput[0],
                    message="Success"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Document"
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
    
# ADD 'ID' IN ATTCHMENTS ARRAY FROM FRONTEND FOR EASY UPDATE
def createDocument(db, response, documentPayload):
    try:
        attachments = documentPayload.pop('attachments')
        count = queries.getMaxNVarCharId(db, admin_models.IXDocumentMaster, "ID", "DM_")
        new_id = f"DM_{count}"
        documentPayload['id'] = new_id
        result = queries.createSingleEntry(db, documentPayload, admin_models.IXDocumentMaster)
        if(result['status']):
            for attach in attachments:
                attach['requestId'] = result['id']
                attach['isLinked'] = True
            updateRequestId = queries.bulkUpdate(db, admin_models.IXAttachmentInfo, attachments)
            if(updateRequestId):
                return JSONResponse(
                    content=created_response(
                        data=result.get('data'),
                        entity_name="Document"
                    ),
                    media_type="application/json",
                    status_code=201
                )
            else:
                db.rollback()
                return JSONResponse(
                    content=error_response(
                        errors="Failed to update attachments",
                        message="Document creation failed",
                        status_code="500"
                    ),
                    media_type="application/json",
                    status_code=500
                )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create document",
                    message="Document creation failed",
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

def updDocumentMaster(db, response, documentPayload, doc_id):
    try:
        attachments = documentPayload.pop('attachments')
        documentPayload.pop('id', None)
        result = queries.updateSingleEntry(db, admin_models.IXDocumentMaster, documentPayload, admin_models.IXDocumentMaster.ID, doc_id)

        if result:
            incoming_attachment_ids = [a['id'] for a in attachments if 'id' in a]

            for attachment in attachments:
                attachment['requestId'] = doc_id
                attachment['isLinked'] = True

            print(attachments)

            updateAttachmentEntry = queries.bulkUpdate(db, admin_models.IXAttachmentInfo, attachments)

            db.query(admin_models.IXAttachmentInfo).filter(
                admin_models.IXAttachmentInfo.REQUEST_ID == doc_id,
                ~admin_models.IXAttachmentInfo.ID.in_(incoming_attachment_ids)
            ).update(
                {admin_models.IXAttachmentInfo.IS_LINKED: False},
                synchronize_session=False
            )
            
            db.commit()

            if(updateAttachmentEntry):
                return JSONResponse(
                    content=updated_response(
                        data={"id": doc_id},
                        entity_name="Document"
                    ),
                    media_type="application/json",
                    status_code=200
                )
            else:
                return JSONResponse(
                    content=error_response(
                        errors="Failed to update attachments",
                        message="Document update failed",
                        status_code="500"
                    ),
                    media_type="application/json",
                    status_code=500
                )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Document"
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

def deleteDocument(db, response, doc_id):
    try:
        result = queries.removeEntry(db, admin_models.IXAttachmentInfo, admin_models.IXAttachmentInfo.ID, doc_id)
        if(result):
            return JSONResponse(
                content=deleted_response(
                    entity_name="Document"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Document"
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
    
def updatedStatus(db,request,response,id):
    try:
        result = queries.updateSingleEntry(db, admin_models.IXDocumentMaster, request, admin_models.IXDocumentMaster.ID, id)
        if(result):
            return JSONResponse(
                content=updated_response(
                    data={"id": id},
                    entity_name="Document"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Document"
                ),
                media_type="application/json",
                status_code=404
            )
    except Exception as error:
        error_response(error)