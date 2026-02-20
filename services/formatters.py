from datetime import datetime
from collections import defaultdict

def formateModuleByMenu(rows):
    if not rows or len(rows) == 0:
        return {}
    modules = {}
    for row in rows:
        mod_id = row['moduleId']
        if not mod_id:
            continue
        if mod_id not in modules:
            modules[mod_id] = {
                "id": mod_id,
                "nameEn": row['moduleNameEn'],
                "nameAr": row['moduleNameAr'],
                "parentId": row['parentId'],
                "isSection": row['isSection'],
                "routeUrl": row['routeUrl'],
                "svg": row['svg'],
                "icon": row['icon'],
                "moduleOrder": row['moduleOrder'],
                "features": [],
                "permissions": [],
                "subModules": []
            }
        # Add features/permissions if present
        if row['featureId']:
            feature = {
                "id": row['featureId'],
                "name": row['featureName'],
                "type": row['featureType'],
                "permissionId": row['permissionId']
            }
            if feature not in modules[mod_id]["features"]:
                modules[mod_id]["features"].append(feature)
            if row['permissionId'] and row['permissionId'] not in modules[mod_id]["permissions"]:
                modules[mod_id]["permissions"].append(row['permissionId'])

    # Build parent-child relationships
    module_list = list(modules.values())
    id_to_module = {m["id"]: m for m in module_list}
    root_modules = []
    for m in module_list:
        parent_id = m["parentId"]
        if parent_id and parent_id in id_to_module:
            id_to_module[parent_id]["subModules"].append(m)
        else:
            root_modules.append(m)
    resp = {
        "id": rows[0]['id'],
        "name": rows[0]['name'],
        "managedBy": rows[0]['managedBy'],
        "modules": root_modules
    }
    return resp


    # main_id = str(input_tuples[0][0])  
    # main_name = input_tuples[0][1]  
    # managed_by = input_tuples[0][2]

    # json_data = {
    #     "id": main_id,
    #     "name": main_name,
    #     "managedBy": managed_by,
    #     "modules": []
    # }
    # module_dict = {}
    # for row in input_tuples:
    #     module_id = str(row[3])
    #     if module_id not in module_dict:
    #         module_dict[module_id] = {
    #             "id": module_id,
    #             "name": row[4],
    #             "parentId": str(row[6]) if row[6] is not None else None,
    #             "isSection": "true" if row[5] else "false",
    #             "routeUrl": row[7],
    #             "svg": row[8],
    #             "icon": row[9],
    #             "order": str(row[10]) if row[10] is not None else "0",
    #             "features": [],
    #             "subModule": []
    #         }
    #     feature_id = row[11]  
    #     if feature_id is not None:
    #         feature = {
    #             "id": str(feature_id),
    #             "name": row[12],
    #             "type": row[13],
    #             "permissionId": str(row[14]) if row[14] is not None else None
    #         }
    #         module_dict[module_id]["features"].append(feature)
    # json_data["modules"] = list(module_dict.values())

    # return json_data

def formatParticularOps(input_tuples, input_log_config):
    if not input_tuples:
        return {}
    (
        operation_id, interface_id, operation_name, description, last_updated_by,
        last_updated_date, enable_logs, is_active, is_process, send_error_notification,
        method_type, override, *log_values
    ) = input_tuples[0]

    if isinstance(last_updated_date, datetime):
        last_updated_date = last_updated_date.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    
    log_level_config = [
        {
            "ID": getattr(log, "ID"),
            "OPERATION_ID": getattr(log, "OPERATION_ID"),
            "LOG_LEVEL_ID": getattr(log, "LOG_LEVEL_ID"),
            "IS_ENABLE": getattr(log, "IS_ENABLE"),
        }
        for log in input_log_config
    ]
    # TODO - ADD USERNAME AND EMAIL DYNAMICALLY
    result = {
        "ID": str(operation_id),
        "INTERFACE_ID": str(interface_id),
        "OPERATION_NAME": operation_name,
        "DESCRIPTION": description,
        "LAST_UPDATED_BY": {
            "USER_ID": last_updated_by,
            "USER_NAME": "IX Administrator",
            "EMAIL_ID": "email", 
            "CONTACT_NUMBER": None
        },
        "LAST_UPDATED_DATE": last_updated_date,
        "ENABLE_LOGS": enable_logs,
        "IS_ACTIVE": is_active,
        "IS_PROCESS": is_process,
        "SEND_ERROR_NOTIFICATION": send_error_notification,
        "METHOD_TYPE": method_type,
        "OVERRIDE": override,
        "LOG_LEVEL_CONFIG": log_level_config
    }
    return result

