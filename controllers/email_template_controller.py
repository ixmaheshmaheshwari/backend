import datetime
from managers import queries, raw_queries
from models import admin_models
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
import base64
from fastapi.exceptions import HTTPException
from services import formatters
from utils.response_formatter import (
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)

def fetchAndSearchEmailTemplates(db, request, response, skip, limit, search):
    try:
        payload = (admin_models.IXEmailTemplateMaster.NAME.contains(search))
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXEmailTemplateMaster, skip, limit, payload, admin_models.IXEmailTemplateMaster.UPDATED_ON)
        count = queries.getCount(db, admin_models.IXEmailTemplateMaster, payload)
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

def fetchParticularEmailTemplate(db, request, response, id):
    try:
        result = raw_queries.fetchEmailAndAttachments(db, id)
        farmatted_result = formatters.formatParticularEmailTemplate(result)
        return JSONResponse(
            content=jsonable_encoder(farmatted_result),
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

def createEmailTemplate(db, response, payload):
    try:
        attachmentsPayload = payload.pop('emailTemplateAttachment', None)
        result = queries.createSingleEntry(db, payload, admin_models.IXEmailTemplateMaster)
        if(result['status']):
            if attachmentsPayload:
                emailTemplateAttachments = []
                
                # Handle both array and object structures
                if isinstance(attachmentsPayload, list):
                    # If it's an array, process each item
                    for item in attachmentsPayload:
                        attachments = item.get('attachments', [])
                        place_holder = item.get('placeHolder', '')
                        for pay in attachments:
                            emailTemplateAttachments.append({
                                "emailTemplateId": result['id'], 
                                "id": pay['id'], 
                                "placeHolder": place_holder
                            })
                else:
                    # If it's an object with attachments property
                    attachments = attachmentsPayload.get('attachments', [])
                    place_holder = attachmentsPayload.get('placeHolder', '')
                    for pay in attachments:
                        emailTemplateAttachments.append({
                            "emailTemplateId": result['id'], 
                            "id": pay['id'], 
                            "placeHolder": place_holder
                        })
                
                if emailTemplateAttachments:
                    output = queries.createMultipleEntries(db, emailTemplateAttachments, admin_models.IXEmailTemplateAttachment)
                    if output:
                        return JSONResponse(
                            content=created_response(
                                data=result.get('data'),
                                entity_name="Email Template"
                            ),
                            media_type="application/json",
                            status_code=201
                        )
                    else:
                        db.rollback()
                        return JSONResponse(
                            content=error_response(
                                errors="Failed to create email template attachments",
                                message="Email Template creation failed",
                                status_code="500"
                            ),
                            media_type="application/json",
                            status_code=500
                        )
                else:
                    # No attachments to create, return success
                    return JSONResponse(
                        content=created_response(
                            data=result.get('data'),
                            entity_name="Email Template"
                        ),
                        media_type="application/json",
                        status_code=201
                    )
            else:
                return JSONResponse(
                    content=created_response(
                        data=result.get('data'),
                        entity_name="Email Template"
                    ),
                    media_type="application/json",
                    status_code=201
                )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create email template",
                    message="Email Template creation failed",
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

def updateEmailTemplate(db, response, payload, id):
    try:
        payload['updatedOn'] = datetime.datetime.now()
        payload.pop('id', None)
        attachmentsPayload = payload.pop('emailTemplateAttachment') if 'emailTemplateAttachment' in payload else None
        result = queries.updateSingleEntry(db, admin_models.IXEmailTemplateMaster, payload, admin_models.IXEmailTemplateMaster.ID, id)
        if(result):
            if attachmentsPayload:
                deleteAttachments = queries.removeEntry(db, admin_models.IXEmailTemplateAttachment, admin_models.IXEmailTemplateAttachment.EMAIL_TEMPLATE_ID, id)
                if deleteAttachments:
                    emailTemplateAttachments = []
                    
                    # Handle both array and object structures
                    if isinstance(attachmentsPayload, list):
                        # If it's an array, process each item
                        for item in attachmentsPayload:
                            attachments = item.get('attachments', [])
                            place_holder = item.get('placeHolder', '')
                            for pay in attachments:
                                emailTemplateAttachments.append({
                                    "emailTemplateId": id, 
                                    "id": pay['id'], 
                                    "placeHolder": place_holder
                                })
                    else:
                        # If it's an object with attachments property
                        attachments = attachmentsPayload.get('attachments', [])
                        place_holder = attachmentsPayload.get('placeHolder', '')
                        for pay in attachments:
                            emailTemplateAttachments.append({
                                "emailTemplateId": id, 
                                "id": pay['id'], 
                                "placeHolder": place_holder
                            })
                    
                    if emailTemplateAttachments:
                        output = queries.createMultipleEntries(db, emailTemplateAttachments, admin_models.IXEmailTemplateAttachment)
                        if output:
                            return JSONResponse(
                                content=updated_response(
                                    data={"id": id},
                                    entity_name="Email Template"
                                ),
                                media_type="application/json",
                                status_code=200
                            )
                        else:
                            db.rollback()
                            return JSONResponse(
                                content=error_response(
                                    errors="Failed to update email template attachments",
                                    message="Email Template update failed",
                                    status_code="500"
                                ),
                                media_type="application/json",
                                status_code=500
                            )
                    else:
                        # No attachments to create, return success
                        return JSONResponse(
                            content=updated_response(
                                data={"id": id},
                                entity_name="Email Template"
                            ),
                            media_type="application/json",
                            status_code=200
                        )
                else:
                    db.rollback()
                    return JSONResponse(
                        content=error_response(
                            errors="Failed to delete existing attachments",
                            message="Email Template update failed",
                            status_code="500"
                        ),
                        media_type="application/json",
                        status_code=500
                    )
            else:
                return JSONResponse(
                    content=updated_response(
                        data={"id": id},
                        entity_name="Email Template"
                    ),
                    media_type="application/json",
                    status_code=200
                )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Email Template"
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