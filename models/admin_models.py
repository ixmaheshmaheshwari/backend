from sqlalchemy import VARCHAR, Column, String, DateTime, BigInteger, NVARCHAR, Boolean 
from sqlalchemy import  ForeignKey, Sequence, BigInteger,Date, Integer,Numeric
from sqlalchemy.orm import relationship
from connections.sql_db_connection import Base

# Extra models for Unified admin
# IXAuditLogs
# IXAuditLogException
# IXAuditLogPayload
# IXAuditLogStartInfo
# IXDynamicForm
# IXExceptionMaster
# IXExceptionNotification
# IXLogLevel
# IXLogLevelConfig
# IXPayloadConfig
# IXSMSNotification



class IXInterfaceMaster(Base):
    __tablename__ = "IX_INTERFACE_MASTER"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    NAME = Column(NVARCHAR(500), nullable=True)
    DESCRIPTION = Column(NVARCHAR, nullable=True)
    IS_ACTIVE = Column(Boolean, nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)

    APP_CONFIG = relationship("IXAppConfiguation", backref='IX_INTERFACE_MASTER')
    DROPDOWN_MAPPING = relationship("IXDropdownMapping", backref='IX_INTERFACE_MASTER')
    UI_LABEL = relationship("IXUILabel", backref='IX_INTERFACE_MASTER')
    BUSINESS_MESSAGE = relationship("IXBusinessMessages", backref='IX_INTERFACE_MASTER')
    IX_EMAIL_NOTIFICATIONS = relationship("IXEmailNotificatons", backref='IX_INTERFACE_MASTER')
    IX_OPERATION = relationship("IXOperation", backref='IX_INTERFACE_MASTER')

    class Config:
        orm_mode = True


# class IXDynamicForm(Base):
#     __tablename__ = "IX_DYNAMIC_FORM"
#     ID = Column(BigInteger, primary_key=True, autoincrement=True)
#     FORM_NAME = Column(String, nullable=False)
#     DESCRIPTION = Column(NVARCHAR, nullable=True)
#     LAST_UPDATED_BY = Column(String, nullable=True)
#     UPDATED_ON = Column(DateTime, nullable=True)
#     IS_ACTIVE = Column(Boolean, default=True)
#     FORM = Column(NVARCHAR, nullable=True)
#     ATTACHMENT_TYPE = Column(NVARCHAR, nullable=True)
#     FORM_ID = Column(String, nullable=True)
#     VERSION = Column(BigInteger, nullable=True)

#     class Config:
#         orm_mode = True


# class IXExceptionMaster(Base):
#     __tablename__ = "IX_EXCEPTION_MASTER"
#     ID = Column(BigInteger, primary_key=True, autoincrement=True)
#     NAME = Column(String, nullable=False)
#     DESCRIPTION = Column(NVARCHAR, nullable=True)
#     LAST_UPDATED_BY = Column(String, nullable=True)
#     UPDATED_ON = Column(DateTime, nullable=True)
#     IS_ACTIVE = Column(Boolean, default=True)

#     IX_EXCEPTION_NOTIFICATION = relationship("IXExceptionNotification", backref='IX_EXCEPTION_MASTER')

#     class Config:
#         orm_mode = True


class IXAppConfiguation(Base):
    __tablename__ = "IX_APP_CONFIGURATION"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    INTERFACE_ID = Column(BigInteger,ForeignKey("IX_INTERFACE_MASTER.ID"),  nullable=True)
    KEY_NAME = Column(NVARCHAR(255), nullable=True)
    VALUE = Column(NVARCHAR, nullable=True)
    DESCRIPTION = Column(NVARCHAR, nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)
    INTERFACE_MASTER = relationship("IXInterfaceMaster", backref='IX_APP_CONFIGURATION')
    class Config:
        orm_mode = True


class IXDropdownMaster(Base):
    __tablename__ = "IX_DROPDOWN_MASTER"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    NAME = Column(NVARCHAR(50), nullable=True)
    DESCRIPTION = Column(NVARCHAR, nullable=True)
    STATUS = Column(Boolean, nullable=False)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)

    DROPDOWN_DETAILS = relationship("IXDropdownDetails", backref='IX_DROPDOWN_MASTER')
    DROPDOWN_MAPPING = relationship("IXDropdownMapping", backref='IX_DROPDOWN_MASTER')

    class Config:
        orm_mode = True