def format_business_messages(rows, total_records, pageNumber, pageSize):
    grouped = defaultdict(lambda: {
        "id": None,
        "createdOn": None,
        "updatedOn": None,
        "createdBy": None,
        "updatedBy": None,
        "values": []
    })

    for row in rows:
        msg_id = row.buss_msg_id
        group = grouped[msg_id]
        if group["id"] is None:
            group.update({
                "id": msg_id,
                "createdOn": row.CREATED_ON,
                "updatedOn": row.UPDATED_ON,
                "createdBy": row.CREATED_BY,
                "updatedBy": row.UPDATED_BY
            })

        group["values"].append({
            "id": row.label_id,
            "bussMsgId": msg_id,
            "langId": row.LANG_ID,
            "value": row.VALUE
        })

    return {
        "output": list(grouped.values()),
        "errors": [{"code": "0", "msgCode": "Success"}],
        "pageInfo": {
            "totalCount": str(total_records),
            "currentPageNo": str(pageNumber),
            "pageSize": str(pageSize)
        }
    }

def formatParticularEmailTemplate(input_dicts):
    if not input_dicts or not input_dicts[0].get('id'):
        return {"output": {}, "errors": [{"status": "Not Found", "code": "404", "detail": None}]}

    first_row = input_dicts[0]
    output = {
        "id": str(first_row.get('id')),
        "name": first_row.get('name'),
        "description": first_row.get('description'),
        "banner": first_row.get('banner'),
        "isActive": str(first_row.get('isActive')).lower() if first_row.get('isActive') is not None else None,
        "createdOn": str(first_row.get('createdOn')) if first_row.get('createdOn') else None,
        "updatedOn": str(first_row.get('updatedOn')) if first_row.get('updatedOn') else None,
        "createdBy": str(first_row.get('createdBy')) if first_row.get('createdBy') else None,
        "updatedBy": str(first_row.get('updatedBy')) if first_row.get('updatedBy') else None,
        "emailTemplateAttachment": []
    }

    # Group by email_template_attachment_id
    eta_map = {}
    for row in input_dicts:
        eta_id = row.get('email_template_attachment_id')
        if not eta_id:
            continue
        placeholder = row.get('placeHolder') or row.get('place_holder')
        if eta_id not in eta_map:
            eta_map[eta_id] = {
                "id": str(eta_id),
                "emailTemplateId": str(row.get('id')),
                "placeHolder": placeholder,
                "attachments": []
            }
        # Only add attachment if it has a valid id
        if row.get('attachmentId') or row.get('attachment_id'):
            eta_map[eta_id]["attachments"].append({
                "id": str(row.get('attachmentId') or row.get('attachment_id')),
                "requestId": str(row.get('requestId') or row.get('request_id')),
                "type": row.get('type'),
                "fileType": row.get('fileType') or row.get('file_type'),
                "fileName": row.get('fileName') or row.get('file_name'),
                "attTypeId": row.get('attTypeId') or row.get('attachment_type_id'),
                "filePath": row.get('filePath') or row.get('filepath'),
                "size": str(row.get('size')) if row.get('size') is not None else None,
                "status": row.get('status'),
                "cloneId": row.get('cloneId') or row.get('clone_id'),
                "sourceOfUpload": row.get('sourceOfUpload') or row.get('source_of_upload'),
                "expiryDate": row.get('expiryDate') if row.get('expiryDate') else (
                    row.get('expiry_date') if row.get('expiry_date') else None
                ),
                "isLinked": row.get('isLinked') or row.get('is_linked'),
                "createdOn": str(row.get('attachmentCreatedOn')) if row.get('attachmentCreatedOn') else (
                    str(row.get('attachment_created_on')) if row.get('attachment_created_on') else None
                ),
            })

    output['emailTemplateAttachment'] = list(eta_map.values())

    return {
        "output": output,
        "errors": [{"status": "Success", "code": "0", "detail": None}]
    }

