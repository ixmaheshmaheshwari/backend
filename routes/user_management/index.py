from fastapi import APIRouter
from .roles import rolesRouter
from .users import usersRouter

usrMngmntRouter = APIRouter(prefix="/usermanagement")
usrMngmntRouter.include_router(usersRouter)

usrMngmntRouter.include_router(rolesRouter)