class IXDropdownDetails(Base):
    __tablename__ = "IX_DROPDOWN_DETAILS"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    DROPDOWN_MASTER_ID = Column(BigInteger, ForeignKey("IX_DROPDOWN_MASTER.ID"), nullable=False)
    TYPE = Column(NVARCHAR, nullable=True)
    DROPDOWN_KEY = Column(NVARCHAR(255), nullable=True)
    STATUS = Column(Boolean, nullable=False)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)

    DROPDOWN_VALUES = relationship("IXDropdownValues", backref='IX_DROPDOWN_DETAILS')

    class Config:
        orm_mode = True

class IXDropdownValues(Base):
    __tablename__ = "IX_DROPDOWN_VALUES"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    DROPDOWN_DETAILS_ID = Column(BigInteger, ForeignKey("IX_DROPDOWN_DETAILS.ID"), nullable=True)
    LANG_ID = Column(NVARCHAR(255), nullable=True)
    VALUE = Column(NVARCHAR(255), nullable=True)

    class Config:
        orm_mode = True


class IXDropdownMapping(Base):
    __tablename__ = "IX_DROPDOWN_MAPPING"
    INTERFACE_ID = Column(BigInteger, ForeignKey("IX_INTERFACE_MASTER.ID"), primary_key=True)
    DROPDOWN_MASTER_ID = Column(BigInteger, ForeignKey("IX_DROPDOWN_MASTER.ID"), primary_key=True)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)

    class Config:
        orm_mode = True


class IXUILabel(Base):
    __tablename__ = "IX_UILABEL"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    DESCRIPTION = Column(NVARCHAR, nullable=True)
    LABEL_ID = Column(NVARCHAR(255), nullable=True)
    INTERFACE_ID = Column(BigInteger, ForeignKey("IX_INTERFACE_MASTER.ID"), nullable=False)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)

    UI_LABEL_VALUES = relationship("IXUILabelValues", backref='IX_UILABEL')

    class Config:
        orm_mode = True

class IXUILabelValues(Base):
    __tablename__ = "IX_UILABEL_VALUE"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    LANG_ID = Column(NVARCHAR(50), nullable=True)
    VALUE = Column(NVARCHAR, nullable=True)
    UI_LABEL_ID = Column(BigInteger, ForeignKey("IX_UILABEL.ID"), nullable=False)

    class Config:
        orm_mode = True

class IXBusinessMessages(Base):
    __tablename__ = "IX_BUSINESS_MESSAGE"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    INTERFACE_ID = Column(BigInteger, ForeignKey("IX_INTERFACE_MASTER.ID"), nullable=False)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR, ForeignKey("IX_USER_DETAILS.USER_ID"), nullable=False)
    UPDATED_BY = Column(NVARCHAR, ForeignKey("IX_USER_DETAILS.USER_ID"), nullable=False)

    class Config:
        orm_mode = True

class IXBusMessageValues(Base):
    __tablename__ = "IX_BUS_MESSAGE_VALUES"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    BUSINESS_MSG_ID = Column(BigInteger, ForeignKey("IX_BUSINESS_MESSAGE.ID"), nullable=False)
    LANG_ID = Column(NVARCHAR(50), nullable=True)
    VALUE = Column(NVARCHAR(500), nullable=True)

    class Config:
        orm_mode = True
    


class IXMenu(Base):
    __tablename__ = "IX_MENU"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    NAME = Column(NVARCHAR(255), nullable=True)
    MANAGED_BY = Column(NVARCHAR(100), nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)

    IX_MODULE = relationship("IXModule", backref='IX_MENU')

    class Config:
        orm_mode = True


class IXFeature(Base):
    __tablename__ = "IX_FEATURE"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    NAME = Column(NVARCHAR(255), nullable=True)
    TYPE = Column(NVARCHAR(100), nullable=True)

    IX_PERMISSION = relationship("IXPermission", backref='IX_FEATURE')
    class Config:
        orm_mode = True


