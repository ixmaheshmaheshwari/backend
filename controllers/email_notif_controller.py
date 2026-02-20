from sqlalchemy import and_
from managers import queries, raw_queries
from models import admin_models
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import HTTPException
from services import formatters
from utils.response_formatter import (
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)

def fetchAndSearchEmailNotifications(db, request, response, skip, limit, search, interface_id):
    try:
        filters = []

        if search:
            filters.append(admin_models.IXEmailNotificatons.EMAIL_NAME.contains(search))

        if interface_id is not None:
            filters.append(admin_models.IXEmailNotificatons.INTERFACE_ID == int(interface_id))

        payload = and_(*filters) if filters else True  # If no filters, fetch all

        result = queries.fetchWithPaginationAndSearch(
            db,
            admin_models.IXEmailNotificatons,
            skip,
            limit,
            payload,
            admin_models.IXEmailNotificatons.UPDATED_ON
        )

        count = queries.getCount(db, admin_models.IXEmailNotificatons, payload)
        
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

def fetchParticularEmailNotifications(db, request, response, id, interface_id):
    try:
        print(id, interface_id)
        result = raw_queries.fetchEmailNotifAndDetails(db, id, interface_id)
        formatted_result = formatters.formatParticularEmailNotification(result)
        return JSONResponse(content={
                                "output": jsonable_encoder(formatted_result),
                                "message": "Email Notification details fetched successfully",
                                "errors": [
                                    {
                                        "status": "Success",
                                        "code": 0,
                                        "detail": None
                                    }
                                ]
                            },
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

def createEmailNotification(db, response, notifPayload):
    try:
        roles = notifPayload.pop('roles', None)
        users = notifPayload.pop('users', None)
        etContent = notifPayload.pop('emailContent', None)
        result = queries.createSingleEntry(db, notifPayload, admin_models.IXEmailNotificatons)
        if(result['status']):
            if(etContent):
                for content in etContent:
                    content['EMAIL_NOTIFICATION_ID'] = result['id']
                queries.createMultipleEntries(db, etContent, admin_models.IXEmailNotificatonsContent)
            else:
                db.rollback()
                raise HTTPException(status_code=400, detail="Email Template Content Unavailable")
            
            if(len(roles)):
                for role in roles:
                    role['EMAIL_NOTIFICATION_ID'] = result['id']
                queries.createMultipleEntries(db, roles, admin_models.IXEmailRoles)
            
            if(len(users)):
                for user in users:
                    user['EMAIL_NOTIFICATION_ID'] = result['id']
                queries.createMultipleEntries(db, users, admin_models.IXEmailUsers)
            # ADD USER INSERTION 
            return JSONResponse(
                content=created_response(
                    data=result.get('data'),
                    entity_name="Email Notification"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create email notification",
                    message="Email Notification creation failed",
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

def updEmailNotification(db, response, notifPayload, et_id):
    try:
        notifPayload.pop('id', None)
        roles = notifPayload.pop('roles', None)
        users = notifPayload.pop('users', None)
        etContent = notifPayload.pop('emailContent', None)
        print(notifPayload)
        result = queries.updateSingleEntry(db, admin_models.IXEmailNotificatons, notifPayload, admin_models.IXEmailNotificatons.ID, et_id, auto_commit=False)
        if(result):
            if(etContent):
                queries.bulkUpdate(db, admin_models.IXEmailNotificatonsContent, etContent, auto_commit=False)
            else:
                db.rollback()
                raise HTTPException(status_code=400, detail="Notifications content not available")
            if(len(roles)):
                queries.bulkUpdate(db, admin_models.IXEmailRoles, roles, auto_commit=False)
            
            if(len(users)):
                queries.bulkUpdate(db, admin_models.IXEmailUsers, users, auto_commit=False)
            # ADD USER UPDATE
            db.commit()
            return JSONResponse(
                content=updated_response(
                    data={"id": et_id},
                    entity_name="Email Notification"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Email Notification"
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

def deleteEmailNotification(db, response, et_id):
    try:
        # NOT DELETING EMAIL USERS
        queries.removeEntry(db, admin_models.IXEmailRoles, admin_models.IXEmailRoles.EMAIL_NOTIFICATION_ID, et_id, auto_commit=False)
        queries.removeEntry(db, admin_models.IXEmailUsers, admin_models.IXEmailUsers.EMAIL_NOTIFICATION_ID, et_id, auto_commit=False)
        queries.removeEntry(db, admin_models.IXExceptionNotification, admin_models.IXExceptionNotification.EMAIL_NOTIFICATION_ID, et_id, auto_commit=False)
        deleteContentEntry = queries.removeEntry(db, admin_models.IXEmailNotificatonsContent, admin_models.IXEmailNotificatonsContent.EMAIL_NOTIFICATION_ID, et_id, auto_commit=False)
        if(deleteContentEntry):
            deleteMain = queries.removeEntry(db, admin_models.IXEmailNotificatons, admin_models.IXEmailNotificatons.ID, et_id, auto_commit=False)
            if(deleteMain):
                db.commit()
                return JSONResponse(
                    content=deleted_response(
                        entity_name="Email Notification"
                    ),
                    media_type="application/json",
                    status_code=200
                )
            else:
                db.rollback()
                return JSONResponse(
                    content=not_found_response(
                        resource_type="Email Notification"
                    ),
                    media_type="application/json",
                    status_code=404
                )
        else:
            db.rollback()
            return JSONResponse(
                content=not_found_response(
                    message="Content entry not found",
                    resource_type="Email Notification Content"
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