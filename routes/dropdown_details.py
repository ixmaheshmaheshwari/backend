from datetime import datetime
from fastapi import APIRouter, Request, Response, Depends
from controllers.dropdown_details_controller import createDropdownDetail, updateDropdownDetail, fetchDropdownValues
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user

dropdownDetailsRouter = APIRouter(prefix="/dropdowndetails")

@dropdownDetailsRouter.get("/DropdownDetails")
async def getDropdownValues(id : int, request: Request, res : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    result = fetchDropdownValues(db, request, res, id)
    return result

@dropdownDetailsRouter.post("/DropdownDetails")
async def addDropdownDetail(dropdownDetail : admin_schemas.IXDropdownDetails, response : Response, db : Session = Depends(getDB),  user : str = Depends(get_current_user)):
    request = dropdownDetail.dict()
    request['createdBy'] = user
    request['updatedBy'] = user
    request['updatedOn']=datetime.now()
    result = createDropdownDetail(db, response, request)
    return result

@dropdownDetailsRouter.patch("/DropdownDetails/{id}")
async def updDropdownDetail(id : int, dropdownDetailsPayload : Request, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    request = await dropdownDetailsPayload.json()
    request['updatedBy'] = user
    request.pop('id')
    result = updateDropdownDetail(db, response, request, id)
    return result