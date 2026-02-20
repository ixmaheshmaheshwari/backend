from pydantic import BaseModel, Field
from datetime import datetime
from fastapi import UploadFile, File
from typing import Optional, List

class IXInterfaceMasterSchema(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None
    isActive: Optional[bool] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None

    class Config:
        orm_mode = True

class IXDynamicFormSchema(BaseModel):
    id: Optional[int] = None 
    formName: str
    description: Optional[str] = None
    lastUpdatedBy: Optional[str] = Field(None, exclude=True)
    updatedOn: Optional[datetime] = datetime.now()
    isActive: Optional[bool] = True
    form: Optional[str] = None
    attachmentType: Optional[str] = None
    formId: Optional[str] = None
    version: Optional[int] = None

class IXExceptionMaster(BaseModel):
    id: Optional[int] = None 
    name: str
    description: str 
    lastUpdatedBy: Optional[str] = Field(None, exclude=True)
    updatedOn: Optional[datetime] = datetime.now()
    isActive: Optional[bool] = True


class IXAppConfiguation(BaseModel):
    id: Optional[int] = None
    interfaceId: Optional[int] = None
    keyName: Optional[str] = None
    value: Optional[str] = None
    description: Optional[str] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None

    class Config:
        orm_mode = True


class IXDropdownMaster(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[bool] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None

    class Config:
        orm_mode = True


class IXDropdownValues(BaseModel):
    id: Optional[int] = None
    dropdownDetailsId: Optional[int] = None
    langId: Optional[str] = None
    value: Optional[str] = None

    class Config:
        orm_mode = True


class IXDropdownDetails(BaseModel):
    id: Optional[int] = None
    dropdownMasterId: Optional[int] = None
    type: Optional[str] = None
    dropdownKey: Optional[str] = None
    status: Optional[bool] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None
    dropdownValues: Optional[List[IXDropdownValues]] = None

    class Config:
        orm_mode = True

class IXUILabelValues(BaseModel):
    id: Optional[int] = None
    langId: Optional[str] = None
    value: Optional[str] = None
    uiLabelId: Optional[int] = None

    class Config:
        orm_mode = True

class IXUILabel(BaseModel):
    id: Optional[int] = None
    description: Optional[str] = None
    labelId: Optional[str] = None
    interfaceId: Optional[int] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    uiLabelValues: Optional[List[IXUILabelValues]] = None

    class Config:
        orm_mode = True


class IXBusinessMessageValues(BaseModel):
    id: Optional[int] = None
    businessMsgId: Optional[int] = None
    langId: Optional[str] = None
    value: Optional[str] = None

    class Config:
        orm_mode = True

class IXBusinessMessages(BaseModel):
    id: Optional[int] = None
    interfaceId: Optional[int] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str]=None
    updatedBy: Optional[str]=None
    values: Optional[List[IXBusinessMessageValues]]

    class Config:
        orm_mode = True

class IXDropdownMapping(BaseModel):
    interfaceId: Optional[int] = None
    dropdownMasterId: Optional[int] = None
    createdOn: Optional[datetime] = None
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None

    class Config:
        orm_mode = True

class IXSMSNotification(BaseModel):
    id: Optional[int] = None 
    name: str
    lastUpdatedBy: Optional[str] = Field(None, exclude=True)
    updatedOn: Optional[datetime] = datetime.now()
    messageEn: str
    messageAr: str


class IXMenu(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    managedBy: Optional[str] = None
    createdOn: Optional[datetime] = datetime.now()
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None
    updatedOn: Optional[datetime] = None

    class Config:
        orm_mode = True


class IXFeature(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    type: Optional[str] = None

    class Config:
        orm_mode = True

class IXPermission(BaseModel):
    id: Optional[str] = None
    moduleId: Optional[int] = None
    featureId: Optional[int] = None

    class Config:
        orm_mode = True

class IXModule(BaseModel):
    id: Optional[int] = None
    nameEn: Optional[str] = None
    nameAr: Optional[str] = None
    isSection: Optional[str] = None
    parentId: Optional[int] = None
    routeUrl: Optional[str] = None
    svg: Optional[str] = None
    icon: Optional[str] = None
    moduleOrder: Optional[int] = None
    type: Optional[str] = None
    menuId: Optional[int] = None
    isDisable: Optional[str] = None
    features: Optional[List] = None

    class Config:
        orm_mode = True

class IXEmailTemplateMaster(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None
    banner: Optional[str] = None
    isActive: Optional[bool] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None
    emailTemplateAttachment: Optional[list]=None

    class Config:
        orm_mode = True

class IXEmailTemplateAttachment(BaseModel):
    id: Optional[str] = None
    emailTemplateId: Optional[int] = None
    placeHolder: Optional[str] = None

    class Config:
        orm_mode = True

class IXEmailNotificatonsContent(BaseModel):
    id: Optional[int] = None
    langId: Optional[str] = None
    subject: Optional[str] = None
    message: Optional[str] = None
    emailNotificationId: Optional[int] = None
    language: Optional[str] = None

    class Config:
        orm_mode = True

class IXEmailRoles(BaseModel):
    id: Optional[int] = None
    roleId: Optional[str] = None
    emailNotificationId: Optional[int] = None
    receiverType: Optional[str] = None
    userType: Optional[str] = None

    class Config:
        orm_mode = True

class IXEmailUsers(BaseModel):
    id: Optional[int] = None
    emailId: Optional[str] = None
    emailNotificationId: Optional[int] = None
    receiverType: Optional[str] = None

    class Config:
        orm_mode = True

class IXEmailNotificatons(BaseModel):
    id: Optional[int] = None
    interfaceId: Optional[int] = None
    emailName: Optional[str] = None
    emailTempId: Optional[int] = None
    description: Optional[str] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None
    isTamm: Optional[str] = None
    emailContent: Optional[List[IXEmailNotificatonsContent]] = None
    roles: Optional[List[IXEmailRoles]] = None
    users: Optional[List[IXEmailUsers]] = None

    class Config:
        orm_mode = True


class IXOperation(BaseModel):
    id: Optional[int] = None
    interfaceId: Optional[int] = None
    operationName: Optional[str] = None
    description: Optional[str] = None
    isActive: Optional[bool] = None
    isPayload: Optional[bool] = None
    methodType: Optional[str] = None
    createdOn: Optional[datetime] = None
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None

    class Config:
        orm_mode = True


class IXPayloadConfig(BaseModel):
    id: Optional[int] = None
    operationId: Optional[int] = None
    start: Optional[bool] = None
    intermediate: Optional[bool] = None
    complete: Optional[bool] = None
    error: Optional[bool] = None

    class Config:
        orm_mode = True

class IXDocumentMaster(BaseModel):
    id: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None
    isActive: Optional[bool] = None
    attachments: Optional[list]

    class Config:
        orm_mode = True

class IXAttachmentInfo(BaseModel):
    id: Optional[str] = None
    requestId: Optional[str] = None
    type: Optional[str] = None
    fileType: Optional[str] = None
    fileName: Optional[str] = None
    attachmentTypeId: Optional[str] = None
    createdBy: Optional[str] = None
    createdDate: Optional[datetime] = None
    filePath: Optional[str] = None
    size: Optional[str] = None
    status: Optional[bool] = None
    cloneId: Optional[str] = None
    sourceOfUpload: Optional[str] = None
    expiryDate: Optional[datetime] = None
    isLinked: Optional[bool] = None
    fileContent: Optional[dict] = None

    class Config:
        orm_mode = True

class IXAttachmentNames(BaseModel):
    id: Optional[str] = None
    langId: Optional[str] = None
    name: Optional[str] = None
    attMasterId: Optional[str] = None

    class Config:
        orm_mode = True

class IXAttachmentMaster(BaseModel):
    id: Optional[str] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None
    status: Optional[bool] = None
    attachmentNames: Optional[List[IXAttachmentNames]] = None
    
    class Config:
        orm_mode = True


class IXUserDetails(BaseModel):
    userId: Optional[str] = None
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    firstNameAr: Optional[str] = None
    lastNameAr: Optional[str] = None
    fullName: Optional[str] = None
    fullNameAr: Optional[str] = None
    emailId: Optional[str] = None
    contactNumber: Optional[str] = None
    emiratesId: Optional[str] = None
    nationalityEn: Optional[str] = None
    nationalityAr: Optional[str] = None
    address: Optional[str] = None
    addressAr: Optional[str] = None
    personalEmail: Optional[str] = None
    personalContactNumber: Optional[str] = None
    directoryType: Optional[str] = None
    uuType: Optional[str] = None
    uuid: Optional[str] = None
    createdOn: Optional[datetime] = datetime.now()
    createdBy: Optional[str] = None
    updatedOn: Optional[datetime] = None
    updatedBy: Optional[str] = None
    isActive: Optional[bool] = None
    password: Optional[str] = None
    source: Optional[str] = None

    class Config:
        orm_mode = True

class IXRoles(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    userType: Optional[str] = None
    createdOn: Optional[datetime] = datetime.now()
    createdBy: Optional[str] = None
    updatedOn: Optional[datetime] = None
    updatedBy: Optional[str] = None
    isActive: Optional[bool] = None

    class Config:
        orm_mode = True

class IXUserRole(BaseModel):
    id: Optional[int] = None
    userId: Optional[str] = None
    mappingId: Optional[int] = None
    userType: Optional[str] = None
    roleId: Optional[int] = None
    createdOn: Optional[datetime] = datetime.now()
    createdBy: Optional[str] = None

    class Config:
        orm_mode = True


class IXAuditLogPayload(BaseModel):
    id: Optional[int] = None
    auditLogId: Optional[int] = None
    payload: Optional[str] = None

    class Config:
        orm_mode = True


class IXApplicantPermissions(BaseModel):
    id: Optional[int] = None
    applicantId: Optional[str] = None
    moduleId: Optional[int] = None
    isEnable: Optional[bool] = None

    class Config:
        orm_mode = True

class IXAttachmentConfig(BaseModel):
    id: Optional[str] = None
    isRequired: Optional[bool] = None
    displayOrder: Optional[str] = None
    parentId: Optional[str] = None
    maxFilesAllowed: Optional[str] = None
    allowedFileTypes: Optional[str] = None
    allowedFileSize: Optional[str] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None
    status: Optional[bool] = None
    isExpiryRequired: Optional[bool] = None
    sectionId: Optional[int] = None
    attachmentMasterId: Optional[str] = None

    class Config:
        orm_mode = True

class IXAttachmentSections(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    attachmentServiceId: Optional[str] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None
    status: Optional[bool] = None

    class Config:
        orm_mode = True

class IXAttachmentServices(BaseModel):
    id: Optional[str] = None
    name: Optional[str] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None
    status: Optional[bool] = None
    serviceId: Optional[str] = None

    class Config:
        orm_mode = True

class IXAuditLogsDetails(BaseModel):
    id: Optional[int] = None
    auditLogId: Optional[int] = None
    transactionTime: Optional[datetime] = None
    logType: Optional[str] = None
    message: Optional[str] = None

    class Config:
        orm_mode = True

class IXAuditLogsInfo(BaseModel):
    id: Optional[int] = None
    transactionId: Optional[str] = None
    operationId: Optional[int] = None
    message: Optional[str] = None
    startTime: Optional[datetime] = None
    endTime: Optional[datetime] = None
    actedBy: Optional[str] = None
    transactionState: Optional[str] = None
    serverNode: Optional[str] = None

    class Config:
        orm_mode = True

class IXDocuments(BaseModel):
    id: Optional[str] = None
    fileName: Optional[str] = None
    requestId: Optional[str] = None
    sharePointPath: Optional[str] = None
    isActive: Optional[str] = None

    class Config:
        orm_mode = True

class IXDocumentTemplateMap(BaseModel):
    id: Optional[int] = None
    type: Optional[str] = None
    keyName: Optional[str] = None
    childKeyName: Optional[str] = None
    documentMasterId: Optional[str] = None
    userId: Optional[str] = None

    class Config:
        orm_mode = True

class IXNotificationLogs(BaseModel):
    id: Optional[int] = None
    type: Optional[str] = None
    senderId: Optional[str] = None
    subject: Optional[str] = None
    message: Optional[str] = None
    createdOn: Optional[datetime] = datetime.now()
    toList: Optional[str] = None
    ccList: Optional[str] = None
    emailNotificationId: Optional[str] = None
    status: Optional[str] = None
    payload: Optional[str] = None
    applicantId: Optional[str] = None
    attachmentId: Optional[str] = None
    requestId : Optional[str] = None

    class Config:
        orm_mode = True

class IXNotifyRequest(BaseModel):
    requestId: Optional[str] = None
    updatedBy: Optional[str] = None
    updatedOn: Optional[datetime] = None
    notificationRequired: Optional[bool] = None
    requestCategory: Optional[str] = None

    class Config:
        orm_mode = True

class IXProcessConfiguration(BaseModel):
    id: Optional[str] = None
    name: Optional[str] = None
    processId: Optional[str] = None
    category: Optional[str] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None
    interfaceId: Optional[int] = None

    class Config:
        orm_mode = True

class IXProcessRuleList(BaseModel):
    id: Optional[str] = None
    stepRuleId: Optional[str] = None
    keyName: Optional[str] = None
    operator: Optional[str] = None
    value: Optional[str] = None
    andOr: Optional[str] = None

    class Config:
        orm_mode = True

class IXProcessSteps(BaseModel):
    id: Optional[str] = None
    processConfigId: Optional[str] = None
    taskName: Optional[str] = None
    orderId: Optional[str] = None
    condition: Optional[str] = None
    isParallel: Optional[bool] = None
    slaDays: Optional[str] = None

    class Config:
        orm_mode = True

class IXProcessStepActions(BaseModel):
    id: Optional[str] = None
    processStepId: Optional[str] = None
    action: Optional[str] = None
    button: Optional[str] = None
    requestStatus: Optional[str] = None
    processStatus: Optional[str] = None
    notificationId: Optional[str] = None
    smsId: Optional[int] = None

    class Config:
        orm_mode = True

class IXProcessStepRoles(BaseModel):
    id: Optional[str] = None
    roleId: Optional[str] = None
    userType: Optional[str] = None
    stepRuleId: Optional[str] = None

    class Config:
        orm_mode = True

class IXProcessStepRules(BaseModel):
    id: Optional[str] = None
    processStepId: Optional[str] = None
    name: Optional[str] = None

    class Config:
        orm_mode = True

class IXReminder(BaseModel):
    id: Optional[int] = None
    requestId: Optional[str] = None
    requestType: Optional[str] = None
    pageType: Optional[str] = None
    notificationId: Optional[int] = None
    isView: Optional[str] = None
    message: Optional[str] = None
    applicantId: Optional[str] = None

    class Config:
        orm_mode = True

class IXRequestVersions(BaseModel):
    id: Optional[int] = None
    module: Optional[str] = None
    requestCategory: Optional[str] = None
    version: Optional[int] = None
    date: Optional[datetime] = None
    requestData: Optional[str] = None
    requestId: Optional[str] = None
    modifiedBy: Optional[str] = None

    class Config:
        orm_mode = True

class IXRoleMap(BaseModel):
    id: Optional[int] = None
    parentId: Optional[int] = None
    childId: Optional[int] = None

    class Config:
        orm_mode = True

class IXRolePermission(BaseModel):
    id: Optional[int] = None
    roleId: Optional[str] = None
    permissionId: Optional[str] = None

    class Config:
        orm_mode = True

class IXSMSTemplates(BaseModel):
    id: Optional[int] = None
    messageEn: Optional[str] = None
    messageAr: Optional[str] = None
    name: Optional[str] = None
    createdOn: Optional[datetime] = datetime.now()
    updatedOn: Optional[datetime] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None

    class Config:
        orm_mode = True

class IXProcessRuleListIn(BaseModel):
    key: Optional[str] = None
    operator: Optional[str] = None
    value: Optional[str] = None
    andOr: Optional[str] = None

class IXProcessStepRoleIn(BaseModel):
    userType: Optional[str] = None
    roleId: Optional[str] = None

class IXProcessStepRuleIn(BaseModel):
    name: Optional[str] = None
    rules: Optional[List[IXProcessRuleListIn]] = None
    roles: Optional[List[IXProcessStepRoleIn]] = None

class IXProcessStepActionIn(BaseModel):
    action: Optional[str] = None
    button: Optional[str] = None
    requestStatus: Optional[str] = None
    processStatus: Optional[str] = None
    emailNotification: Optional[str] = None
    smsNotification: Optional[str] = None

class IXProcessStepIn(BaseModel):
    orderId: Optional[str] = None
    taskName: Optional[str] = None
    condition: Optional[str] = None
    isParallel: Optional[bool] = None
    slaDays: Optional[str] = None
    processAction: Optional[List[IXProcessStepActionIn]] = None
    processRules: Optional[List[IXProcessStepRuleIn]] = None

class IXProcessConfigurationIn(BaseModel):
    name: Optional[str] = None
    processId: Optional[str] = None
    category: Optional[str] = None
    processSteps: Optional[List[IXProcessStepIn]] = None

class LoggedUser(BaseModel):
    userId: Optional[str] = None
    userName: Optional[str] = None
    expiry: Optional[int] = None
    roles: Optional[list] = None
