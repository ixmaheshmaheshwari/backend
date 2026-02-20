from datetime import datetime
from fastapi import APIRouter, Request, Response, Depends
from controllers.dropdown_master_controller import fetchAllDropdowns, fetchParticularDropdownDetails, createDropdown, updateDropdown, deleteDropdown
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import authenticate, get_current_user

dropdownMasterRouter = APIRouter(prefix="/dropdownmaster")

@dropdownMasterRouter.get("/DropdownMaster")
async def getAllDropdowns(request: Request, res : Response, pageNumber : int = 0, pageSize : int= 0, search : str = '', db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    skip = (pageNumber) * pageSize
    result = fetchAllDropdowns(db, request, res, skip, pageSize, search)
    return result

@dropdownMasterRouter.get("/DropdownMasterDetails")
async def getParticularDropdownDetails(request: Request, res : Response, id : int, pageNumber : int = 0, pageSize : int = 0, search : str = '', db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    skip = (pageNumber) * pageSize
    result = fetchParticularDropdownDetails(db, request, res, id, skip, pageSize, search)
    return result

@dropdownMasterRouter.post("/DropdownMaster")
async def addDropdownMaster(dropdown : admin_schemas.IXDropdownMaster, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    request = dropdown.dict()
    request['createdBy'] = user
    request['updatedBy'] = user
    request['updatedOn']=datetime.now()
    result = createDropdown(db, response, request)
    return result

@dropdownMasterRouter.patch("/DropdownMaster/{id}")
async def updDropdown(id : int, dropdown : Request, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    request = await dropdown.json()
    request['updatedBy'] = user
    request.pop('id')
    result = updateDropdown(db, response, request, id)
    return result

@dropdownMasterRouter.delete("/DropdownMaster")
async def removeDropdown(id : str, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    result = deleteDropdown(db, response, id)
    return result