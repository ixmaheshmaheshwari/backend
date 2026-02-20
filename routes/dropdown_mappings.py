from fastapi import APIRouter, Request, Response, Depends
from controllers.dropdown_mappings import fetchDropdownByInterface, createDropdownMapping, deleteDropdownMapping
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import get_current_user

dropdownMappings = APIRouter(prefix="/dropdownmapping")

@dropdownMappings.get("/DropdownMapping")
async def getDropdownMapping(interfaceId : int, request: Request, res : Response, pageNumber : int = 0, pageSize : int = 10, search : str = '', db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    skip = (pageNumber) * pageSize
    result = fetchDropdownByInterface(db, request, res, interfaceId, skip, pageSize, search)
    return result

@dropdownMappings.post("/DropdownMapping")
async def addDropdownMapping(request : list[admin_schemas.IXDropdownMapping], response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    result = createDropdownMapping(db, response, request)
    return result

@dropdownMappings.delete("/DropdownMapping/{id}")
async def removeDropdownMapping(id : int, interfaceId : int, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    result = deleteDropdownMapping(db, response, id, interfaceId)
    return result