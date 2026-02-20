from fastapi import APIRouter
from .interface_master import interfaceMasterRouter
from .dynamic_form import dynamicFormRouter
from .exception_master import exceptionMasterRouter
from .app_configurations import appConfigRouter
from .dropdown_master import dropdownMasterRouter
from .dropdown_details import dropdownDetailsRouter
from .dropdown_mappings import dropdownMappings
from .ui_label import UILabelRouter
from .business_message import BMRouter
from .sms_notification import SMSRouter
from .permission_management.index import innerRouter
from .email_template import emailTemplateMasterRouter
from .email_notifications import emailNotifMasterRouter
from .operation import operationRouter
from .exception_notification import exceptionNotificationRouter
from .document_master import documentMasterRouter
from .attachment import attachmentInfoRouter
from .attachment_master import attachmentMasterRouter
from .audit_management import auditManagementRouter
from .auth_router.index import innerAuthRouter
from .notification_logs import notificationLogsRouter
from .user_management.index import usrMngmntRouter
from fastapi import Depends, HTTPException, status, Request
from config import SECRET_KEY, ALGORITHM
import jwt
from utils.auth_decode import get_current_user
from .permission_management.menu import innerMenuRouter
from .attachment_config import attachmentConfigRouter
from .process_configuration import processConfigRouter
from .admin_framework import inneradminfwRouter

subRouter2 = APIRouter(prefix="/api/v1")

subRouter = APIRouter(prefix="/api/v1" ,dependencies=[Depends(get_current_user)])
subRouter.include_router(interfaceMasterRouter)
subRouter.include_router(dynamicFormRouter)
subRouter.include_router(exceptionMasterRouter)
subRouter.include_router(appConfigRouter)
subRouter.include_router(dropdownMasterRouter)
subRouter.include_router(dropdownDetailsRouter)
subRouter.include_router(dropdownMappings)
subRouter.include_router(UILabelRouter)
subRouter.include_router(SMSRouter)
subRouter.include_router(innerRouter)
subRouter.include_router(emailTemplateMasterRouter)
subRouter.include_router(emailNotifMasterRouter)
subRouter.include_router(operationRouter)
subRouter.include_router(exceptionNotificationRouter)
subRouter.include_router(documentMasterRouter)
subRouter.include_router(attachmentInfoRouter)
subRouter.include_router(attachmentMasterRouter)
subRouter.include_router(BMRouter)
subRouter.include_router(auditManagementRouter)
subRouter2.include_router(innerAuthRouter)
subRouter.include_router(notificationLogsRouter)
subRouter.include_router(usrMngmntRouter)
subRouter.include_router(innerMenuRouter)
subRouter.include_router(attachmentConfigRouter)
subRouter.include_router(processConfigRouter)
subRouter.include_router(inneradminfwRouter)