def formatAttachmentMaster(input_tuples):
    if not input_tuples:
        return []

    attachment_dict = defaultdict(lambda: {
        "id": None,
        "createdOn": None,
        "createdBy": {
            "userId": None,
            "userName": None,
            "emailId": "email",
            "contactNumber": None
        },
        "updatedBy": {
            "userId": None
        },
        "updatedOn": None,
        "status": None,
        "attachmentNames": []
    })

    for row in input_tuples:
        (
            total_count, 
            attachment_id,
            created_on,
            created_by,
            last_modified_by,
            last_modified_date,
            status,
            att_name_id_ar,
            att_name_id_en,
            name_ar,
            name_en
        ) = row

        formatted_created_on = created_on.strftime("%Y-%m-%d %H:%M:%S") if isinstance(created_on, datetime) else None
        formatted_last_modified_date = last_modified_date.strftime("%Y-%m-%d %H:%M:%S") if isinstance(last_modified_date, datetime) else None

        attachment_entry = attachment_dict[attachment_id]

        if attachment_entry["ID"] is None:
            attachment_entry.update({
                "id": attachment_id,
                "createdOn": formatted_created_on,
                "createdBy": {
                    "userId": created_by,
                    "userName": "IX Administrator",
                    "emailId": "email",
                    "contactNumber": None
                },
                "updatedBy": {
                    "userId": last_modified_by
                },
                "updatedOn": formatted_last_modified_date,
                "status": True if status else False,
            })

        attachment_entry["ATTACHMENT_NAMES"].extend([
            {
                "id": att_name_id_ar,
                "langId": "AR",
                "name": name_ar,
                "attachmentId": f"{attachment_id}"
            },
            {
                "id": att_name_id_en,
                "langId": "EN",
                "name": name_en,
                "attachmentId": f"{attachment_id}"
            }
        ])

    return list(attachment_dict.values())

def formatDynamicForm(input_tuples):
    if not input_tuples:
        return {}
    dynamic_form = defaultdict(lambda: {
        "ID": None,
        "FORM_NAME": None,
        "DESCRIPTION": None,
        "IS_ACTIVE": None,
        "FORM": None,
        "FORM_ID": None,
        "VERSION": None,
        "UPDATED_BY": {
            "USER_NAME": None
        },
        "LAST_UPDATED_DATE": None,
    })
    for row in input_tuples:
        total_records,id, form_name, description, last_updated_by, last_updated_date, is_active, form, attachment_type, form_id, version, rn, total_count,   = row
        if form_id not in dynamic_form:
            dynamic_form[form_id].update({
                "ID": id,
                "FORM_NAME": form_name,
                "DESCRIPTION": description,
                "IS_ACTIVE": is_active,
                "FORM": form,
                "FORM_ID": form_id,
                "VERSION": version,
                "LAST_UPDATED_BY": {
                    "USER_NAME": last_updated_by
                },
                "LAST_UPDATED_DATE": last_updated_date.strftime("%Y-%m-%d %H:%M:%S") if isinstance(last_updated_date, datetime) else None,
            })
    return list(dynamic_form.values())

