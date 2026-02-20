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

def fetchAttachmentServices(db, request, response, skip, limit, search):
    try:
        # result = raw_queries.fetchAttachmentMasterData(db, limit,search, skip)
        payload = (admin_models.IXAttachmentServices.NAME.contains(search))
        result = queries.fetchWithPaginationAndSearch(db, admin_models.IXAttachmentServices, skip, limit, payload,admin_models.IXAttachmentServices.UPDATED_ON)
        # result = raw_queries.getAttachmentWithNames(db)
        # formatted_result = formatters.formatAttachmentMaster(result)
        # count = result[0][0] if result and result[0] and result[0][0] is not None else 0
        return JSONResponse(
            content=success_response(
                data=result , #jsonable_encoder(result),
                message="Attachment master details fetched successfully"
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


def createAttachmentService(db, response, payload):
    try:
        
        count = queries.getMaxNVarCharId(db, admin_models.IXAttachmentServices, "ID", "ATTSER_")
        new_id = f"ATTSER_{count}"
        payload['id'] = new_id
        # attachmentNames = payload.pop('attachmentNames')
        output = queries.createSingleEntry(db, payload, admin_models.IXAttachmentServices)

        # idcount = db.query(admin_models.IXAttachmentNames).count()
        # idcount +=1 
        # # newAttachmentNames = [{"ID" : idcount , "ATT_MASTER_ID" : new_id, "LANG_ID" : pay['langId'], "NAME" : pay['name']} for pay in attachmentNames]
        # newAttachmentNames = []
        # for pay in attachmentNames:
        #     newAttachmentNames.append({
        #         "ID": 'ATTN_'+str(idcount),
        #         "ATT_MASTER_ID": new_id,
        #         "LANG_ID": pay['langId'],
        #         "NAME": pay['name']
        #     })
        #     idcount += 1
            
        # output = queries.createMultipleEntries(db, newAttachmentNames, admin_models.IXAttachmentNames)

        if(output['status']):
            return JSONResponse(
                content=created_response(
                    data=output,
                    entity_name="Attachment Service"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create attachment service",
                    message="Attachment Service creation failed",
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


def updateAttachmentServiceData(db, response, payload, id):
    try:
        payload.pop('ID', None)
        # attachmentNames = payload.pop('attachmentNames')
        result = queries.updateSingleEntry(db, admin_models.IXAttachmentMaster, payload, admin_models.IXAttachmentMaster.ID, id)

        if(result):
            # queries.bulkUpdate(db, admin_models.IXAttachmentNames, attachmentNames)
            return JSONResponse(
                content=updated_response(
                    data={"id": id},
                    entity_name="Attachment Service"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Attachment Service"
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
    
def fetchAllSections(db,serviceid):
    try:
        # sections = db.query(admin_models.IXAttachmentSections).all()
        result = queries.fetchWithConditions(db, admin_models.IXAttachmentSections, None, admin_models.IXAttachmentSections.ATTACHMENT_SERVICE_ID == serviceid)
        return JSONResponse(
            content=success_response(
                data=jsonable_encoder(result),
                message="All sections fetched successfully"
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

def fetchSectionsByServiceId(db, service_id):
    try:
        sections = queries.fetchWithConditions(db, admin_models.IXAttachmentSections, None, admin_models.IXAttachmentSections.ATTACHMENT_SERVICE_ID == service_id)

        return JSONResponse(
            content=success_response(
                data=jsonable_encoder(sections),
                message="Sections for service ID fetched successfully"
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


def fetchAttachmentTypesBySectionId(db, section_id):
    try:
        sections = queries.fetchWithConditions(db,admin_models.IXAttachmentConfig,None,admin_models.IXAttachmentConfig.SECTION_ID == section_id)
        newsections=[]
        for section in sections:
            master_id = section['attachmentMasterId']
            attachment_names = queries.fetchWithConditions(db,admin_models.IXAttachmentNames,None,admin_models.IXAttachmentNames.ATT_MASTER_ID == master_id)
            tmpobj = {"id":master_id,"attachmentNames":attachment_names}
            section['attachmentDetail'] = tmpobj
            newsections.append(section)
        return JSONResponse(
            content=success_response(
                data=jsonable_encoder(newsections),
                message="Sections for service ID fetched successfully"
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


def createSection(db, response, payload):
    try:
        # count = db.query(admin_models.IXAttachmentSections).count()
        # if not count:
        #     count = 0
        # new_id = f"ATTSEC_{count + 1}"
        # payload['id'] = new_id
        # print('payload', type(payload), new_id, payload)
        output = queries.createSingleEntry(db, payload, admin_models.IXAttachmentSections)
        if output['status']:
            return JSONResponse(
                content=created_response(
                    data=output,
                    entity_name="Attachment Section"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create attachment section",
                    message="Attachment Section creation failed",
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

def createAttachmentConfig(db, response, payload):
    try:
        # print('payload - ',payload)
        count = queries.getMaxNVarCharId(db, admin_models.IXAttachmentConfig, "ID", "ATTCONF_")
        new_id = f"ATTCONF_{count}"
        payload['id'] = new_id

        output = queries.createSingleEntry(db, payload, admin_models.IXAttachmentConfig)
        if output['status']:
            return JSONResponse(
                content=created_response(
                    data=output,
                    entity_name="Attachment Type"
                ),
                media_type="application/json",
                status_code=201
            )
        else:
            db.rollback()
            return JSONResponse(
                content=error_response(
                    errors="Failed to create attachment type",
                    message="Attachment Type creation failed",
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
def updateSection(db, response, payload, section_id):
    try:
        payload.pop('ID', None)
        result = queries.updateSingleEntry(
            db,
            admin_models.IXAttachmentSections,
            payload,
            admin_models.IXAttachmentSections.ID,
            section_id
        )
        if result:
            return JSONResponse(
                content=updated_response(
                    data={"id": section_id},
                    entity_name="Attachment Section"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Attachment Section"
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

def updateAttachmentTypesData(db, response, payload, attachmnet_id):
    try:
        payload.pop('ID', None)
        print('payload - ',payload)
        result = queries.updateSingleEntry(
            db,
            admin_models.IXAttachmentConfig,
            payload,
            admin_models.IXAttachmentConfig.ID,
            attachmnet_id
        )
        if result:
            return JSONResponse(
                content=updated_response(
                    data={"id": attachmnet_id},
                    entity_name="Attachment Type"
                ),
                media_type="application/json",
                status_code=200
            )
        else:
            return JSONResponse(
                content=not_found_response(
                    resource_type="Attachment Type"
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
    
