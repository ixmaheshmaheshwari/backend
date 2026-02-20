from fastapi import APIRouter
from .menu import innerMenuRouter
from .module import innerModuleRouter
from .feature import innerfeatureRouter
from .roles import innerRolePermissionRouter
innerRouter = APIRouter(prefix="/permissionmanagement")

innerRouter.include_router(innerMenuRouter)
innerRouter.include_router(innerModuleRouter)
innerRouter.include_router(innerfeatureRouter)
innerRouter.include_router(innerRolePermissionRouter)   