def formatParticularEmailNotification(input_tuples):
    if not input_tuples:
        return {}
    email_notification = defaultdict(lambda: {
        "id": None,
        "emailName": None,
        "interfaceId": None,
        "emailTempId": None,
        "description": None,
        "updatedBy": None,
        "updatedOn": None,
        "emailContent": [],
        "roles": [],
        "users": [],
    })

    for row in input_tuples:
        (
            email_id, interface_id, et_id, email_name, description,
            last_updated_by, last_updated_date, et_content_id, email_notification_id, 
            lang_id, language, message, subject, email_roles_id, receiver_type,
            user_type, role_id, email_users_id, users_receiver_type, users_email_id
        ) = row 

        if email_id not in email_notification:
            email_notification[email_id].update({
                "id": email_id,
                "emailName": email_name,
                "interfaceId": interface_id,
                "emailTempId": et_id,
                "description": description,
                "updatedBy": last_updated_by,
                "updatedOn": last_updated_date.strftime("%Y-%m-%d %H:%M:%S") if isinstance(last_updated_date, datetime) else None,
            })

        new_email_role = {
            "emailNotificationId": email_notification_id,
            "id": email_roles_id,
            "receiverType": receiver_type,
            "roleId": role_id,
            "userType": user_type
        }
        
        if new_email_role not in email_notification[email_id]["roles"]:
            email_notification[email_id]["roles"].append(new_email_role)
        
        new_email_user = {
            "emailNotificationId": email_notification_id,
            "id": email_users_id,
            "emailId": users_email_id,
            "receiverType": users_receiver_type
        }
        
        if new_email_user not in email_notification[email_id]["users"]:
            email_notification[email_id]["users"].append(new_email_user)

        new_email_content = {
            "id": et_content_id,
            "emailNotificationId": email_notification_id,
            "langId": lang_id,
            "language": language,
            "message": message,
            "subject": subject
        }

        if new_email_content not in email_notification[email_id]["emailContent"]:
            email_notification[email_id]["emailContent"].append(new_email_content)

    return list(email_notification.values())

def formatUILabel(input_tuples):
    if not input_tuples:
        return []

    ui_label_dict = defaultdict(lambda: {
        "id": None,
        "labelId": None,
        "description": None,
        "createdOn": None,
        "updatedOn": None,
        "createdBy": None,
        "updatedBy": None,
        "uiLabelValues": []
    })

    for row in input_tuples:
        (
            count,
            label_id,
            ui_label_id,
            description,
            created_date,
            last_updated_date,
            created_by,
            updated_by,
            label_value_en,
            label_value_ar,
            label_value_id_ar,
            label_value_id_en
        ) = row

        formatted_last_updated_date = (
            last_updated_date.strftime("%Y-%m-%d %H:%M:%S") if isinstance(last_updated_date, datetime) else None
        )

        label_entry = ui_label_dict[label_id]

        if label_entry["id"] is None:
            label_entry.update({
                "id": label_id,                
                "labelId": ui_label_id if ui_label_id else None,
                "description": description if description else None,
                "createdOn": created_date,
                "updatedOn": formatted_last_updated_date,
                "createdBy": created_by,
                "updatedBy": updated_by
            })

        label_entry["uiLabelValues"].extend([
            {
                "id": label_value_id_ar,
                "uiLabelId": label_id,
                "value": label_value_ar,
                "langId": "AR"
            },
            {
                "id": label_value_id_en,
                "uiLabelId": label_id,
                "value": label_value_en,
                "langId": "EN"
            }
        ])

    return list(ui_label_dict.values())