class IXModule(Base):
    __tablename__ = "IX_MODULE"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    NAME_EN = Column(NVARCHAR(255), nullable=True)
    NAME_AR = Column(NVARCHAR(255), nullable=True)
    IS_SECTION = Column(NVARCHAR(50), nullable=True)
    PARENT_ID = Column(BigInteger, nullable=True)
    ROUTE_URL = Column(NVARCHAR(255), nullable=True)
    SVG = Column(NVARCHAR(255), nullable=True)
    ICON = Column(NVARCHAR, nullable=True)
    MODULE_ORDER = Column(BigInteger, nullable=True)
    TYPE = Column(NVARCHAR(100), nullable=True)
    MENU_ID = Column(BigInteger, ForeignKey("IX_MENU.ID"), nullable=True)
    IS_DISABLE = Column(NVARCHAR(50), nullable=True)

    IX_PERMISSION_ = relationship("IXPermission", backref='IX_MODULE')

    class Config:
        orm_mode = True


class IXPermission(Base):
    __tablename__ = "IX_PERMISSION"
    ID = Column(NVARCHAR(50), primary_key=True)
    MODULE_ID = Column(BigInteger, ForeignKey("IX_MODULE.ID"), nullable=True)
    FEATURE_ID = Column(BigInteger, ForeignKey("IX_FEATURE.ID"), nullable=True)

    class Config:
        orm_mode = True


class IXEmailTemplateMaster(Base):
    __tablename__ = "IX_EMAIL_TEMPLATE_MASTER"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    NAME = Column(NVARCHAR(50), nullable=True)
    DESCRIPTION = Column(NVARCHAR, nullable=True)
    BANNER = Column(NVARCHAR, nullable=True)
    IS_ACTIVE = Column(Boolean, nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)

    IX_EMAIL_TEMPLATE_ATTACHMENT = relationship("IXEmailTemplateAttachment", backref='IX_EMAIL_TEMPLATE_MASTER')
    IX_EMAIL_NOTIFICATIONS_ = relationship("IXEmailNotificatons", backref='IX_EMAIL_TEMPLATE_MASTER')

    class Config:
        orm_mode = True


class IXEmailTemplateAttachment(Base):
    __tablename__ = "IX_EMAIL_TEMPLATE_ATTACHMENT"
    ID = Column(NVARCHAR(255), primary_key=True)
    EMAIL_TEMPLATE_ID = Column(BigInteger, ForeignKey("IX_EMAIL_TEMPLATE_MASTER.ID"), nullable=True)
    PLACE_HOLDER = Column(NVARCHAR, nullable=True)

    class Config:
        orm_mode = True


class IXEmailNotificatons(Base):
    __tablename__ = "IX_EMAIL_NOTIFICATIONS"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    INTERFACE_ID = Column(BigInteger, ForeignKey("IX_INTERFACE_MASTER.ID"), nullable=True)
    EMAIL_NAME = Column(NVARCHAR(255), nullable=True)
    EMAIL_TEMP_ID = Column(BigInteger, ForeignKey("IX_EMAIL_TEMPLATE_MASTER.ID"), nullable=True)
    DESCRIPTION = Column(NVARCHAR, nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)
    IS_TAMM = Column(NVARCHAR(100), nullable=True)

    IX_EMAIL_NOTIF_CONTENT = relationship("IXEmailNotificatonsContent", backref='IX_EMAIL_NOTIFICATIONS')
    IX_EMAIL_ROLES = relationship("IXEmailRoles", backref='IX_EMAIL_NOTIFICATIONS')
    IX_EMAIL_USERS = relationship("IXEmailUsers", backref='IX_EMAIL_NOTIFICATIONS')
    # IX_EXCEPTION_NOTIFICATION = relationship("IXExceptionNotification", backref='IX_EMAIL_NOTIFICATIONS')

    class Config:
        orm_mode = True


class IXEmailNotificatonsContent(Base):
    __tablename__ = "IX_EMAIL_NOTIFICATIONS_CONTENT"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    LANG_ID = Column(NVARCHAR(50), nullable=True)
    SUBJECT = Column(NVARCHAR(255), nullable=True)
    MESSAGE = Column(NVARCHAR, nullable=True)
    EMAIL_NOTIFICATION_ID = Column(BigInteger, ForeignKey("IX_EMAIL_NOTIFICATIONS.ID"), nullable=True)
    LANGUAGE = Column(NVARCHAR(255), nullable=True)

    class Config:
        orm_mode = True


class IXEmailRoles(Base):
    __tablename__ = "IX_EMAIL_ROLES"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    ROLE_ID = Column(NVARCHAR(None), nullable=True)
    EMAIL_NOTIFICATION_ID = Column(BigInteger, ForeignKey("IX_EMAIL_NOTIFICATIONS.ID"), nullable=True)
    RECEIVER_TYPE = Column(NVARCHAR(50), nullable=True)
    USER_TYPE = Column(NVARCHAR(20), nullable=True)

    class Config:
        orm_mode = True


