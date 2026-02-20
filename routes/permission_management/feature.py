from fastapi import APIRouter, Request, Response, Depends
from controllers.permission_man_controller.feature_controller import fetchFeaturesList, createFeaturesInModule
from sqlalchemy.orm import Session
from connections.sql_db_connection import getDB
from schemas import admin_schemas
from utils.auth_decode import get_current_user

innerfeatureRouter = APIRouter(prefix="/feature")

@innerfeatureRouter.get("/Feature")
async def getFeatures(request: Request, res : Response, db : Session = Depends(getDB), user: str = Depends(get_current_user)):
    result = fetchFeaturesList(db, request, res)
    return result


@innerfeatureRouter.post("/Feature")
async def addFeatureToModule(featureConfig : Request, response : Response, db : Session = Depends(getDB), user : str = Depends(get_current_user)):
    featureConfig = await featureConfig.json()
    result = createFeaturesInModule(db, response, featureConfig)
    return result