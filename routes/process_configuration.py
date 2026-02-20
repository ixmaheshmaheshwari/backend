from fastapi import APIRouter, Request, Response, Depends, HTTPException
from sqlalchemy.orm import Session
from controllers.process_configuration_controller import get_process_by_id, add_process, update_process, list_processes
from schemas.admin_schemas import IXProcessConfigurationIn
from connections.sql_db_connection import getDB
from utils.auth_decode import authenticate, get_current_user

processConfigRouter = APIRouter(prefix="/processconfig")


@processConfigRouter.get("/Process")
async def list_all_processes(request: Request, res: Response, db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    try:
        result = list_processes(db)
        return result
    except NotImplementedError:
        raise HTTPException(status_code=501, detail="Not implemented yet")


@processConfigRouter.get("/Process/{process_id}")
async def get_process_details(process_id: str, request: Request, res: Response, db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    try:
        result = get_process_by_id(db, process_id)
        return result
    except NotImplementedError:
        raise HTTPException(status_code=501, detail="Not implemented yet")

@processConfigRouter.post("/Process")
async def add_process_config(process: IXProcessConfigurationIn, response: Response, db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    try:
        result = add_process(db, process, user)
        return result
    except NotImplementedError:
        raise HTTPException(status_code=501, detail="Not implemented yet")

@processConfigRouter.patch("/Process/{process_id}")
async def update_process_config(process_id: str, process: IXProcessConfigurationIn, response: Response, db: Session = Depends(getDB), user: str = Depends(get_current_user)):
    try:
        result = update_process(db, process_id, process, user)
        return result
    except NotImplementedError:
        raise HTTPException(status_code=501, detail="Not implemented yet")
