from managers import queries
from models import admin_models
from fastapi.responses import JSONResponse
from fastapi import status
from fastapi.encoders import jsonable_encoder
from utils.response_formatter import (
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)
def createFeature(db, response, payload):
    try:
        # Check if feature with same name and type already exists
        existing = db.query(admin_models.IXFeature).filter(
            admin_models.IXFeature.NAME == payload.get("name"),
            admin_models.IXFeature.TYPE == payload.get("type")
        ).first()
        if existing:
            return JSONResponse(
                content=error_response(
                    errors="Feature already exists",
                    message=f"Feature with name '{payload.get('name')}' and type '{payload.get('type')}' already exists.",
                    status_code="409"
                ),
                media_type="application/json",
                status_code=409
            )
        result = queries.createSingleEntry(db, payload, admin_models.IXFeature)
        return JSONResponse(
            content=created_response(data=result, entity_name="Feature"),
            media_type="application/json",
            status_code=201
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
    

def fetchFeaturesList(db, request, response):
    try:
        result = queries.fetchAll(db, admin_models.IXFeature)
        return JSONResponse(
            content=list_response(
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
    

def createFeaturesInModule(db, response, selectedFeaturesList):
    try:
        # result = queries.createMultipleEntries(db, payload, admin_models.IXPermission)
        updateFeaturesListPayload=[]
        createFeaturesListPayload=[]
        permission_id_list=[]
        max_permission_id = queries.getMaxNVarCharId(db, admin_models.IXPermission, 'ID', 'PER_')
        module_id=None
        for pay in selectedFeaturesList:
            permission_id= pay['permissionId']
            module_id = pay['moduleId']
            if ('id' not in pay ) or pay['id']==None:
                featureobj={'TYPE':pay["type"]  , "NAME":pay["name"]}
                featureid= queries.createSingleEntry(db, featureobj, admin_models.IXFeature)
                pay["id"]=featureid["id"]
            if permission_id and permission_id != "":
                updateFeaturesListPayload.append({"moduleId" : module_id, "featureId" : pay['id'],"id":permission_id}) 
                permission_id_list.append(permission_id)
            else:
                permission_id = f"PER_{max_permission_id}"
                createFeaturesListPayload.append({"moduleId" : module_id, "featureId" : pay['id'],"id":permission_id}) 
                permission_id_list.append(permission_id)
                max_permission_id += 1
        check = None
        if len(updateFeaturesListPayload) > 0:
            # check = queries.createMultipleEntries(db, selectedFeaturesListPayload, admin_models.IXPermission)
            check = queries.bulkUpdate(db, admin_models.IXPermission, updateFeaturesListPayload, True)
        if len(createFeaturesListPayload) > 0:
            check = queries.createMultipleEntries(db, createFeaturesListPayload, admin_models.IXPermission)
        # Delete permissions not in the new list
        db.flush()
        if len(permission_id_list) > 0:  # Only if there are some permissions to keep
            deleted = db.query(admin_models.IXPermission).filter(
                admin_models.IXPermission.MODULE_ID == module_id,
                ~admin_models.IXPermission.ID.in_(permission_id_list)
            ).delete(synchronize_session=False)
            db.commit()
            check=deleted
        else:  # If no permissions to keep, delete all for this module
            deleted = db.query(admin_models.IXPermission).filter(
                admin_models.IXPermission.MODULE_ID == module_id
            ).delete(synchronize_session=False)
            check=deleted
        db.commit()

        return JSONResponse(
            content=created_response(
                data={"features_added": len(selectedFeaturesList)},
                entity_name="Permission"
            ),
            media_type="application/json",
            status_code=201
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