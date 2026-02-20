from datetime import datetime

from managers import queries, raw_queries
from models import admin_models
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from services import formatters
from utils.response_formatter import ( 
    success_response, error_response, paginated_response, 
    list_response, single_item_response, created_response, 
    updated_response, deleted_response, not_found_response, 
    server_error_response
)
import json 
def fetchInterfaceDetails(db, interface_id):
    try:
        app_config = queries.fetchWithConditions(db, admin_models.IXAppConfiguation, None, admin_models.IXAppConfiguation.interfaceId == interface_id)
        # business_messages = queries.fetchWithConditions(db, admin_models.IXBusinessMessages, None, admin_models.IXBusinessMessages.INTERFACE_ID == interface_id)
        business_messages = raw_queries.fetchBusinessMessagesByInterface(db,'',interface_id,0,1000)
        format_business_messages= formatters.format_business_messages(business_messages)
        # ui_labels = queries.fetchWithConditions(db, admin_models.IXUILabel, None, admin_models.IXUILabel.INTERFACE_ID == interface_id)
        ui_labels = raw_queries.fetchUILabelsOnLanding(db,10000,'',0,interface_id)
        format_uilabel= formatters.formatUILabel(ui_labels)
        dropdowns_raw = raw_queries.fetchDropdownDetailsWithInterdaceId(db, interface_id)
        # app_config= None
        # business_messages = None
        # ui_labels = None
        formatted_dropdowns = formatters.format_dropdowns(dropdowns_raw)
        result = {
            "appConfig": app_config,
            "businessMessage": format_business_messages,
            "uiLabels": format_uilabel,
            "dropdowns": formatted_dropdowns
        }
        # return single_entity_response(result,None,True,200,None )

        return JSONResponse(
            content=result,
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

def fetchAttachmentServiceDetails(db, service_id):
    try:
        final_response={}
        print('222', service_id)
        serviceobj = queries.fetchWithConditions(db,admin_models.IXAttachmentServices,None,admin_models.IXAttachmentServices.ID==service_id)
        print('33333 ', serviceobj, type(serviceobj))
        # print(type(serviceobj) , len(serviceobj))
        if type(serviceobj)==list and len(serviceobj)>0:
            serviceobj=serviceobj[0]
        else : 
            return JSONResponse(
            content=server_error_response(
                message="Service Id not found",
                error_details="Service Id not found"
            ),
            media_type="application/json",
            status_code=200
        )
        print('333 ', serviceobj)
        sections = queries.fetchWithConditions(db, admin_models.IXAttachmentSections, None, admin_models.IXAttachmentSections.ATTACHMENT_SERVICE_ID == service_id)
        print('4444' , sections)
        sections_list=[]
        for section in sections :
            section_id = section['id']
            attachmentdetail = fetchAttachmentTypesBySectionId(db, section_id)
            # section[]
            section['attachmentTypes']=attachmentdetail
            sections_list.append(section)
        serviceobj['sections']=sections_list
        print('5555 ', sections_list)
        return JSONResponse(

            content=success_response(
                data=jsonable_encoder(serviceobj),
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
        print('secrions ', sections)
        for section in sections:
            master_id = section['attachmentMasterId']
            print('master id ', master_id)
            attachment_names = queries.fetchWithConditions(db,admin_models.IXAttachmentNames,None,admin_models.IXAttachmentNames.ATT_MASTER_ID == master_id)
            tmpobj = {"id":master_id,"attachmentNames":attachment_names}
            section['attachmentDetail'] = tmpobj
            newsections.append(section)
        return newsections
    except Exception as error:
        return []

