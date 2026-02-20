from models import admin_models
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from sqlalchemy import text
from models import admin_models
from fastapi.responses import JSONResponse
from utils.response_formatter import success_response, server_error_response, deleted_response


from utils.response_formatter import success_response, server_error_response, not_found_response, created_response, error_response
from managers import queries, raw_queries

def createRolePermission(db, request):

    try:
        existing = db.query(admin_models.IXRolePermission).filter(
            admin_models.IXRolePermission.ROLE_ID == request.get("roleId"),
            admin_models.IXRolePermission.PERMISSION_ID == request.get("permissionId")
        ).first()
        if existing:
            return JSONResponse(
                content=error_response(
                    errors="Role permission already exists",
                    message=f"Role permission with roleId '{request.get('roleId')}' and permissionId '{request.get('permissionId')}' already exists.",
                    status_code="409"
                ),
                media_type="application/json",
                status_code=409
            )
        
        role_permission = queries.createSingleEntry(db, request, admin_models.IXRolePermission)
        if role_permission['status']:
            return JSONResponse(
                content=created_response(
                    data=jsonable_encoder(role_permission), 
                    entity_name="Role Permission"
                ), 
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create role permission",
                    message="Role permission creation failed",
                    status_code="500"
                ),
                status_code=500
            )
    except Exception as e:
        db.rollback()
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(e)
            ),
            status_code=500
        )
    

def deleteRolePermission(db, payload):
    try:
        role_permission = db.query(admin_models.IXRolePermission).filter(admin_models.IXRolePermission.ROLE_ID == payload.get("roleId"), admin_models.IXRolePermission.PERMISSION_ID == payload.get("permissionId")).first()
        if not role_permission:
            return JSONResponse(content=not_found_response(resource_type="Role Permission"), status_code=404)
        db.delete(role_permission)
        db.commit()
        return  JSONResponse(
                content=deleted_response(
                    message="Role permission deleted successfully",
                    # data=jsonable_encoder(role_permission), 
                    entity_name="Role Permission"
                ), 
                status_code=201
            )
    except Exception as e:
        db.rollback()
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(e)
            ),
            status_code=500
        )

# def getPermissionsMenyByRoleMenuIdORM(db, menu_id: int, role_id: str):
#     try:
#         # 1. Fetch the top-level menu and validate the role
#         menu = db.query(admin_models.IXMenu).filter(admin_models.IXMenu.ID == menu_id).first()
#         role = db.query(admin_models.IXRoles).filter(admin_models.IXRoles.NAME == role_id).first()

#         if not menu:
#             return JSONResponse(content=not_found_response(resource_type="Menu"), status_code=404)
#         if not role:
#             return JSONResponse(content=not_found_response(resource_type=f"Role '{role_id}'"), status_code=404)

#         # 2. Get all permission IDs enabled for this specific role for efficient lookup
#         enabled_permissions = {
#             p.PERMISSION_ID for p in db.query(admin_models.IXRolePermission.PERMISSION_ID)
#             .filter(admin_models.IXRolePermission.ROLE_ID == role.ID).all()
#         }

#         # 3. Fetch all modules and their associated permissions for the entire menu at once
#         all_modules_for_menu = db.query(admin_models.IXModule).filter(admin_models.IXModule.MENU_ID == menu_id).all()
        
#         # Get all features and permissions to avoid N+1 query problems inside the loop
#         all_features = db.query(admin_models.IXFeature).all()
#         all_permissions = db.query(admin_models.IXPermission).all()

#         modules_by_id = {str(m.ID): m for m in all_modules_for_menu}
        
#         # --- Helper function to process features for a module ---
#         def get_features_for_module(module_id):
#             features_list = []
#             # Find all permissions linked to this module
#             module_permissions = [p for p in all_permissions if p.MODULE_ID == module_id]
#             for p in module_permissions:
#                 # Find the feature details for this permission
#                 feature_details = next((f for f in all_features if f.ID == p.FEATURE_ID), None)
#                 if feature_details:
#                     features_list.append({
#                         "id": str(feature_details.ID),
#                         "name": feature_details.NAME,
#                         "type": feature_details.TYPE,
#                         "permissionId": p.ID,
#                         "isEnabled": str(p.ID in enabled_permissions).lower()
#                     })
#             return features_list