def formatExceptionNotification(input_tuples):
    if not input_tuples:
        return {}
    exception_notification = defaultdict(lambda: {
        "ID": None,
        "EMAIL_NAME": None,
        "EMAIL_NOTIFICATION_ID": None,
        "EXCEPTION_ID": None,
        "EXCEPTION_MASTER_NAME": None,
        "OPERATION_ID": None,
        "OPERATION_NAME": None,
        "PRIORITY": None,
        "UPDATED_BY": {
            "USER_ID": None,
            "USER_NAME": None,
            "EMAIL_ID": None,
            "CONTACT_NUMBER": None
        },
        "LAST_UPDATED_DATE": None,
    })

    for row in input_tuples:
        (total_count, id, exception_id, email_notification_id, priority, last_updated_by, last_updated_date,
        email_name, operation_name, exception_master_id, exception_master_name) = row
        if id not in exception_notification:
            exception_notification[id].update({
                "ID": id,
                "EMAIL_NAME": email_name,
                "EMAIL_NOTIFICATION_ID": email_notification_id,
                "EXCEPTION_ID": exception_id,
                "EXCEPTION_MASTER_NAME": exception_master_name,
                "OPERATION_ID": exception_master_id,
                "OPERATION_NAME": operation_name,
                "PRIORITY": priority,
                "UPDATED_BY": {
                    "USER_ID": last_updated_by,
                    "USER_NAME": "IX Administrator",
                    "EMAIL_ID": "email",
                    "CONTACT_NUMBER": None
                },
                "LAST_UPDATED_DATE": last_updated_date.strftime("%Y-%m-%d %H:%M:%S") if isinstance(last_updated_date, datetime) else None
            })
    return list(exception_notification.values())

def formatParticularDropdownDetails(dropdown_master_result, dropdown_details_result):
    if not dropdown_master_result:
        return []

    dropdown_master_id = dropdown_master_result[0]['id']
    last_updated_by = dropdown_master_result[0]['updatedBy']
    last_updated_date = dropdown_master_result[0]['updatedOn']
    print(type(last_updated_date))


    dropdown_details = {
        dropdown_master_id: {
            "id": dropdown_master_id,
            "name": dropdown_master_result[0]['name'],
            "description": dropdown_master_result[0]['description'],
            "status": dropdown_master_result[0]['status'],
            "updatedBy": {
                "userId": last_updated_by,
                "userName": last_updated_by,
                "emailId": "email",
                "contactNumber": None
            },
            "updatedOn": last_updated_date,
            "dropdownDetails": []
        }
    }

    master_entry = dropdown_details[dropdown_master_id]

    for row in dropdown_details_result:
        (
            total_count, 
            dropdown_detail_id,
            dropdown_value_id_ar,
            dropdown_value_id_en,
            value_ar,
            value_en,
            dropdown_key,
            dropdown_type,
            dropdown_status,
            created_on,
        ) = row
        print("rowwwww", row)

        detail_entry = next(
            (d for d in master_entry["dropdownDetails"] if d["id"] == dropdown_detail_id), 
            None
        )

        if detail_entry is None:
            detail_entry = {
                "id": dropdown_detail_id,
                "dropdownMasterId": dropdown_master_id,
                "dropdownKey": dropdown_key,
                "type": dropdown_type,
                "status": dropdown_status,
                "updatedBy": {
                    "userId": last_updated_by,
                    "userName": last_updated_by,
                    "emailId": "email",
                    "contactNumber": None
                },
                "createdOn": created_on,
                "dropdownValues": []
            }
            master_entry["dropdownDetails"].append(detail_entry)

        existing_lang_ids = {val["langId"] for val in detail_entry["dropdownValues"]}

        if "AR" not in existing_lang_ids and value_ar is not None:
            detail_entry["dropdownValues"].append({
                "dropdownDetailsId": dropdown_detail_id,
                "id": dropdown_value_id_ar,
                "value": value_ar,
                "langId": "AR"
            })

        if "EN" not in existing_lang_ids and value_en is not None:
            detail_entry["dropdownValues"].append({
                "dropdownDetailsId": dropdown_detail_id,
                "id": dropdown_value_id_en,
                "value": value_en,
                "langId": "EN"
            })

    return list(dropdown_details.values())

