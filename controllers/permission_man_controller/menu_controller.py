from datetime import datetime

from managers import queries, raw_queries
from models import admin_models
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from services import formatters
from utils.general_helpers import map_camelcase_to_snakecase
from utils.response_formatter import (
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)

def fetchMenuOnLanding(db, request, response, skip, limit, search):
    try:
        payload = (admin_models.IXMenu.NAME.contains(search))
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXMenu, skip, limit, payload, admin_models.IXMenu.UPDATED_ON)
        count = queries.getCount(db, admin_models.IXMenu, payload)
        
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

def createMenu(db, response, payload):
    try:
        result = queries.createSingleEntry(db, payload, admin_models.IXMenu)
        if(result['status']):
            return JSONResponse(
                content=created_response(
                    data=result.get('data'),
                    entity_name="Menu"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create menu",
                    message="Menu creation failed",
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

# def updMenu(db, response, payload, id):
#     try:
#         payload.pop('ID', None)
#         result = queries.updateSingleEntry(db, admin_models.IXMenu, payload, admin_models.IXMenu.ID, id)
#         if(result):
#             return JSONResponse(
#                 content=updated_response(
#                     data={"id": id},
#                     entity_name="Menu"
#                 ),
#                 media_type="application/json",
#                 status_code=200
#             )
#         else:
#             return JSONResponse(
#                 content=not_found_response(
#                     resource_type="Menu"
#                 ),
#                 media_type="application/json",
#                 status_code=404
#             )
#     except Exception as error:
#         db.rollback()
#         return JSONResponse(
#             content=server_error_response(
#                 message="Internal server error",
#                 error_details=str(error)
#             ),
#             media_type="application/json",
#             status_code=500
#         )

def patchMenuEntry(db, response, payload, id):
    try:
        # Remove fields that should not be updated
        payload.pop('ID', None)
        payload.pop('createdBy', None)
        payload.pop('createdOn', None)

        # Keep only fields that have non-None values
        filtered_payload = {k: v for k, v in payload.items() if v is not None}

        if not filtered_payload:
            # If no fields to update, return 404
            return JSONResponse(
                content=not_found_response(resource_type="Menu"),
                media_type="application/json",
                status_code=404
            )

        # Convert camelCase keys to snake_case (DB format)
        filtered_payload = map_camelcase_to_snakecase(filtered_payload)

        # Add the updated timestamp here
        filtered_payload['UPDATED_ON'] = datetime.now()

        # Must remove ID again after mapping to snake_case
        filtered_payload.pop('ID', None)

        # Perform the update query
        result = db.query(admin_models.IXMenu).filter(admin_models.IXMenu.ID == id).update(filtered_payload, synchronize_session=False)

        if result == 0:
            # If no records updated, ID not found
            return JSONResponse(
                content=not_found_response(resource_type="Menu"),
                media_type="application/json",
                status_code=404
            )

        # Commit the DB transaction to save changes
        db.commit()

        # Return success response
        return JSONResponse(
            content=updated_response(
                data={"id": id},
                entity_name="Menu"
            ),
            media_type="application/json",
            status_code=200
        )

    except Exception as error:
        # Rollback if any DB errors
        db.rollback()
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            media_type="application/json",
            status_code=500
        )

def fetchModuleViaMenu(db, response, menu_id,user):
    try:
        role_tuples=None
        if user:
            role_tuples=[]
            roles = raw_queries.fetchUserRoles(db,user)
            if type(roles)==list and len(roles)>0:
                for role in roles: 
                    role_tuples.append(role['name'])
                role_tuples = tuple(role_tuples)

            else : 
                role_tuples= tuple(roles.values())
        result = raw_queries.fetchModuleDetailsByMenu(db, menu_id,role_tuples)

        formatted_result = formatters.formateModuleByMenu(result)
        return JSONResponse(
            content=success_response(
                data=jsonable_encoder(formatted_result),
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

def deleteMenuEntry(db, response, id):
    try:
        entry = db.query(admin_models.IXMenu).filter(admin_models.IXMenu.ID == id).first()

        if not entry:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Menu"
                ),
                media_type="application/json",
                status_code=404
            )

        db.delete(entry)
        db.commit()

        return JSONResponse(
            content=deleted_response(
                entity_name="Menu"
            ),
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