#         # 4. Build the nested structure
#         module_tree = {}
#         root_modules = []

#         for module in all_modules_for_menu:
#             module_id_str = str(module.ID)
#             module_data = {
#                 "id": module_id_str,
#                 "name": module.NAME,
#                 "parentId": str(module.PARENT_ID),
#                 "isSection": module.IS_SECTION,
#                 "routeUrl": module.ROUTE_URL,
#                 "svg": module.SVG,
#                 "icon": module.ICON or "",
#                 "order": str(module.MODULE_ORDER) if module.MODULE_ORDER else "0",
#                 "features": get_features_for_module(module.ID),
#                 "subModules": []
#             }
#             module_tree[module_id_str] = module_data

#         for module_id_str, module_data in module_tree.items():
#             parent_id_str = module_data["parentId"]
#             if parent_id_str != "0" and parent_id_str in module_tree:
#                 module_tree[parent_id_str]["subModules"].append(module_data)
#             else:
#                 root_modules.append(module_data)
        
#         # 5. Assemble the final response
#         response_data = {
#             "id": str(menu.ID),
#             "name": menu.NAME,
#             "managedBy": menu.MANAGED_BY,
#             "modules": sorted(root_modules, key=lambda x: int(x['order']))
#         }

#         return JSONResponse(
#             content=success_response(data=response_data, message="Permissions fetched successfully"),
#             status_code=200
#         )
#     except Exception as e:
#         db.rollback()
#         return JSONResponse(
#             content=server_error_response(message="Internal server error", error_details=str(e)),
#             status_code=500
#         )
    

# from sqlalchemy import text
# from models import admin_models
# from fastapi.responses import JSONResponse
# from utils.response_formatter import success_response, server_error_response


def getPermissionsByMenyRoleIdSql(db, menu_id: int, role_id: str):
    try:
        # --- Part 1: Fetch Menu and Role Details for Validation ---
        menu = db.query(admin_models.IXMenu).filter(admin_models.IXMenu.ID == menu_id).first()
        role = db.query(admin_models.IXRoles).filter(admin_models.IXRoles.NAME == role_id).first()
        if not menu or not role:
            return JSONResponse(content=not_found_response(resource_type="Menu or Role"), status_code=404)

        # --- Part 2: Execute the Corrected Raw SQL Query ---

        # results = db.execute(sql_query, {"menu_id": menu_id, "role_id": role_id}).mappings().all()
        results = raw_queries.nestedModuleList(db, menu_id, role_id)

        # --- Part 3: Process the Flat List into a Nested Dictionary ---
        modules_dict = {}
        for row in results:
            module_id = str(row['module_id'])
            if module_id not in modules_dict:
                modules_dict[module_id] = {
                    "id": module_id,
                    "nameEn": row['module_name_en'],
                    "nameAr": row['module_name_ar'],
                    "parentId": str(row['module_parent_id']),
                    "isSection": row['module_is_section'],
                    "routeUrl": row['module_route_url'],
                    "svg": row['module_svg'],
                    "icon": row['module_icon'] or "",
                    "order": str(row['module_order']) if row['module_order'] else "0",
                    "features": [],
                    "subModules": []
                }
            
            modules_dict[module_id]["features"].append({
                "id": str(row['feature_id']),
                "name": row['feature_name'],
                "type": row['feature_type'],
                "permissionId": row['permission_id'],
                "isEnabled": row['is_enabled']
            })

        # --- Part 4: Build the Hierarchy (Parent-Child Relationships) ---
        root_modules = []
        for module_id, module_data in modules_dict.items():
            parent_id = module_data["parentId"]
            if parent_id != "0" and parent_id in modules_dict:
                modules_dict[parent_id]["subModules"].append(module_data)
            else:
                root_modules.append(module_data)

        # --- Part 5: Assemble the Final JSON Response ---
        response_data = {
            "id": str(menu.ID),
            "name": menu.NAME,
            "managedBy": menu.MANAGED_BY,
            "modules": sorted(root_modules, key=lambda x: int(x['order']))
        }
        
        return JSONResponse(
            content=success_response(data=response_data, message="Permissions fetched successfully"),
            status_code=200
        )
    except Exception as e:
        db.rollback()
        return JSONResponse(
            content=server_error_response(message="Internal server error", error_details=str(e)),
            status_code=500
        )            