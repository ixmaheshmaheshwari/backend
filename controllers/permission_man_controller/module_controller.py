from managers import queries
from models import admin_models
from fastapi.responses import JSONResponse
from utils.response_formatter import (
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)
    
def createFeature(db,  payload):
    try:
        result = queries.createSingleEntry(db, payload, admin_models.IXFeature)
        return result['id']
    except Exception as error:
        print('Feature error',error)
        db.rollback()
        return None

def createModule(db, response, payload):
    try :
        selectedFeaturesList = payload.pop('features')

        existing = db.query(admin_models.IXModule).filter(
            admin_models.IXModule.MENU_ID == payload.get("menuId"),
            admin_models.IXModule.NAME_EN == payload.get("nameEn")
        ).first()
        if existing:
            return JSONResponse(
                content=error_response(
                    errors="Model already exists",
                    message=f"Model with this name is already exists.",
                    status_code="400"
                ),
                media_type="application/json",
                status_code=400
            )
        

        result = queries.createSingleEntry(db, payload, admin_models.IXModule)
        permission_id = queries.getMaxNVarCharId(db, admin_models.IXPermission, "ID", "PER_")

        if selectedFeaturesList is None:
            return JSONResponse(
                content=created_response(
                     data=result.get('data'),
                        entity_name="Module"
                ),
                media_type="application/json",
                status_code=201
            )


        if(result['status']):
            selectedFeaturesListPayload = [ ]
            for pay in selectedFeaturesList:
                if 'id' not in pay or pay['id'] is None:
                    feature_id = createFeature(db,  {"name": pay['name'], "type": pay['type']})
                    if feature_id:
                        pay['id'] = feature_id
                    else:
                        return JSONResponse(
                            content=error_response( 
                                errors="Failed to create feature",
                                message="Feature creation failed",
                                status_code="500"
                            ),
                            media_type="application/json",
                            status_code=500
                        )
                selectedFeaturesListPayload.append({ "id" : "PER_"+str(permission_id) ,"moduleId" : result['id'], "featureId" : pay['id']})
                permission_id += 1
            print('selectedFeaturesListPayload',selectedFeaturesListPayload)

            check = queries.createMultipleEntries(db, selectedFeaturesListPayload, admin_models.IXPermission)
            if(check):
                return JSONResponse(
                    content=created_response(
                        data=result.get('data'),
                        entity_name="Module"
                    ),
                    media_type="application/json",
                    status_code=201
                )
            else:
                db.rollback()
                return JSONResponse(
                    content=error_response(
                        errors="Failed to create module permissions",
                        message="Module creation failed",
                        status_code="500"
                    ),
                    media_type="application/json",
                    status_code=500
                )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create module",
                    message="Module creation failed",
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
    