class IXEmailUsers(Base):
    __tablename__ = "IX_EMAIL_USERS"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    EMAIL_ID = Column(NVARCHAR(None), nullable=True)
    EMAIL_NOTIFICATION_ID = Column(BigInteger, ForeignKey("IX_EMAIL_NOTIFICATIONS.ID"), nullable=True)
    RECEIVER_TYPE = Column(NVARCHAR(50), nullable=True)

    class Config:
        orm_mode = True


class IXOperation(Base):
    __tablename__ = "IX_OPERATION"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    INTERFACE_ID = Column(BigInteger, ForeignKey("IX_INTERFACE_MASTER.ID"), nullable=True)
    OPERATION_NAME = Column(NVARCHAR(255), nullable=True)
    DESCRIPTION = Column(NVARCHAR, nullable=True)
    IS_ACTIVE = Column(Boolean, nullable=True)
    IS_PAYLOAD = Column(Boolean, nullable=True)
    METHOD_TYPE = Column(NVARCHAR(255), nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(BigInteger, ForeignKey("IX_USER_DETAILS.USER_ID"), nullable=True)
    UPDATED_BY = Column(BigInteger, ForeignKey("IX_USER_DETAILS.USER_ID"), nullable=True)

 
    class Config:
        orm_mode = True

#

class IXExceptionNotification(Base):
    __tablename__ = "IX_EXCEPTION_NOTIFICATION"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    EXCEPTION_ID = Column(BigInteger, ForeignKey("IX_EXCEPTION_MASTER.ID"), nullable=False)
    OPERATION_ID = Column(BigInteger, ForeignKey("IX_OPERATION.ID"), nullable=False)
    EMAIL_NOTIFICATION_ID = Column(BigInteger, ForeignKey("IX_EMAIL_NOTIFICATIONS.ID"), nullable=False)
    PRIORITY = Column(NVARCHAR, nullable=True)
    LAST_UPDATED_BY = Column(NVARCHAR, nullable=True)
    LAST_UPDATED_AT = Column(DateTime, nullable=True)

    class Config:
        orm_mode = True


class IXDocumentMaster(Base):
    __tablename__ = "IX_DOCUMENT_MASTER"
    ID = Column(NVARCHAR(50), primary_key=True)
    NAME = Column(NVARCHAR(255), nullable=True)
    DESCRIPTION = Column(NVARCHAR, nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)
    IS_ACTIVE = Column(Boolean, nullable=True)

    class Config:
        orm_mode = True


class IXAttachmentInfo(Base):
    __tablename__ = "IX_ATTACHMENT_INFO"
    ID = Column(NVARCHAR(50), primary_key=True)
    REQUEST_ID = Column(NVARCHAR(50), nullable=True)
    TYPE = Column(NVARCHAR(50), nullable=True)
    FILE_TYPE = Column(NVARCHAR(500), nullable=True)
    FILE_NAME = Column(NVARCHAR(500), nullable=True)
    ATTACHMENT_TYPE_ID = Column(NVARCHAR(50), nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    CREATED_DATE = Column(DateTime, nullable=True)
    FILEPATH = Column(NVARCHAR, nullable=True)
    SIZE = Column(NVARCHAR, nullable=True)
    STATUS = Column(Boolean, nullable=True)
    CLONE_ID = Column(NVARCHAR(50), nullable=True)
    SOURCE_OF_UPLOAD = Column(NVARCHAR(50), nullable=True)
    EXPIRY_DATE = Column(Date, nullable=True)
    IS_LINKED = Column(Boolean, nullable=True)

    class Config:
        orm_mode = True


class IXAttachmentMaster(Base):
    __tablename__ = "IX_ATTACHMENT_MASTER"
    ID = Column(NVARCHAR(50), primary_key=True)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)
    STATUS = Column(Boolean, nullable=True)

    IX_ATTACHMENT_NAMES = relationship("IXAttachmentNames", backref='IX_ATTACHMENT_MASTER')

    class Config:
        orm_mode = True


class IXAttachmentNames(Base):
    __tablename__ = "IX_ATTACHMENT_NAMES"
    ID = Column(NVARCHAR(50), primary_key=True)
    LANG_ID = Column(NVARCHAR(255), nullable=True)
    NAME = Column(NVARCHAR, nullable=True)
    ATT_MASTER_ID = Column(NVARCHAR(50), ForeignKey("IX_ATTACHMENT_MASTER.ID"), nullable=True)

    class Config:
        orm_mode = True


class IXUserDetails(Base):
    __tablename__ = "IX_USER_DETAILS"
    USER_ID = Column(NVARCHAR(255), primary_key=True)
    FIRST_NAME = Column(NVARCHAR(255), nullable=True)
    LAST_NAME = Column(NVARCHAR(255), nullable=True)
    FIRST_NAME_AR = Column(NVARCHAR(255), nullable=True)
    LAST_NAME_AR = Column(NVARCHAR(255), nullable=True)
    FULL_NAME = Column(NVARCHAR(255), nullable=True)
    FULL_NAME_AR = Column(NVARCHAR(255), nullable=True)
    EMAIL_ID = Column(NVARCHAR(255), nullable=True)
    CONTACT_NUMBER = Column(NVARCHAR(50), nullable=True)
    EMIRATES_ID = Column(NVARCHAR(100), nullable=True)
    NATIONALITY_EN = Column(NVARCHAR(100), nullable=True)
    NATIONALITY_AR = Column(NVARCHAR(100), nullable=True)
    ADDRESS = Column(NVARCHAR(500), nullable=True)
    ADDRESS_AR = Column(NVARCHAR(500), nullable=True)
    PERSON_EMAIL = Column(NVARCHAR(255), nullable=True)
    PERSON_NUMBER = Column(NVARCHAR(50), nullable=True)
    DIRECTORY_TYPE = Column(NVARCHAR(50), nullable=True)
    UU_TYPE = Column(NVARCHAR(50), nullable=True)
    UUID = Column(NVARCHAR(255), nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)
    IS_ACTIVE = Column(Boolean, nullable=True)
    PASSWORD = Column(NVARCHAR, nullable=True)
    SOURCE = Column(NVARCHAR(100), nullable=True)

    IX_USER_ROLE = relationship("IXUserRole", backref='IX_USER_DETAILS')

    class Config:
        orm_mode = True


class IXRoles(Base):
    __tablename__ = "IX_ROLES"
    ID = Column(BigInteger, primary_key=True)
    NAME = Column(NVARCHAR(255), nullable=True)
    DESCRIPTION = Column(NVARCHAR, nullable=True)
    TYPE = Column(NVARCHAR(50), nullable=True)
    USER_TYPE = Column(String(100), nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)
    IS_ACTIVE = Column(Boolean, nullable=True)

    IX_USER_ROLE_ = relationship("IXUserRole", backref='IX_ROLES')

    class Config:
        orm_mode = True


class IXUserRole(Base):
    __tablename__ = "IX_USER_ROLE"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    USER_ID = Column(NVARCHAR(255), ForeignKey("IX_USER_DETAILS.USER_ID"), nullable=True)
    MAPPING_ID = Column(BigInteger, nullable=True)
    USER_TYPE = Column(String(100), nullable=True)
    ROLE_ID = Column(BigInteger, ForeignKey("IX_ROLES.ID"), nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    
    class Config:
        orm_mode = True


# 

class IXAuditLogsInfo(Base):
    __tablename__ = "IX_AUDIT_LOGS_INFO"
    ID = Column(BigInteger, primary_key=True)
    TRANSACTION_ID = Column(NVARCHAR(255), nullable=True)
    OPERATION_ID = Column(BigInteger, nullable=True)
    MESSAGE = Column(NVARCHAR, nullable=True)
    START_TIME = Column(DateTime, nullable=True)
    END_TIME = Column(DateTime, nullable=True)
    ACTED_BY = Column(NVARCHAR(255), nullable=True)
    TRANSACTION_STATE = Column(NVARCHAR(20), nullable=True)
    SERVER_NODE = Column(NVARCHAR(100), nullable=True)
    details = relationship(
        "IXAuditLogsDetails",
        back_populates="audit_log",
        cascade="all, delete-orphan"
    )

    class Config:
        orm_mode = True

class IXAuditLogsDetails(Base):
    __tablename__ = "IX_AUDIT_LOGS_DETAILS"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    AUDIT_LOG_ID = Column(BigInteger, ForeignKey("IX_AUDIT_LOGS_INFO.ID"), nullable=True)
    TRANSACTION_TIME = Column(DateTime, nullable=True)
    LOG_TYPE = Column(NVARCHAR(100), nullable=True)
    MESSAGE = Column(NVARCHAR, nullable=True)

    audit_log = relationship(
        "IXAuditLogsInfo",
        back_populates="details"
    )

    class Config:
        orm_mode = True

class IXAuditLogPayload(Base):
    __tablename__ = "IX_AUDIT_LOG_PAYLOAD"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    AUDIT_LOG_DETAIL_ID = Column(BigInteger, ForeignKey("IX_AUDIT_LOGS_DETAILS.ID"), nullable=True)
    PAYLOAD = Column(NVARCHAR, nullable=True)

    class Config:
        orm_mode = True

class IXApplicantPermissions(Base):
    __tablename__ = "IX_APPLICANT_PERMISSIONS"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    APPLICANT_ID = Column(NVARCHAR(50), nullable=True)
    MODULE_ID = Column(BigInteger, nullable=True)
    IS_ENABLE = Column(Boolean, nullable=True)

    class Config:
        orm_mode = True

class IXAttachmentConfig(Base):
    __tablename__ = "IX_ATTACHMENT_CONFIG"
    ID = Column(NVARCHAR(50), primary_key=True)
    IS_REQUIRED = Column(Boolean, nullable=True)
    DISPLAY_ORDER = Column(NVARCHAR(255), nullable=True)
    PARENT_ID = Column(NVARCHAR(50), nullable=True)
    MAX_FILES_ALLOWED = Column(NVARCHAR(255), nullable=True)
    ALLOWED_FILE_TYPES = Column(NVARCHAR(255), nullable=True)
    ALLOWED_FILE_SIZE = Column(NVARCHAR(255), nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)
    STATUS = Column(Boolean, nullable=True)
    IS_EXPIRY_REQUIRED = Column(Boolean, nullable=True)
    SECTION_ID = Column(BigInteger, nullable=True)
    ATTACHMENT_MASTER_ID = Column(NVARCHAR(50), nullable=True)

    class Config:
        orm_mode = True

class IXAttachmentSections(Base):
    __tablename__ = "IX_ATTACHMENT_SECTIONS"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    NAME = Column(NVARCHAR(255), nullable=True)
    ATTACHMENT_SERVICE_ID = Column(NVARCHAR(50), nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)
    STATUS = Column(Boolean, nullable=True)

    class Config:
        orm_mode = True

class IXAttachmentServices(Base):
    __tablename__ = "IX_ATTACHMENT_SERVICES"
    ID = Column(NVARCHAR(50), primary_key=True)
    NAME = Column(NVARCHAR(255), nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)
    STATUS = Column(Boolean, nullable=True)
    SERVICE_ID = Column(NVARCHAR(50), nullable=True)

    class Config:
        orm_mode = True



class IXDocuments(Base):
    __tablename__ = "IX_DOCUMENTS"
    ID = Column(NVARCHAR(500), primary_key=True)
    FILE_NAME = Column(NVARCHAR(100), nullable=True)
    REQUEST_ID = Column(NVARCHAR(50), nullable=True)
    SHARE_POINT_PATH = Column(NVARCHAR(2000), nullable=True)
    IS_ACTIVE = Column(NVARCHAR(100), nullable=True)

    class Config:
        orm_mode = True

class IXDocumentTemplateMap(Base):
    __tablename__ = "IX_DOCUMENT_TEMPLATE_MAP"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    TYPE = Column(NVARCHAR(100), nullable=True)
    KEY_NAME = Column(NVARCHAR(100), nullable=True)
    CHILD_KEY_NAME = Column(NVARCHAR(200), nullable=True)
    DOCUMENT_MASTER_ID = Column(NVARCHAR(200), nullable=True)
    USER_ID = Column(NVARCHAR(255), nullable=True)

    class Config:
        orm_mode = True

class IXNotificationLogs(Base):
    __tablename__ = "IX_NOTIFICATION_LOGS"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    TYPE = Column(NVARCHAR(255), nullable=True)
    SENDER_ID = Column(NVARCHAR(255), nullable=True)
    SUBJECT = Column(NVARCHAR, nullable=True)
    MESSAGE = Column(NVARCHAR, nullable=True)
    CREATED_ON = Column(DateTime, nullable=False)
    TO_LIST = Column(NVARCHAR, nullable=True)
    CC_LIST = Column(NVARCHAR, nullable=True)
    EMAIL_NOTIFICATION_ID = Column(NVARCHAR(255), nullable=True)
    STATUS = Column(NVARCHAR(50), nullable=True)
    PAYLOAD = Column(NVARCHAR, nullable=True)
    APPLICANT_ID = Column(NVARCHAR(500), nullable=True)
    ATTACHMENT_ID = Column(NVARCHAR(500), nullable=True)
    REQUEST_ID = Column(NVARCHAR(50), nullable=True)
    MESSAGE_AR = Column(NVARCHAR, nullable=True)

    class Config:
        orm_mode = True

class IXNotifyRequest(Base):
    __tablename__ = "IX_NOTIFY_REQUEST"
    REQUEST_ID = Column(NVARCHAR(50), primary_key=True)
    UPDATED_BY = Column(NVARCHAR(50), nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    NOTIFICATION_REQUIRED = Column(Boolean, nullable=True)
    REQUEST_CATEGORY = Column(NVARCHAR(50), nullable=True)

    class Config:
        orm_mode = True

class IXProcessConfiguration(Base):
    __tablename__ = "IX_PROCESS_CONFIGURATION"
    ID = Column(NVARCHAR(50), primary_key=True)
    NAME = Column(NVARCHAR(255), nullable=True)
    PROCESS_ID = Column(NVARCHAR(255), nullable=True)
    CATEGORY = Column(NVARCHAR(255), nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)
    INTERFACE_ID = Column(BigInteger, nullable=True)

    class Config:
        orm_mode = True

class IXProcessRuleList(Base):
    __tablename__ = "IX_PROCESS_RULE_LIST"
    ID = Column(NVARCHAR(50), primary_key=True)
    STEP_RULE_ID = Column(NVARCHAR(50), nullable=True)
    KEY_NAME = Column(NVARCHAR(255), nullable=True)
    OPERATOR = Column(NVARCHAR(255), nullable=True)
    VALUE = Column(NVARCHAR(255), nullable=True)
    AND_OR = Column(NVARCHAR(255), nullable=True)

    class Config:
        orm_mode = True

class IXProcessSteps(Base):
    __tablename__ = "IX_PROCESS_STEPS"
    ID = Column(NVARCHAR(50), primary_key=True)
    PROCESS_CONFIG_ID = Column(NVARCHAR(50), nullable=True)
    TASK_NAME = Column(NVARCHAR(255), nullable=True)
    ORDER_ID = Column(NVARCHAR(255), nullable=True)
    CONDITION = Column(NVARCHAR(255), nullable=True)
    IS_PARALLEL = Column(Boolean, nullable=True)
    SLA_DAYS = Column(NVARCHAR(50), nullable=True)

    class Config:
        orm_mode = True

class IXProcessStepActions(Base):
    __tablename__ = "IX_PROCESS_STEP_ACTIONS"
    ID = Column(NVARCHAR(50), primary_key=True)
    PROCESS_STEP_ID = Column(NVARCHAR(50), nullable=True)
    ACTION = Column(NVARCHAR(255), nullable=True)
    BUTTON = Column(NVARCHAR(255), nullable=True)
    REQUEST_STATUS = Column(NVARCHAR(255), nullable=True)
    PROCESS_STATUS = Column(NVARCHAR(255), nullable=True)
    NOTIFICATION_ID = Column(NVARCHAR(100), nullable=True)
    SMS_ID = Column(BigInteger, nullable=True)

    class Config:
        orm_mode = True

class IXProcessStepRoles(Base):
    __tablename__ = "IX_PROCESS_STEP_ROLES"
    ID = Column(NVARCHAR(50), primary_key=True)
    ROLE_ID = Column(NVARCHAR, nullable=True)
    USER_TYPE = Column(NVARCHAR(255), nullable=True)
    STEP_RULE_ID = Column(NVARCHAR(50), nullable=True)

    class Config:
        orm_mode = True

class IXProcessStepRules(Base):
    __tablename__ = "IX_PROCESS_STEP_RULES"
    ID = Column(NVARCHAR(50), primary_key=True)
    PROCESS_STEP_ID = Column(NVARCHAR(50), nullable=True)
    NAME = Column(NVARCHAR(255), nullable=True)

    class Config:
        orm_mode = True

class IXReminder(Base):
    __tablename__ = "IX_REMINDER"
    ID = Column(Integer, primary_key=True, autoincrement=True)
    REQUEST_ID = Column(NVARCHAR(255), nullable=True)
    REQUEST_TYPE = Column(NVARCHAR(255), nullable=True)
    PAGE_TYPE = Column(NVARCHAR(50), nullable=True)
    NOTIFICATION_ID = Column(BigInteger, nullable=True)
    ISVIEW = Column(NVARCHAR(100), nullable=True)
    MESSAGE = Column(NVARCHAR, nullable=True)
    APPLICANT_ID = Column(NVARCHAR(100), nullable=True)

    class Config:
        orm_mode = True

class IXRequestVersions(Base):
    __tablename__ = "IX_REQUEST_VERSIONS"
    ID = Column(Numeric(18,0), primary_key=True, autoincrement=True)
    MODULE = Column(NVARCHAR(255), nullable=True)
    REQUEST_CATEGOTY = Column(NVARCHAR(255), nullable=True)
    VERSION = Column(Integer, nullable=True)
    DATE = Column(DateTime, nullable=True)
    REQUEST_DATA = Column(NVARCHAR, nullable=True)
    REQUEST_ID = Column(NVARCHAR(50), nullable=True)
    MODIFIED_BY = Column(NVARCHAR(255), nullable=True)

    class Config:
        orm_mode = True

class IXRoleMap(Base):
    __tablename__ = "IX_ROLE_MAP"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    PARENT_ID = Column(BigInteger, nullable=False)
    CHILD_ID = Column(BigInteger, nullable=False)

    class Config:
        orm_mode = True

class IXRolePermission(Base):
    __tablename__ = "IX_ROLE_PERMISSION"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    ROLE_ID = Column(NVARCHAR(255), nullable=True)
    PERMISSION_ID = Column(NVARCHAR(50), nullable=True)

    class Config:
        orm_mode = True

class IXSMSTemplates(Base):
    __tablename__ = "IX_SMS_TEMPLATES"
    ID = Column(BigInteger, primary_key=True, autoincrement=True)
    MESSAGE_EN = Column(NVARCHAR, nullable=True)
    MESSAGE_AR = Column(NVARCHAR, nullable=True)
    NAME = Column(NVARCHAR(255), nullable=True)
    CREATED_ON = Column(DateTime, nullable=True)
    UPDATED_ON = Column(DateTime, nullable=True)
    CREATED_BY = Column(NVARCHAR(255), nullable=True)
    UPDATED_BY = Column(NVARCHAR(255), nullable=True)

    class Config:
        orm_mode = True

# class IXNotificationLog(Base):
#     __tablename__ = "IX_NOTIFICATION_LOGS"

#     ID = Column(BigInteger, primary_key=True, autoincrement=True)
#     TYPE = Column(String(255), nullable=True)  
#     SENDER_ID = Column(String(255), nullable=True)  
#     SUBJECT = Column(NVARCHAR, nullable=True)
#     MESSAGE = Column(NVARCHAR, nullable=True)
#     DATE_TIME = Column(DateTime, nullable=False)
#     TO_LIST = Column(NVARCHAR, nullable=True)  
#     CC_LIST = Column(NVARCHAR, nullable=True)  
#     EMAIL_NOTIFICATION_ID = Column(NVARCHAR(255), nullable=True)  
#     MESSAGE_AR = Column(NVARCHAR, nullable=True)  
#     REQUEST_ID = Column(String(50), nullable=True)  
#     PAYLOAD = Column(NVARCHAR, nullable=True)  
#     STATUS = Column(String(50), nullable=True)  
# 
#     class Config:
#         orm_mode = True



class DepartmentUsers(Base):
    __tablename__ = 'DEPARTMENT_USERS'
 
    id = Column('ID', Integer, primary_key=True, autoincrement=True)
    deptId = Column('DEPT_ID',VARCHAR(20))
    levelId = Column('LEVEL_ID', Integer)
    userId = Column('USER_ID', NVARCHAR(200))
    updatedBy = Column('UPDATED_BY', NVARCHAR(255), ForeignKey('IX_USER_DETAILS.USER_ID'))
    updatedDate = Column('UPDATED_DATE', DateTime)
    isActive = Column('IS_ACTIVE', Boolean)
   
    class Config:
        orm_mode = True