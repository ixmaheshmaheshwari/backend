from fastapi import APIRouter, Request, Response, Depends
from controllers.document_master_controller import fetchAndSearchDocs, fetchParticularDoc, createDocument, updDocumentMaster, deleteDocument, updatedStatus
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user

documentMasterRouter = APIRouter(prefix="/documentmaster")

@documentMasterRouter.get("/DocumentMaster")
async def getAllDocsOnMaster(request: Request, res : Response, pageNumber : int = 0, pageSize : int = 10, search : str = '', id : str = None, db : Session = Depends(getDB), user:str=Depends(get_current_user)):
    if(id):
        result = fetchParticularDoc(db, request, res, id)
    else:
        skip = (pageNumber) * pageSize
        result = fetchAndSearchDocs(db, request, res, skip, pageSize, search)
    return result

@documentMasterRouter.post("/DocumentMaster")
async def addDocument(docMaster : admin_schemas.IXDocumentMaster, response : Response, db : Session = Depends(getDB),  user:str=Depends(get_current_user)):
    request = docMaster.dict()
    request['createdBy'] = user
    result = createDocument(db, response, request)
    return result

@documentMasterRouter.patch("/DocumentMaster/{id}")
async def updDocument(id : str, docMaster : admin_schemas.IXDocumentMaster, response : Response, db : Session = Depends(getDB),  user:str=Depends(get_current_user)):
    request = docMaster.dict()
    request['updatedBy'] = user
    result = updDocumentMaster(db, response, request, id)
    return result

@documentMasterRouter.patch("/DocumentStatus/{id}")
async def updateStatus(id : str, request: Request, response : Response, db : Session = Depends(getDB),user:str=Depends(get_current_user)):
    data= await request.json()
    print(data)
    result = updatedStatus(db, data, response, id)
    return result
