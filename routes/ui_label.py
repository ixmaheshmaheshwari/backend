from fastapi import APIRouter, Request, Response, Depends
from controllers.ui_label_controller import fetchUILabel, createUILabel, updateUILabel, deleteUILabel
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user

UILabelRouter = APIRouter(prefix="/uilabel")

@UILabelRouter.get("/UILabel")
async def getAllUILabels(request: Request, res : Response, interfaceId : int, pageNumber : int = 0, pageSize : int = 10, search : str = '', db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    skip = (pageNumber) * pageSize
    result = fetchUILabel(db, request, res, skip, pageSize, search, interfaceId)
    return result

@UILabelRouter.post("/UILabel")
async def addUILabels(request : admin_schemas.IXUILabel, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    uiLabelRequest = request.dict()
    print(uiLabelRequest)
    uiLabelRequest['createdBy'] = user
    result = createUILabel(db, response, uiLabelRequest)
    return result

@UILabelRouter.patch("/UILabel/{id}")
async def updUILabels(id : int, request : admin_schemas.IXUILabel, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    uiLabelRequest = request.dict(exclude={"id", "ID"})
    print(uiLabelRequest)
    uiLabelRequest['updatedBy'] = user
    result = updateUILabel(db, response, uiLabelRequest, id)
    return result

@UILabelRouter.delete("/UILabel/{id}")
async def removeUILabel(id : int, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    result = deleteUILabel(db, response, id)
    return result