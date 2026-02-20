from managers import queries
from fastapi.responses import JSONResponse, FileResponse
from models import admin_models
from fastapi.encoders import jsonable_encoder
import os
from config import UPLOAD_FOLDER
import aiofiles
import uuid
from utils.response_formatter import (
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)
import base64

async def uploadFileAsAttachment(db, request, response, user):
    try:
        payload = request.dict() if hasattr(request, "dict") else request
        
        # Check if fileContent is present
        if 'fileContent' not in payload or not payload.get('fileContent'):
            return JSONResponse(
                content=error_response(
                    errors="Missing file content",
                    message="fileContent field is required in the request payload",
                    status_code="400"
                ),
                media_type="application/json",
                status_code=400
            )
        
        # Extract file info
        file_name = payload.get("fileName")
        file_type = payload.get("fileType")
        file_content_data_url = payload.get("fileContent", {}).get("content", "")
        # Extract base64 part
        if "," in file_content_data_url:
            base64_str = file_content_data_url.split(",", 1)[1]
        else:
            base64_str = file_content_data_url
        # Decode base64 to bytes
        file_bytes = base64.b64decode(base64_str)
        # Generate unique file name
        unique_name = f"{uuid.uuid4()}_{file_name}"
        file_location = os.path.join(UPLOAD_FOLDER, unique_name)
        # Normalize the path to use correct separators for the current OS
        file_location = os.path.normpath(file_location)
        # Save file
        async with aiofiles.open(file_location, 'wb') as out_file:
            await out_file.write(file_bytes)
        # Prepare DB payload
        count = queries.getMaxNVarCharId(db, admin_models.IXAttachmentInfo, "ID", "ATT_")
        new_id = f"ATT_{count}"
        payload['id'] = new_id
        payload['uploadedBy'] = user
        payload['createdBy'] = user
        payload['filepath'] = file_location
        payload['fileName'] = file_name
        payload['fileType'] = file_type
        payload['isLinked'] = False
        # Remove fileContent from payload if not needed in DB
        payload.pop('fileContent', None)
        result = queries.createSingleEntry(db, payload, admin_models.IXAttachmentInfo)
        print('result after dict conversion', result)
        if result['status']:
            userObj = db.query(admin_models.IXUserDetails).filter(admin_models.IXUserDetails.USER_ID == user).first()
            fullNameAr= userObj.FULL_NAME_AR 
            fullName= userObj.FULL_NAME
            return JSONResponse(
                content=created_response(
                    data={
                        "id": result['id'],
                        "isLinked": result['object']['isLinked'],
                        "requestId": result['object']['requestId'],
                        "attTypeId": result['object']['attachmentTypeId'],
                        "updatedBy" : result['object']['createdBy'],
                        "uploadedOn" : result['object']['createdDate'],
                        "fullNameAr" : fullNameAr,
                        "fullName" : fullName
                    },
                    entity_name="Attachment"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create attachment",
                    message="Attachment creation failed",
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
    

def deleteFileAsAttachment(db, request, response, id, source):
    try:
        file_result = queries.fetchWithConditions(db, admin_models.IXAttachmentInfo, "None", (admin_models.IXAttachmentInfo.ID == id))
        file_path = jsonable_encoder(file_result)
        
        if not file_path or len(file_path) == 0:
            return JSONResponse(
                content=not_found_response(
                    resource_type="File"
                ),
                media_type="application/json",
                status_code=404
            )
        
        # Get file path with correct case and normalize it
        file_path_str = file_path[0].get('FILEPATH') or file_path[0].get('filepath')
        if file_path_str:
            file_path_str = os.path.normpath(file_path_str)
        
        # Remove the file from disk
        if file_path_str and os.path.exists(file_path_str):
            os.remove(file_path_str)
        
        
        if not file_path or len(file_path) == 0:
            return JSONResponse(
                content=not_found_response(
                    resource_type="File"
                ),
                media_type="application/json",
                status_code=404
            )
        
        # Get file path with correct case and normalize it
        file_path_str = file_path[0].get('FILEPATH') or file_path[0].get('filepath')
        if file_path_str:
            file_path_str = os.path.normpath(file_path_str)
        
        # Remove the file from disk
        if file_path_str and os.path.exists(file_path_str):
            os.remove(file_path_str)
        
        result = queries.removeEntry(db, admin_models.IXAttachmentInfo, admin_models.IXAttachmentInfo.ID, id)
        if(result):
            #checking if request is from email template to remove attachment from email template
            if source == 'emailTemplate':
                result = queries.removeEntry(db, admin_models.IXEmailTemplateAttachment, admin_models.IXEmailTemplateAttachment.ID, id)
                if result:
                    return JSONResponse(
                        content=deleted_response(
                            entity_name="Attachment"
                        ),
                        media_type="application/json",
                        status_code=200
                    )   
                else:
                    return JSONResponse(
                        content=not_found_response(
                            resource_type="File"
                        ),
                        media_type="application/json",
                        status_code=404
                    )
            return JSONResponse(
                content=deleted_response(
                    entity_name="Attachment"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="File"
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
    
def downloadFile(db, request, response, id):
    try:
        file_result = queries.fetchWithConditions(db, admin_models.IXAttachmentInfo, "None", (admin_models.IXAttachmentInfo.ID == id))
        file_path = jsonable_encoder(file_result)
        
        # Check if file exists in database
        if not file_path or len(file_path) == 0:
            return JSONResponse(
                content=not_found_response(
                    resource_type="File"
                ),
                status_code=404,
                media_type="application/json"
            )
        
        # Get file info with correct case
        file_info = file_path[0]
        file_path_str = file_info.get('FILEPATH') or file_info.get('filepath')
        file_name = file_info.get('FILE_NAME') or file_info.get('fileName')
        file_type = file_info.get('FILE_TYPE') or file_info.get('fileType')
        
        # Normalize the file path to handle incorrect separators
        if file_path_str:
            file_path_str = os.path.normpath(file_path_str)
        # Check if file exists in database
        if not file_path or len(file_path) == 0:
            return JSONResponse(
                content=not_found_response(
                    resource_type="File"
                ),
                status_code=404,
                media_type="application/json"
            )
        
        # Get file info with correct case
        file_info = file_path[0]
        file_path_str = file_info.get('FILEPATH') or file_info.get('filepath')
        file_name = file_info.get('FILE_NAME') or file_info.get('fileName')
        file_type = file_info.get('FILE_TYPE') or file_info.get('fileType')
        
        # Normalize the file path to handle incorrect separators
        if file_path_str:
            file_path_str = os.path.normpath(file_path_str)
        
        # Check if file exists on disk
        if not file_path_str or not os.path.exists(file_path_str):
            return JSONResponse(
                content=not_found_response(
                    resource_type="File"
                ),
                status_code=404,
                media_type="application/json"
            )
        
        # Read file and convert to base64
        try:
            with open(file_path_str, 'rb') as file:
                file_bytes = file.read()
                file_base64 = base64.b64encode(file_bytes).decode('utf-8')
        except Exception as read_error:
            return JSONResponse(
                content=error_response(
                    errors="Failed to read file",
                    message="File read error",
                    status_code="500"
                ),
                status_code=500,
                media_type="application/json"
            )
        
        # Prepare response data
        response_data = {
            "id": file_info.get('ID') or file_info.get('id'),
            "requestId": file_info.get('REQUEST_ID') or file_info.get('requestId'),
            "type": file_info.get('TYPE') or file_info.get('type'),
            "fileType": file_type,
            "fileName": file_name,
            "attTypeId": file_info.get('ATTACHMENT_TYPE_ID') or file_info.get('attTypeId'),
            "filePath": file_path_str,
            "size": file_info.get('SIZE') or file_info.get('size'),
            "status": file_info.get('STATUS') or file_info.get('status'),
            "cloneId": file_info.get('CLONE_ID') or file_info.get('cloneId'),
            "sourceOfUpload": file_info.get('SOURCE_OF_UPLOAD') or file_info.get('sourceOfUpload'),
            "expiryDate": file_info.get('EXPIRY_DATE') or file_info.get('expiryDate'),
            "isLinked": file_info.get('IS_LINKED') or file_info.get('isLinked'),
            "fileContent": {
                "content": f"data:{file_type};base64,{file_base64}"
            }
        }
        
        return JSONResponse(
            content=success_response(
                data=response_data,
                message="File data retrieved successfully"
            ),
            status_code=200,
            media_type="application/json"
        )
        
    except Exception as error:
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            status_code=500,
            media_type="application/json"
        )

def createAttachment(db, response, payload, file_location):
    try:
        result = queries.createSingleEntry(db, payload, admin_models.IXAttachment)
        if(result['status']):
            return JSONResponse(
                content=created_response(
                    data={
                        "file_location": file_location,
                        "ID": result['id']
                    },
                    entity_name="Attachment"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create attachment",
                    message="Attachment creation failed",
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

def deleteAttachment(db, response, id):
    try:
        result = queries.removeEntry(db, admin_models.IXAttachment, admin_models.IXAttachment.ID, id)
        if(result):
            return JSONResponse(
                content=deleted_response(
                    entity_name="Attachment"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="File"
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

def fetchAttachment(db, response, id):
    try:
        payload = (admin_models.IXAttachment.ID == id)
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXAttachment, 0, 1, payload, admin_models.IXAttachment.UPDATED_ON)
        if result:
            return JSONResponse(
                content=single_item_response(
                    data=jsonable_encoder(result[0]) if result else None,
                    message="Success"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="File"
                ),
                status_code=404,
                media_type="application/json"
            )
    except Exception as error:
        return JSONResponse(
            content=server_error_response(
                message="Internal server error",
                error_details=str(error)
            ),
            status_code=500,
            media_type="application/json"
        )