def formateDropdownByInterface(input_tuples):
    if not input_tuples:
        return []
    print(input_tuples)
    dropdown_master = defaultdict(lambda: {

        "interfaceId": None,
        "masterId": None,
        "dropdownName": None,
        "updatedOn": None,
        "createdOn": None,
        "createdBy": {
            "userName": None
        },
        "updatedBy": {
            "userName": None
        }
    })
    for row in input_tuples:
        (total_count, id, name, interface_id, master_id, 
        UPDATED_ON, CREATED_ON) = row
        if id not in dropdown_master:
            dropdown_master[id].update({
                "interfaceId": interface_id,
                "masterId": master_id,
                "dropdownName": name,
                "updatedOn": UPDATED_ON.strftime("%Y-%m-%d %H:%M:%S") if isinstance(UPDATED_ON, datetime) else None,
                "createdOn": CREATED_ON,
                "createdBy": 
                {
                    "userName": "ixAdmin"
                },
                "updatedBy": 
                {
                    "userName": "ixAdmin"
                }
            })
    return list(dropdown_master.values())

def formatNotificationLog(input_tuples):
    if not input_tuples:
        return {}
    notification_log = defaultdict(lambda: {
        "id": None,
        "type": None,
        "senderId": None,
        "subject": None,
        "messageEn": None,
        "messageAr": None,
        "createdOn": None,
        "toList": None,
        "ccList": None,
        "emailNotificationId": None,
        "status": None,
        "payload": None,
        "applicantId": None,
        "attachmentId": None,
    })
    for row in input_tuples:
        (id, type, senderId, subject, messageEn, messageAr, createdOn, toList, ccList, emailNotificationId, status, payload, applicantId, attachmentId) = row
        notification_log[id].update({
            "id": id,
            "type": type,
            "senderId": senderId,
            "subject": subject,
            "messageEn": messageEn,
              "messageAr": messageAr,
            "createdOn": createdOn.strftime("%Y-%m-%d %H:%M:%S") if isinstance(createdOn, datetime) else None,
            "toList": toList,
            "ccList": ccList,
            "emailNotificationId": emailNotificationId,
            "status": status,
            "payload": payload,
            "applicantId": applicantId,
            "attachmentId": attachmentId,
        })
    return list(notification_log.values())


def formatAuditLog(input_tuples):
    if not input_tuples:
        return []

    audit_master = defaultdict(lambda: {
        "id": None,
        "interfaceName": None,
        "operationName": None,
        "message": None,
        "startTime": None,
        "endTime": None,
        "timeTaken": None,
        "transactionState": None,
        "serverNode": None
    })

    for row in input_tuples:
        (
            id,
            interface_name,
            operation_name,
            message,
            start_time,
            end_time,
            time_taken,
            transaction_state,
            server_node,
            total_count 
        ) = row

        if id not in audit_master:
            audit_master[id].update({
                "id": str(id),
                "interfaceName": str(interface_name) if interface_name else None,
                "operationName": str(operation_name) if operation_name else None,
                "message": str(message) if message else None,
                "startTime": str(start_time) if start_time else None,
                "endTime": str(end_time) if end_time else None,
                "timeTaken": str(time_taken) if time_taken else None, 
                "transactionState": str(transaction_state) if transaction_state else None,
                "serverNode": str(server_node) if server_node else None
            })

    return list(audit_master.values())

def formatAuditLogResponse(audit_log):
    return {
        "errors": [{"code": "0", "msgCode": "Success"}],
        "output": {
            "id": str(audit_log.ID),
            "interfaceName": audit_log.OPERATION_ID,
            "operationName": audit_log.MESSAGE,
            "message": audit_log.MESSAGE,
            "startTime": audit_log.START_TIME,
            "endTime": audit_log.END_TIME,
            "transactionState": audit_log.TRANSACTION_STATE,
            "serverNode": audit_log.SERVER_NODE,
            "auditLogDetails": [
                {
                    "id": str(detail.ID),
                    "auditLogId": str(detail.AUDIT_LOG_ID),
                    "transactionTime": detail.TRANSACTION_TIME,
                    "logType": detail.LOG_TYPE,
                    "message": detail.MESSAGE,
                }
                for detail in audit_log.details
            ],
        },
    }