# RESTRICT USER TO SEND EXISTING PERMISSIONS IN REQUEST BODY
def updModule(db, response, payload, module_id):
    try:
        print('payload',payload)
        payload.pop('id')
        selectedFeaturesList = payload.pop('features')
        print('selectedFeaturesList',selectedFeaturesList)
        result = queries.updateSingleEntry(db, admin_models.IXModule, payload, admin_models.IXModule.ID, module_id)
        max_permission_id = queries.getMaxNVarCharId(db, admin_models.IXPermission, "ID", "PER_")
        check=True
        print(' --- ' , selectedFeaturesList)
        if(result):
            updateFeaturesListPayload=[]
            createFeaturesListPayload=[]
            permission_id_list=[]
            for pay in selectedFeaturesList:
                print(" ==== ", pay)
                permission_id= pay['permissionId']
                if ('id' not in pay ) or pay['id']==None:
                    featureobj={'TYPE':pay["type"]  , "NAME":pay["name"]}
                    featureid= queries.createSingleEntry(db, featureobj, admin_models.IXFeature)
                    pay["id"]=featureid["id"]

                if permission_id and permission_id != "":
                    updateFeaturesListPayload.append({"moduleId" : pay['moduleId'], "featureId" : pay['id'],"id":permission_id}) 
                    permission_id_list.append(permission_id)
                else:
                    permission_id = f"PER_{max_permission_id}"
                    createFeaturesListPayload.append({"moduleId" : pay['moduleId'], "featureId" : pay['id'],"id":permission_id}) 
                    permission_id_list.append(permission_id)
                    max_permission_id += 1
            if len(updateFeaturesListPayload) > 0:
                # check = queries.createMultipleEntries(db, selectedFeaturesListPayload, admin_models.IXPermission)
                check = queries.bulkUpdate(db, admin_models.IXPermission, updateFeaturesListPayload, True)
            if len(createFeaturesListPayload) > 0:
                check = queries.createMultipleEntries(db, createFeaturesListPayload, admin_models.IXPermission)
            # Delete permissions not in the new list
            db.flush()
            print('FLUSH')
            if len(permission_id_list) > 0:  # Only if there are some permissions to keep
                deleted = db.query(admin_models.IXPermission).filter(
                    admin_models.IXPermission.MODULE_ID == module_id,
                    ~admin_models.IXPermission.ID.in_(permission_id_list)
                ).delete(synchronize_session=False)
                db.commit()
                existing = db.query(admin_models.IXPermission).filter(
                    admin_models.IXPermission.MODULE_ID == module_id
                ).all()

            else:  # If no permissions to keep, delete all for this module
                deleted = db.query(admin_models.IXPermission).filter(
                    admin_models.IXPermission.MODULE_ID == module_id
                ).delete(synchronize_session=False)
                db.commit()
            # db.flush()
            print('check',check)
            if(check):
                return JSONResponse(
                    content=updated_response(
                        data={"id": module_id},
                        entity_name="Module"
                    ),
                    media_type="application/json",
                    status_code=200
                )
            else:
                db.rollback()
                return JSONResponse(
                    content=error_response(
                        errors="Failed to update module permissions",
                        message="Module update failed",
                        status_code="500"
                    ),
                    media_type="application/json",
                    status_code=500
                )
        else:
            db.rollback()
            return JSONResponse(
                content=not_found_response(
                    resource_type="Module"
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

def updateModuleOrderEntry(db, response, payload):
    try:
        drag_module_id = int(payload.get('dragModuleId'))
        drop_module_id = int(payload.get('dropModuleId'))
        menu_id = int(payload.get('menuId'))

        if not drag_module_id or not drop_module_id or not menu_id:
            return JSONResponse(
                content=error_response(
                    errors="Missing required fields: dragModuleId, dropModuleId, menuId",
                    message="Validation Failed",
                    status_code="400"
                ),
                media_type="application/json",
                status_code=400
            )

        # Validate that drag and drop modules are different
        if drag_module_id == drop_module_id:
            return JSONResponse(
                content=error_response(
                    errors="Drag and Drop Module IDs cannot be the same",
                    message="Invalid operation",
                    status_code="400"
                ),
                media_type="application/json",
                status_code=400
            )

        drag_module = db.query(admin_models.IXModule).filter(admin_models.IXModule.ID == drag_module_id).first()
        drop_module = db.query(admin_models.IXModule).filter(admin_models.IXModule.ID == drop_module_id).first()

        if not drag_module or not drop_module:
            return JSONResponse(
                content=error_response(
                    errors="Drag or Drop Module ID not found.",
                    message="Module not found",
                    status_code="404"
                ),
                media_type="application/json",
                status_code=404
            )

        # Validate that both modules belong to the same menu and parent
        if drag_module.MENU_ID != menu_id or drop_module.MENU_ID != menu_id:
            return JSONResponse(
                content=error_response(
                    errors="Modules must belong to the specified menu.",
                    message="Invalid operation",
                    status_code="400"
                ),
                media_type="application/json",
                status_code=400
            )

        if drag_module.PARENT_ID != drop_module.PARENT_ID:
            return JSONResponse(
                content=error_response(
                    errors="Drag and Drop Module are not in the same parent.",
                    message="Invalid operation",
                    status_code="400"
                ),  
                media_type="application/json",
                status_code=400
            )

        parent_id = drag_module.PARENT_ID
        
        # Get all modules in the same parent, ordered by current module_order
        modules = db.query(admin_models.IXModule).filter(
            admin_models.IXModule.MENU_ID == menu_id, 
            admin_models.IXModule.PARENT_ID == parent_id
        ).order_by(admin_models.IXModule.MODULE_ORDER).all()

        if not modules:
            return JSONResponse(
                content=error_response(
                    errors="No modules found for the specified criteria.",
                    message="No modules found",
                    status_code="404"
                ),
                media_type="application/json",
                status_code=404
            )

        # Create a list of module IDs in their current order
        module_ids = [module.ID for module in modules]
        
        # Find current positions
        drag_index = module_ids.index(drag_module_id)
        drop_index = module_ids.index(drop_module_id)
        
        print(f"Current order: {module_ids}")
        print(f"Drag module {drag_module_id} at position {drag_index}")
        print(f"Drop module {drop_module_id} at position {drop_index}")
        
        # Remove the drag module from its current position
        module_ids.pop(drag_index)
        
        # Insert the drag module at the drop position
        # If dropping after the current position, we need to adjust the index
        if drag_index < drop_index:
            # Moving forward: insert at the same position as drop
            module_ids.insert(drop_index, drag_module_id)
        else:
            # Moving backward: insert at the position where drop was
            module_ids.insert(drop_index, drag_module_id)
        
        print(f"New order: {module_ids}")
        
        # Update all module orders in the database using individual updates
        try:
            for new_index, module_id in enumerate(module_ids, start=1):
                db.query(admin_models.IXModule).filter(
                    admin_models.IXModule.ID == module_id
                ).update(
                    {"MODULE_ORDER": new_index}, 
                    synchronize_session=False
                )
            
            db.commit()
            print(f"Successfully updated module orders. New order: {module_ids}")
            
        except Exception as update_error:
            db.rollback()
            print(f"Error updating module orders: {str(update_error)}")
            return JSONResponse(
                content=error_response(
                    errors="Failed to update module orders in database",
                    message="Module order update failed",
                    status_code="500"
                ),
                media_type="application/json",
                status_code=500
            )

        return JSONResponse(
            content=success_response(
                data={
                    "dragModuleId": drag_module_id,
                    "dropModuleId": drop_module_id,
                    "newOrder": module_ids,
                    "message": f"Successfully moved module {drag_module_id} to position {drop_index + 1}"
                },
                message="Module order updated successfully"
            ),
            media_type="application/json",
            status_code=200
        )

    except Exception as error:
        db.rollback()
        print(f"Error in updateModuleOrderEntry: {str(error)}")
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            media_type="application/json",
            status_code=500
        )