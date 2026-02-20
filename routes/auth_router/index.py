from fastapi import APIRouter
from .authentication import authenticationRouter

innerAuthRouter = APIRouter(prefix="/auth")

innerAuthRouter.include_router(authenticationRouter)