def format_operation(op):
    print(op.ID)
    return {
    "id": str(op.ID),
    "interfaceId": str(op.INTERFACE_ID),
    "operationName": op.OPERATION_NAME,
    "description": op.DESCRIPTION,
    "isActive": str(op.IS_ACTIVE),
    "isPayload": op.IS_PAYLOAD,
    "methodType": op.METHOD_TYPE,
    "createdOn": op.CREATED_ON.isoformat() if op.CREATED_ON else None,
    "updatedOn": op.UPDATED_ON.isoformat() if op.UPDATED_ON else None,
    "createdBy": {
        "userName": op.CREATED_BY
    },
    "updatedBy": {
        "userName": op.UPDATED_BY
    }
}

def format_operation_record(op):
    return {
        "id": str(op.get("id")),
        "interfaceId": str(op.get("interfaceId")),
        "operationName": op.get("operationName"),
        "description": op.get("description"),
        "isActive": "1" if op.get("isActive") else "0",
        "isPayload": None if op.get("isPayload") is None else str(op.get("is_payload")),
        "methodType": op.get("methodType"),
        "createdOn": op.get("createdOn"),
        "updatedOn":op.get("updatedOn"),
        "createdBy":op.get("createdBy"),
          "updatedBy":op.get("updatedBy")
    }

def formatAuditLog(input_tuples):
    if not input_tuples:
        return []

    audit_master = {}

    for row in input_tuples:
        row_dict = dict(row._mapping)

        id = row_dict["ID"]

        if id not in audit_master:
            audit_master[id] = {
                "id": str(id),
                "interfaceName": row_dict.get("INTERFACE_NAME"),
                "operationName": row_dict.get("OPERATION_NAME"),
                "message": row_dict.get("MESSAGE"),
                "startTime": str(row_dict.get("START_TIME")) if row_dict.get("START_TIME") else None,
                "endTime": str(row_dict.get("END_TIME")) if row_dict.get("END_TIME") else None,
                "timeTaken": str((row_dict.get("END_TIME") - row_dict.get("START_TIME")).total_seconds() * 1000) if row_dict.get("START_TIME") and row_dict.get("END_TIME") else None,
                "transactionState": row_dict.get("TRANSACTION_STATE"),
                "serverNode": row_dict.get("SERVER_NODE")
            }

    return list(audit_master.values())

def formatDropdownDetailsWithValues(input_dicts):
    if not input_dicts:
        return {"output": [], "errors": [{"status": "Not Found", "code": "404", "detail": None}]}

    # Group by dropdown details ID
    details_map = {}
    
    for row in input_dicts:
        detail_id = row.get('dropdownDetailsId')
        if not detail_id:
            continue
            
        # Initialize detail if not exists
        if detail_id not in details_map:
            details_map[detail_id] = {
                "id": str(detail_id),
                "type": row.get('type') or "",
                "dropdownKey": row.get('dropdownKey') or "",
                "status": row.get('detail_status') or True,
                "createdOn": row.get('detail_created_on') or "",
                "updatedOn": row.get('detail_updated_on') or "",
                "createdBy": row.get('detail_created_by') or "ixAdmin",
                "updatedBy": row.get('detail_updated_by') or "ixAdmin",
                "values": []
            }
        
        # Add value if it exists - use the correct field names from debug output
        value_id = row.get('dropdown_value_id')  # This is the correct field name
        lang_id = row.get('langId')
        value = row.get('value')
        
        # Only add if we have a valid value record (not just a detail record)
        if value_id and lang_id and value:
            details_map[detail_id]["values"].append({
                "id": str(value_id),
                "dropdownDetailsId": str(detail_id),
                "langId": lang_id,
                "value": value
            })

    output = list(details_map.values())
    
    return {
        "output": output,
        "errors": [{"status": "Success", "code": "0", "detail": None}],
        "pageInfo": {
            "totalRecords": str(len(output))
        }
    }
 