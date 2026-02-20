from fastapi import APIRouter, Request, Response, Depends
from controllers.attachment_config_controller import (
    fetchAttachmentServices,
    createAttachmentService,
    updateAttachmentServiceData,
    fetchAllSections,
    fetchSectionsByServiceId,
    createSection,
    updateSection,
    fetchAttachmentTypesBySectionId,
    createAttachmentConfig,
    updateAttachmentTypesData
)
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user

attachmentConfigRouter = APIRouter(prefix="/attachmentconfig")

# --- Attachment Services Routes ---

@attachmentConfigRouter.get("/GetAllAttachmentServices")
async def getAllAttachmentServices(request: Request, res: Response, pageNumber: int = 0, pageSize: int = 10, search: str = '', db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    skip = pageNumber * pageSize
    result = fetchAttachmentServices(db, request, res, skip, pageSize, search)
    return result

@attachmentConfigRouter.post("/SaveAttachmentServices")
async def addAttachmentService(request: admin_schemas.IXAttachmentServices, response: Response, db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    payload = request.dict()
    payload['createdBy'] = user
    result = createAttachmentService(db, response, payload)
    return result

@attachmentConfigRouter.patch("/AttachmentServices/{id}")
async def updateAttachmentService(id: str, request: admin_schemas.IXAttachmentServices, response: Response, db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    payload = request.dict()
    payload['updatedBy'] = user
    result = updateAttachmentServiceData(db, response, payload, id)
    return result

# --- Attachment Sections Routes ---

@attachmentConfigRouter.get("/GetAttachmentSectionsByServiceId/{serviceid}")
async def getAttachmentSectionsByServiceId(serviceid: str, db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    print('serviceid',serviceid)
    result = fetchSectionsByServiceId(db,serviceid)
    return result

@attachmentConfigRouter.get("/AttachmentTypes/{sectionId}")
async def getSectionsByService(sectionId : str , db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    result = fetchAttachmentTypesBySectionId(db, sectionId)
    return result

@attachmentConfigRouter.post("/SaveAttachmentSections")
async def addSection( request: admin_schemas.IXAttachmentSections, response: Response, db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    payload = request.dict()
    payload['createdBy'] = user
    result = createSection(db, response, payload)
    return result


@attachmentConfigRouter.post("/AttachmentTypes")
async def addSection( request: admin_schemas.IXAttachmentConfig, response: Response, db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    payload = request.dict()
    print('payload - ',payload)
    # attachmentMaster = payload.pop('attachmentDetail')
    payload['createdBy'] = user
    result = createAttachmentConfig(db, response, payload)
    return result




@attachmentConfigRouter.patch("/AttachmentTypes/{id}")
async def updateAttachmentTypes(id: str, request: admin_schemas.IXAttachmentConfig, response: Response, db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    payload = request.dict()
    payload['updatedBy'] = user
    print('payload - ',payload)
    result = updateAttachmentTypesData(db, response, payload, id)
    return result