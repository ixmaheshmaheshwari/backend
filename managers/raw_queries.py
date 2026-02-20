from collections import defaultdict
from sqlalchemy import text,bindparam
from utils.general_helpers import map_snakecase_to_camelcase
from models import admin_models
from datetime import datetime


def fetchDynamicFormByLatestVersion(db, search, limit, skip):
    query = text("""WITH RankedForms AS (SELECT 
        * ,
        ROW_NUMBER() OVER (PARTITION BY FORM_ID ORDER BY VERSION DESC) AS rn,
        COUNT(*) OVER() AS TOTAL_RECORDS
        FROM IX_DYNAMIC_FORM WHERE FORM_NAME LIKE '%{}%'
        )
        SELECT TOTAL_RECORDS, * 
        FROM RankedForms
        WHERE rn=1
        ORDER BY FORM_ID
        OFFSET {} ROWS FETCH NEXT {} ROWS ONLY""".format(search, skip, limit))
    result = db.execute(query)
    return result

def fetchDropdownInfoByInterface(db, search, interface_id, skip, limit):
    query = text("""WITH Data AS (
                    SELECT 
                        idm.ID, idm.NAME,idm2.INTERFACE_ID, idm2.DROPDOWN_MASTER_ID,
                        idm.UPDATED_BY, idm2.CREATED_BY, idm2.UPDATED_ON, idm2.CREATED_ON
                    FROM IX_DROPDOWN_MASTER idm
                    JOIN IX_DROPDOWN_MAPPING idm2   
                        ON idm.ID = idm2.DROPDOWN_MASTER_ID
                    WHERE idm2.INTERFACE_ID = {}
                    AND idm.NAME LIKE '%{}%'
                ),
                TotalCount AS (
                    SELECT COUNT(DISTINCT data.id) AS total_records FROM Data
                )
                SELECT 
                    (SELECT total_records FROM TotalCount) AS total_records,
                    d.ID, d.NAME, d.INTERFACE_ID, d.DROPDOWN_MASTER_ID,
                    d.UPDATED_ON, d.CREATED_ON
                FROM Data d
                ORDER BY d.ID
                OFFSET {} ROWS FETCH NEXT {} ROWS ONLY""".format(interface_id, search, skip, limit))
    result = db.execute(query).fetchall()
    return result

# def fetchBusinessMessagesByInterface(db, search, interfaceId, skip, limit):
#         # 1. Get total count (distinct message IDs)
#         total_count_query = text("""
#             SELECT COUNT(DISTINCT ibm.ID) AS total_records
#             FROM IX_BUSINESS_MESSAGE ibm
#             JOIN IX_BUS_MESSAGE_VALUES imlv 
#                 ON ibm.ID = imlv.BUSINESS_MSG_ID
#             WHERE ibm.INTERFACE_ID = :interfaceId
#             AND LOWER(ibm.ID) LIKE LOWER(:search)
#         """)

#         total_count_result = db.execute(total_count_query, {
#             "interfaceId": interfaceId,
#             "search": f"%{search}%"
#         }).fetchone()

#         total_records = total_count_result.total_records if total_count_result else 0
        

#         # 2. Fetch paginated result
#         base_query = """
#         SELECT 
#             imlv.ID AS label_id,
#             ibm.ID AS buss_msg_id,
#             ibm.CREATED_ON,
#             ibm.UPDATED_ON,
#             ibm.CREATED_BY,
#             ibm.UPDATED_BY,
#             imlv.LANG_ID,
#             imlv.VALUE
#         FROM IX_BUSINESS_MESSAGE ibm
#         JOIN IX_BUS_MESSAGE_VALUES imlv 
#             ON ibm.ID = imlv.BUSINESS_MSG_ID
#         WHERE ibm.INTERFACE_ID = :interfaceId
#     """

#         params = {
#             "interfaceId": interfaceId,
#             "skip": skip,
#             "limit": limit
#         }

#         if search and search.strip():
#             base_query += " AND LOWER(ibm.ID) LIKE LOWER(:search)"
#             params["search"] = f"%{search}%"

#         base_query += " ORDER BY buss_msg_id OFFSET :skip ROWS FETCH NEXT :limit ROWS ONLY"

#         data_query = text(base_query)
#         data_result = db.execute(data_query, params).fetchall()
#         print("Total records",total_records)
#         return data_result,total_records
def fetchBusinessMessagesByInterface(db, search, interfaceId, skip, limit):
    # Fix this:
    search_term = f"%{search or ''}%"

    # Step 1: Count total unique business messages after search
    total_count_query = text("""
        SELECT COUNT(*) AS total_records FROM (
            SELECT DISTINCT ibm.ID
            FROM IX_BUSINESS_MESSAGE ibm
            JOIN IX_BUS_MESSAGE_VALUES imlv ON imlv.BUSINESS_MSG_ID = ibm.ID
            WHERE ibm.INTERFACE_ID = :interfaceId
              AND (
                  LOWER(ibm.ID) LIKE LOWER(:search_term)
                  OR LOWER(imlv.VALUE) LIKE LOWER(:search_term)
              )
        ) AS filtered
    """)
    total_count_result = db.execute(total_count_query, {
        "interfaceId": interfaceId,
        "search_term": search_term
    }).fetchone()
    total_records = total_count_result.total_records if total_count_result else 0

    if total_records == 0:
        return {
            "output": [],
            "errors": [{"code": "0", "msgCode": "Success"}],
            "pageInfo": {
                "totalRecords": "0",
                "currentPageNo":str(int(skip) // int(limit)) ,
                "pageSize": str(limit)
            }
        }

    # Step 2: Get paginated message IDs
    ids_query = text("""
        SELECT DISTINCT ibm.ID
        FROM IX_BUSINESS_MESSAGE ibm
        JOIN IX_BUS_MESSAGE_VALUES imlv ON imlv.BUSINESS_MSG_ID = ibm.ID
        WHERE ibm.INTERFACE_ID = :interfaceId
          AND (
              LOWER(ibm.ID) LIKE LOWER(:search_term)
              OR LOWER(imlv.VALUE) LIKE LOWER(:search_term)
          )
        ORDER BY ibm.ID
        OFFSET :skip ROWS FETCH NEXT :limit ROWS ONLY
    """)
    ids_result = db.execute(ids_query, {
        "interfaceId": interfaceId,
        "search_term": search_term,
        "skip": skip,
        "limit": limit
    }).fetchall()
    message_ids = [row[0] for row in ids_result]

    if not message_ids:
        return {
            "output": [],
            "errors": [{"code": "0", "msgCode": "Success"}],
            "pageInfo": {
                "totalRecords": str(total_records),
                "currentPageNo": str(int(skip) // int(limit)),
                "pageSize": str(limit)
            }
        }

    # Step 3: Fetch full data for paginated IDs
    data_query = text(f"""
        SELECT 
            ibm.ID AS buss_msg_id,
            ibm.CREATED_ON,
            ibm.UPDATED_ON,
            ibm.CREATED_BY,
            ibm.UPDATED_BY,
            imlv.ID AS label_id,
            imlv.LANG_ID,
            imlv.VALUE
        FROM IX_BUSINESS_MESSAGE ibm
        JOIN IX_BUS_MESSAGE_VALUES imlv ON imlv.BUSINESS_MSG_ID = ibm.ID
        WHERE ibm.ID IN ({','.join([':id'+str(i) for i in range(len(message_ids))])})
        ORDER BY ibm.CREATED_ON DESC, ibm.UPDATED_ON DESC, ibm.ID, imlv.LANG_ID
    """)

    # Build parameter dict for dynamic `IN` clause
    id_params = {f"id{i}": val for i, val in enumerate(message_ids)}
    data_result = db.execute(data_query, id_params).fetchall()

    # Step 4: Group results
    grouped = defaultdict(lambda: {
        "id": None,
        "createdOn": None,
        "updatedOn": None,
        "createdBy": None,
        "updatedBy": None,
        "values": []
    })

    for row in data_result:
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
            "totalRecords": str(total_records),
            "currentPageNo": str(int(skip) // int(limit)),
            "pageSize": str(limit)
        }
    }
def fetchUserRoles(db,userId):
    query = text(f"""SELECT DISTINCT NAME FROM (
                SELECT ir.NAME, ir.USER_TYPE FROM IX_USER_ROLE iur JOIN IX_ROLES ir
                                ON iur.ROLE_ID = ir.ID WHERE iur.USER_ID  = '{userId}'
                UNION
                SELECT T3.NAME, T3.[TYPE] [USER_TYPE]  FROM DEPARTMENT_USERS T1
                        JOIN DEPARTMENT_LEVEL_ROLES T2 ON T1.LEVEL_ID = T2.LEVEL_ID
                        JOIN IX_ROLES T3 ON T3.ID = T2.ROLE_ID
                WHERE T1.USER_ID = '{userId}' AND T1.IS_ACTIVE=1 AND T2.IS_ACTIVE=1) T""")
    print(query)
    # query = text("""SELECT DISTINCT rl.NAME  
    #     FROM IX_USER_ROLE ur LEFT OUTER JOIN IX_ROLES rl ON 
    #     ur.ROLE_ID = rl.ID WHERE ur.USER_ID = '{}' """.format(userId))
    result = db.execute(query).mappings().all()
    # return None
    if type(result) == list:
        new_result = []
        for tmp_obj in result:
            tmp_obj = map_snakecase_to_camelcase(tmp_obj)
            new_result.append(tmp_obj)
        return new_result
    else:
        result = map_snakecase_to_camelcase(result)
        return result
    return result

def fetchModuleDetailsByMenu(db, ID, roles):
    if roles:
        query = text("""
            SELECT DISTINCT im.ID, im.NAME, im.MANAGED_BY, im2.ID  as MODULE_ID,
                im2.NAME_EN AS MODULE_NAME_EN, im2.NAME_AR AS MODULE_NAME_AR,im2.IS_SECTION, im2.PARENT_ID, im2.ROUTE_URL, im2.SVG, im2.ICON,
                im2.MODULE_ORDER , if2.ID AS FEATURE_ID, if2.NAME AS FEATURE_NAME, if2.TYPE AS FEATURE_TYPE, ip.ID AS PERMISSION_ID 
            FROM IX_MENU im 
            LEFT OUTER JOIN IX_MODULE im2 ON im.ID = im2.MENU_ID 
            LEFT OUTER JOIN IX_PERMISSION ip ON ip.MODULE_ID = im2.ID 
            LEFT OUTER JOIN IX_FEATURE if2 ON if2.ID = ip.FEATURE_ID 
            LEFT JOIN IX_ROLE_PERMISSION rp ON ip.ID = rp.PERMISSION_ID 
            WHERE im.ID = :menu_id AND rp.ROLE_ID IN :role_ids
            ORDER BY im2.MODULE_ORDER
        """).bindparams(bindparam('role_ids', expanding=True))
    else : 
        query = text("""
            SELECT DISTINCT im.ID, im.NAME, im.MANAGED_BY, im2.ID  as MODULE_ID,
                im2.NAME_EN AS MODULE_NAME_EN, im2.NAME_AR AS MODULE_NAME_AR,im2.IS_SECTION, im2.PARENT_ID, im2.ROUTE_URL, im2.SVG, im2.ICON,
                im2.MODULE_ORDER , if2.ID AS FEATURE_ID, if2.NAME AS FEATURE_NAME, if2.TYPE AS FEATURE_TYPE, ip.ID AS PERMISSION_ID 
            FROM IX_MENU im 
            LEFT OUTER JOIN IX_MODULE im2 ON im.ID = im2.MENU_ID 
            LEFT OUTER JOIN IX_PERMISSION ip ON ip.MODULE_ID = im2.ID 
            LEFT OUTER JOIN IX_FEATURE if2 ON if2.ID = ip.FEATURE_ID 
            LEFT JOIN IX_ROLE_PERMISSION rp ON ip.ID = rp.PERMISSION_ID 
            WHERE im.ID = :menu_id 
            ORDER BY im2.MODULE_ORDER
        """)      
    print(ID, roles, query)
    result = db.execute(query,{"menu_id": ID, "role_ids": roles}).mappings().all()
    print(result)
    # return None
    if type(result) == list:
        new_result = []
        for tmp_obj in result:
            tmp_obj = map_snakecase_to_camelcase(tmp_obj)
            new_result.append(tmp_obj)
        return new_result
    else:
        result = map_snakecase_to_camelcase(result)
        return result
    return result

from sqlalchemy import text

def fetchEmailAndAttachments(db, id):
    query = text("""
        SELECT 
            ietm.ID, 
            ietm.NAME, 
            ietm.DESCRIPTION, 
            ietm.BANNER, 
            ietm.IS_ACTIVE, 
            ietm.CREATED_ON,
            ietm.CREATED_BY,
            ietm.UPDATED_ON, 
            ietm.UPDATED_BY, 
            ieta.ID as EMAIL_TEMPLATE_ATTACHMENT_ID, 
            ieta.PLACE_HOLDER,
            iai.ID as ATTACHMENT_ID,
            iai.REQUEST_ID,
            iai.TYPE,
            iai.FILE_TYPE,
            iai.FILE_NAME,
            iai.ATTACHMENT_TYPE_ID,
            iai.FILEPATH,
            iai.SIZE,
            iai.STATUS,
            iai.CLONE_ID,
            iai.SOURCE_OF_UPLOAD,
            iai.EXPIRY_DATE,
            iai.IS_LINKED,
            iai.CREATED_DATE as ATTACHMENT_CREATED_ON
        FROM IX_EMAIL_TEMPLATE_MASTER ietm 
        LEFT OUTER JOIN IX_EMAIL_TEMPLATE_ATTACHMENT ieta
            ON ietm.ID = ieta.EMAIL_TEMPLATE_ID 
        LEFT OUTER JOIN IX_ATTACHMENT_INFO iai
            ON ieta.ID = iai.ID
        WHERE ietm.ID = :id
    """)
    
    result = db.execute(query, {'id': id}).mappings().all()
    print(type(result) , result)
    if type(result) == list:
        new_result = []
        for tmp_obj in result:
            tmp_obj = map_snakecase_to_camelcase(tmp_obj)
            new_result.append(tmp_obj)
        return new_result
    else:
        result = map_snakecase_to_camelcase(result)
        return result
    


def fetchEmailNotifAndDetails(db, id, interface_id):
    query = text("""SELECT 
                    ien.ID, ien.INTERFACE_ID, ien.EMAIL_TEMP_ID, ien.EMAIL_NAME, ien.DESCRIPTION,
                    ien.UPDATED_BY, ien.UPDATED_ON, ienc.ID, ienc.EMAIL_NOTIFICATION_ID, ienc.LANG_ID, ienc.LANGUAGE,
                    ienc.MESSAGE, ienc.SUBJECT, ier.ID, ier.RECEIVER_TYPE,ier.USER_TYPE, ier.ROLE_ID, 
                    ieu.ID, ieu.RECEIVER_TYPE, ieu.EMAIL_ID

                FROM IX_EMAIL_NOTIFICATIONS ien LEFT OUTER JOIN 
                IX_EMAIL_NOTIFICATIONS_CONTENT ienc
                ON ien.ID = ienc.EMAIL_NOTIFICATION_ID 
                LEFT OUTER JOIN IX_EMAIL_ROLES ier ON ier.EMAIL_NOTIFICATION_ID = ien.ID
                LEFT OUTER JOIN IX_EMAIL_USERS ieu ON ien.ID = ieu.EMAIL_NOTIFICATION_ID

                WHERE ien.ID  = {}""".format(id))
    result = db.execute(query)
    return result


# SPECIFY COLUMNS    
def fetchOperationDetails(db, id):
    query = text("""SELECT 
                    io.ID, io.INTERFACE_ID, io.OPERATION_NAME, io.DESCRIPTION, io.UPDATED_BY, io.UPDATED_ON, io.ENABLE_LOGS,
                    io.IS_ACTIVE, io.IS_PROCESS, io.SEND_ERROR_NOTIFICATION, io.METHOD_TYPE, io.OVERRIDE, ipc.ID, ipc.OPERATION_ID, ipc.START,
                    ipc.INTERMEDIATE, ipc.COMPLETE, ipc.ERROR, illc.ID, illc.OPERATION_ID, illc.LOG_LEVEL_ID, illc.IS_ENABLE 
                FROM IX_OPERATION io LEFT OUTER JOIN IX_PAYLOAD_CONFIG ipc
                ON io.ID = ipc.OPERATION_ID LEFT OUTER JOIN IX_LOG_LEVEL_CONFIG illc ON io.ID  = illc.OPERATION_ID 
                WHERE io.ID = {}""".format(id))
    result = db.execute(query)
    return result


# SPECIFY COLUMNS 
def fetchExceptionNotifViaInterface(db, id, limit, skip, search):
    query = text("""WITH Data AS (
                SELECT 
                    ien.ID, ien.EXCEPTION_ID, ien.EMAIL_NOTIFICATION_ID, ien.PRIORITY,
                    ien.UPDATED_BY, ien.UPDATED_ON, ien2.EMAIL_NAME,
                    io.OPERATION_NAME, io.ID as OPERATION_ID,
                    iem.NAME AS EXCEPTION_MASTER_NAME
                FROM IX_EXCEPTION_NOTIFICATION ien
                LEFT OUTER JOIN IX_OPERATION io ON io.ID = ien.OPERATION_ID
                LEFT OUTER JOIN IX_EXCEPTION_MASTER iem ON iem.ID = ien.EXCEPTION_ID
                LEFT OUTER JOIN IX_EMAIL_NOTIFICATIONS ien2 ON ien2.ID = ien.EMAIL_NOTIFICATION_ID
                WHERE io.INTERFACE_ID = {}
                AND (ien2.EMAIL_NAME LIKE '%{}%'
                    OR iem.NAME LIKE '%{}%'
                    OR io.OPERATION_NAME LIKE '%{}%')
                ),
                TotalCount AS (
                    SELECT COUNT(DISTINCT data.ID) AS total_records FROM Data
                )
                SELECT 
                    (SELECT total_records FROM TotalCount) AS total_records,
                    d.*
                FROM Data d
                ORDER BY d.ID
                OFFSET {} ROWS FETCH NEXT {} ROWS ONLY""".format(id, search, search, search, skip, limit))
    result = db.execute(query)

    return result

# Fet All Attachment masters with attachment names : 

# def getAttachmentWithNames(db):
#     parents = db.query(admin_models.IXAttachmentMaster).all()
#     output = []
#     for parent in parents:
#         parent_dict = {
#             "id": parent.ID,
#             "createdOn": parent.CREATED_ON.strftime("%Y-%m-%d %H:%M:%S") if parent.CREATED_ON else None,
#             "updatedOn": parent.UPDATED_ON.strftime("%Y-%m-%d %H:%M:%S") if parent.UPDATED_ON else None,
#             "createdBy": parent.CREATED_BY,
#             "updatedBy": parent.UPDATED_BY,
#             "status": parent.STATUS,
#             "attachmentNames": [
#                 {
#                     "id": child.ID,
#                     "langId": child.LANG_ID,
#                     "name": child.NAME,
#                     "attachmentMasterId": child.ATT_MASTER_ID
#                 }
#                 for child in parent.IX_ATTACHMENT_NAMES
#             ]
#         }
#         output.append(parent_dict)
#     return output

def getAttachmentWithNames(db, skip: int, limit: int, search_text: str = None):
    parents = db.query(admin_models.IXAttachmentMaster).all()
    filtered_output = []

    for parent in parents:
        # Check if parent ID matches
        parent_id_match = (
            not search_text or search_text.lower() in str(parent.ID).lower()
        )

        if parent_id_match:
            # Include all children if parent ID matched
            filtered_children = [
                {
                    "id": child.ID,
                    "langId": child.LANG_ID,
                    "name": child.NAME,
                    "attMasterId": child.ATT_MASTER_ID
                }
                for child in parent.IX_ATTACHMENT_NAMES
            ]
        else:
            # Otherwise, filter children by name
            filtered_children = [
                {
                    "id": child.ID,
                    "langId": child.LANG_ID,
                    "name": child.NAME,
                    "attMasterId": child.ATT_MASTER_ID
                }
                for child in parent.IX_ATTACHMENT_NAMES
                if search_text and search_text.lower() in (child.NAME or "").lower()
            ]

        # Skip parent if neither parent ID nor child name matches
        if search_text and not parent_id_match and not filtered_children:
            continue

        parent_dict = {
            "id": parent.ID,
            "createdOn": parent.CREATED_ON.strftime("%Y-%m-%d %H:%M:%S") if parent.CREATED_ON else None,
            "updatedOn": parent.UPDATED_ON.strftime("%Y-%m-%d %H:%M:%S") if parent.UPDATED_ON else None,
            "createdBy": parent.CREATED_BY,
            "updatedBy": parent.UPDATED_BY,
            "status": parent.STATUS,
            "attachmentNames": filtered_children
        }

        filtered_output.append(parent_dict)

    total_records = len(filtered_output)
    paginated_output = filtered_output[skip: skip + limit]

    return {
        "output": paginated_output,
        "total_records": total_records
    }




# SPECIFY COLUMNS    
def fetchAttachmentMasterData(db, limit, search, skip):
    query = text("""WITH Data AS (
                SELECT 
                    iam.ID, 
                    iam.CREATED_ON, 
                    iam.CREATED_BY, 
                    iam.UPDATED_BY, 
                    iam.UPDATED_ON, 
                    iam.STATUS,
                    ian.ID AS ATTACHMENT_NAME_ID, 
                    ian.LANG_ID, 
                    ian.NAME, 
                    ian.ATT_MASTER_ID as ATTACHMENT_ID
                FROM IX_ATTACHMENT_MASTER iam
                JOIN IX_ATTACHMENT_NAMES ian 
                    ON iam.ID = ian.ATT_MASTER_ID
                WHERE ian.NAME LIKE '%{}%'
            ),
            TotalCount AS (
                SELECT COUNT(DISTINCT data.ID) AS total_records FROM Data
            )
            SELECT 
                (SELECT total_records FROM TotalCount) AS total_records,
                d.ID,
                d.CREATED_ON,
                d.CREATED_BY,
                d.UPDATED_BY,
                d.UPDATED_ON,
                d.STATUS,
                MAX(CASE WHEN d.LANG_ID = 'AR' THEN d.ATTACHMENT_NAME_ID END) AS ATTACHMENT_NAME_ID_AR,
                MAX(CASE WHEN d.LANG_ID = 'EN' THEN d.ATTACHMENT_NAME_ID END) AS ATTACHMENT_NAME_ID_EN,
                MAX(CASE WHEN d.LANG_ID = 'AR' THEN d.NAME END) AS NAME_AR,
                MAX(CASE WHEN d.LANG_ID = 'EN' THEN d.NAME END) AS NAME_EN
            FROM Data d
            GROUP BY d.ID, d.CREATED_ON, d.CREATED_BY, d.UPDATED_BY, d.UPDATED_ON, d.STATUS
            ORDER BY d.ID
            OFFSET {} ROWS FETCH NEXT {} ROWS ONLY""".format(search, skip, limit))
    # print(query)
    result = db.execute(query).fetchall()
    # return result
    if type(result) == list:
        new_result = []
        for tmp_obj in result:
            tmp_obj = map_snakecase_to_camelcase(tmp_obj)
            new_result.append(tmp_obj)
        return new_result
    else:
        result = map_snakecase_to_camelcase(result)
        return result



# SPECIFY COLUMNS    
def fetchUILabelsOnLanding(db, limit, search, skip, id):

    query = text("""WITH Data AS (
            SELECT 
                il.ID, il.LABEL_ID, il.DESCRIPTION, il.CREATED_ON, il.UPDATED_ON, il.CREATED_BY, il.UPDATED_BY,
                ilv.ID AS LABEL_VALUE_ID, ilv.UI_LABEL_ID, ilv.LANG_ID, ilv.VALUE
            FROM IX_UILABEL il
            JOIN IX_UILABEL_VALUE ilv 
                ON il.ID = ilv.UI_LABEL_ID
            WHERE il.INTERFACE_ID = {}
            AND il.LABEL_ID LIKE '%{}%'
        ),
        TotalCount AS (
            SELECT COUNT(DISTINCT data.ID) AS total_records FROM Data
        )
        SELECT 
            (SELECT COUNT(DISTINCT ID) FROM Data) AS total_records,
            d.ID,
            d.LABEL_ID,
            d.DESCRIPTION,
            d.CREATED_ON,
            d.UPDATED_ON,
            d.CREATED_BY,
            d.UPDATED_BY,
            MAX(CASE WHEN d.LANG_ID = 'EN' THEN d.VALUE END) AS EN,
            MAX(CASE WHEN d.LANG_ID = 'AR' THEN d.VALUE END) AS AR,
            MAX(CASE WHEN d.LANG_ID = 'AR' THEN d.LABEL_VALUE_ID END) AS LABEL_VALUE_ID_AR,
            MAX(CASE WHEN d.LANG_ID = 'EN' THEN d.LABEL_VALUE_ID END) AS LABEL_VALUE_ID_EN
        FROM Data d
        GROUP BY d.ID, d.LABEL_ID, d.UPDATED_ON, d.CREATED_ON, d.DESCRIPTION, d.CREATED_BY, d.UPDATED_BY
            ORDER BY ISNULL(d.UPDATED_ON, d.CREATED_ON) DESC, d.CREATED_ON DESC
        OFFSET {} ROWS FETCH NEXT {} ROWS ONLY;""".format(id, search, skip, limit))
    result = db.execute(query).fetchall()
    print(result)
    return result


def removeEntriesFromEmailAttachment(db, et_id, IDList):
    if(len(IDList) == 1):
        rawQuery = """DELETE FROM IX_EMAIL_TEMPLATE_ATTACHMENT 
                WHERE EMAIL_TEMPLATE_ID = {} AND ID NOT IN ({})""".format(et_id, IDList[0])
    elif(len(IDList) == 0):
        rawQuery = """DELETE FROM IX_EMAIL_TEMPLATE_ATTACHMENT 
                WHERE EMAIL_TEMPLATE_ID = {}""".format(et_id) 
    else:
        rawQuery = """DELETE FROM IX_EMAIL_TEMPLATE_ATTACHMENT 
                WHERE EMAIL_TEMPLATE_ID = {} AND ID NOT IN {}""".format(et_id, tuple(IDList))
    print(rawQuery)
    query = text(rawQuery)
    db.execute(query)
    db.commit()
    return True

def getPayloadFromOprID(db, oprId):
    query = text("""SELECT ipc.ID, ipc.INTERMEDIATE, ipc.COMPLETE, ipc.START, ipc.ERROR, io.SEND_ERROR_NOTIFICATION FROM IX_PAYLOAD_CONFIG ipc 
                JOIN IX_OPERATION io ON io.ID = ipc.OPERATION_ID
                WHERE ipc.OPERATION_ID = {}""".format(oprId))
    result = db.execute(query).fetchall()
    return result

def fetchAuditLogs(db, skip, limit, where):
    query = text(f"""
        WITH RankedLogs AS (
            SELECT
                ALI.ID,
                IM.NAME AS INTERFACE_NAME,
                O.OPERATION_NAME,
                ALI.MESSAGE,
                ALI.START_TIME,
                ALI.END_TIME,
                ALD.TRANSACTION_TIME,
                ALI.TRANSACTION_STATE,
                ALI.SERVER_NODE,
                ROW_NUMBER() OVER (PARTITION BY ALI.ID ORDER BY ALD.TRANSACTION_TIME DESC) AS rn
            FROM IX_AUDIT_LOGS_INFO ALI
            JOIN IX_OPERATION O ON ALI.OPERATION_ID = O.ID
            JOIN IX_INTERFACE_MASTER IM ON IM.ID = O.INTERFACE_ID
            JOIN IX_AUDIT_LOGS_DETAILS ALD ON ALD.AUDIT_LOG_ID = ALI.ID
            WHERE {where}
        )
        SELECT *,
               COUNT(*) OVER() AS TotalCount
        FROM RankedLogs
        WHERE rn = 1
        ORDER BY ID DESC
        OFFSET :skip ROWS FETCH NEXT :limit ROWS ONLY
    """)
     
    print(query)

    result = db.execute(query, {"skip": skip, "limit": max(limit, 1)}).fetchall()
    totalCount = result[0].TotalCount if result else 0
    return result, totalCount


def fetchAuditLogsDetails(db, trans_id):
    query = text(""" SELECT * FROM IX_AUDIT_LOGS IAL JOIN IX_AUDIT_LOGS_PAYLOAD IALP
                ON IAL.ID = IALP.AUDIT_LOG_ID WHERE IAL.TRANSACTION_ID = {}""".format(trans_id))
    result = db.execute(query).fetchall()
    return result


def fetchDropdownDetails(db, skip, limit, id, search):
    query = text("""WITH Data AS (
                    SELECT 
                        idd.ID AS DROPDOWN_DETAILS_ID, 
                        idd.DROPDOWN_MASTER_ID, 
                        idd.DROPDOWN_KEY, 
                        idd.TYPE, 
                        idd.CREATED_ON,
                        idd.STATUS AS DETAIL_STATUS,
                        idv.ID AS DROPDOWN_VALUE_ID, 
                        idv.VALUE, 
                        idv.LANG_ID
                    FROM IX_DROPDOWN_DETAILS idd
                    JOIN IX_DROPDOWN_VALUES idv 
                        ON idv.DROPDOWN_DETAILS_ID = idd.ID
                    WHERE idd.DROPDOWN_MASTER_ID = {} AND idd.DROPDOWN_KEY LIKE '%{}%'
                ),
                TotalCount AS (
                    SELECT COUNT(DISTINCT(DROPDOWN_DETAILS_ID)) AS total_records FROM Data
                )
                SELECT 
                    (SELECT total_records FROM TotalCount) AS total_records,
                    d.DROPDOWN_DETAILS_ID,
                    MAX(CASE WHEN d.LANG_ID = 'AR' THEN d.DROPDOWN_VALUE_ID END) AS DROPDOWN_VALUE_ID_AR,
                    MAX(CASE WHEN d.LANG_ID = 'EN' THEN d.DROPDOWN_VALUE_ID END) AS DROPDOWN_VALUE_ID_EN,
                    MAX(CASE WHEN d.LANG_ID = 'AR' THEN d.VALUE END) AS VALUE_AR,
                    MAX(CASE WHEN d.LANG_ID = 'EN' THEN d.VALUE END) AS VALUE_EN,
                    d.DROPDOWN_KEY,
                    d.TYPE,
                    d.DETAIL_STATUS,
                    d.CREATED_ON
                FROM Data d
                GROUP BY 
                    d.DROPDOWN_DETAILS_ID,
                    d.DROPDOWN_KEY, 
                    d.TYPE, 
                    d.DETAIL_STATUS, 
                    d.CREATED_ON
                ORDER BY d.CREATED_ON DESC, d.DROPDOWN_DETAILS_ID DESC
                OFFSET {} ROWS FETCH NEXT {} ROWS ONLY;""".format(id, search, skip, limit))
    result = db.execute(query).fetchall()
    return result

def getAssignedRoles(db, user_id):
    query = text(f"""SELECT DISTINCT NAME, USER_TYPE FROM (
                SELECT ir.NAME, ir.USER_TYPE FROM IX_USER_ROLE iur JOIN IX_ROLES ir
                                ON iur.ROLE_ID = ir.ID WHERE iur.USER_ID  = '{user_id}'
                UNION
                SELECT T3.NAME, T3.[TYPE] [USER_TYPE]  FROM DEPARTMENT_USERS T1
                        JOIN DEPARTMENT_LEVEL_ROLES T2 ON T1.LEVEL_ID = T2.LEVEL_ID
                        JOIN IX_ROLES T3 ON T3.ID = T2.ROLE_ID
                WHERE T1.USER_ID = '{user_id}' AND T1.IS_ACTIVE=1) T""")
    result = db.execute(query).fetchall()
    return result
 
def getDepartmentsIdsForUser(db,user_id):
    query = text(""" 
        SELECT DISTINCT 
             du.DEPT_ID
        FROM DEPARTMENT_USERS du
        WHERE du.USER_ID = :user_id
        AND du.IS_ACTIVE = 1
    """)
    print(query)
    result = db.execute(query, {"user_id": user_id}).mappings().all()
    if result:
        dep_ids_str = ",".join(
            dict.fromkeys(str(row.DEPT_ID) for row in result)
        )
        print(dep_ids_str)

               
        return dep_ids_str
    else:
        print('No reult ')
        return None

def fetchNotificationLogs(db, skip, limit, where):
    # First, get the total count without pagination
    count_query = text(f"""
    SELECT COUNT(*) 
    FROM IX_NOTIFICATION_LOGS NL
    WHERE {where}
    """)
    count_result = db.execute(count_query).scalar()
    print("Total matching records:", count_result)

    # Then fetch the actual paginated records
    query = text(f"""
        SELECT NL.ID, NL.TYPE, NL.SENDER_ID, NL.SUBJECT, NL.MESSAGE, NL.MESSAGE_AR, NL.CREATED_ON, NL.TO_LIST, NL.CC_LIST, 
            NL.EMAIL_NOTIFICATION_ID, NL.STATUS, NL.PAYLOAD, NL.APPLICANT_ID, NL.ATTACHMENT_ID
        FROM IX_NOTIFICATION_LOGS NL
        WHERE {where}
        ORDER BY NL.CREATED_ON DESC
        OFFSET {skip} ROWS FETCH NEXT {limit} ROWS ONLY
    """)
    result = db.execute(query).fetchall()

    return result, count_result

def getNestedParentRoles(db, role_id,user_type):
    query = text(f"""
        WITH RecursiveParents AS (
        SELECT PARENT_ID FROM IX_ROLE_MAP WHERE CHILD_ID = {role_id}
        
        UNION ALL
        
        SELECT rm.PARENT_ID
        FROM IX_ROLE_MAP rm
        JOIN RecursiveParents rp ON rm.CHILD_ID = rp.PARENT_ID  
        ),
        ExistingChildren AS (
            SELECT CHILD_ID FROM IX_ROLE_MAP WHERE PARENT_ID = {role_id}
        )
        
        SELECT r.ID, r.NAME, r.DESCRIPTION, r.TYPE, r.USER_TYPE
        FROM IX_ROLES r
        WHERE
            r.ID NOT IN (SELECT PARENT_ID FROM RecursiveParents)
            AND r.ID NOT IN (SELECT CHILD_ID FROM ExistingChildren)  
            AND r.ID <> {role_id}  and r.USER_TYPE in ('{user_type}') 

    """)
    result = db.execute(query).mappings().all()
    print(type(result) , result)

    if type(result) == list:
        new_result = []
        for tmp_obj in result:
            tmp_obj = map_snakecase_to_camelcase(tmp_obj)
            new_result.append(tmp_obj)
        return new_result
    else:
        result = map_snakecase_to_camelcase(result)
        return result

def getNestedUserRoles(db, user_id,user_type):
    query = text(f"""

        SELECT ir.ID , ir.NAME 
        FROM IX_ROLES ir 
        WHERE ir.ID not IN 
        (SELECT iur.ROLE_ID  
        FROM IX_USER_ROLE iur 
        WHERE iur.USER_ID = '{user_id}' )

    """)
    result = db.execute(query).mappings().all()

    if type(result) == list:
        new_result = []
        for tmp_obj in result:
            tmp_obj = map_snakecase_to_camelcase(tmp_obj)
            new_result.append(tmp_obj)
        return new_result
    else:
        result = map_snakecase_to_camelcase(result)
        return result
    

def getChildRolesByParent(db, parent_id):
    query = text(f"""
        SELECT *
        FROM IX_ROLES
        WHERE ID IN (
            SELECT CHILD_ID
            FROM IX_ROLE_MAP
            WHERE PARENT_ID = {parent_id}
        )

    """)

    result = db.execute(query).mappings().all()
    print(type(result) , result)
    if type(result) == list:
        new_result = []
        for tmp_obj in result:
            tmp_obj = map_snakecase_to_camelcase(tmp_obj)
            new_result.append(tmp_obj)
        return new_result
    else:
        result = map_snakecase_to_camelcase(result)
        return result


    return result

def nestedModuleList(db, menu_id, role_id):
    query = text("""
            WITH EnabledPermissions AS (
                SELECT rp.PERMISSION_ID FROM IX_ROLE_PERMISSION rp WHERE rp.ROLE_ID = :role_id
            )
            SELECT
                m.ID AS module_id, m.NAME_EN AS module_name_en, m.NAME_AR AS module_name_ar, m.PARENT_ID AS module_parent_id,
                m.IS_SECTION AS module_is_section, m.ROUTE_URL AS module_route_url, m.SVG AS module_svg,
                m.ICON AS module_icon, m.MODULE_ORDER AS module_order,
                f.ID AS feature_id, f.NAME AS feature_name, f.TYPE AS feature_type,
                p.ID AS permission_id,
                CASE WHEN ep.PERMISSION_ID IS NOT NULL THEN 'true' ELSE 'false' END AS is_enabled
            FROM IX_MODULE m
            JOIN IX_PERMISSION p ON m.ID = p.MODULE_ID
            JOIN IX_FEATURE f ON p.FEATURE_ID = f.ID
            LEFT JOIN EnabledPermissions ep ON p.ID = ep.PERMISSION_ID
            WHERE m.MENU_ID = :menu_id
            ORDER BY m.MODULE_ORDER, m.ID;
        """)
    results = db.execute(query, {"menu_id": menu_id, "role_id": role_id}).mappings().all()
    # result = db.execute(query).mappings().all()
    return results


def fetchDropdownDetailsWithValues(db, dropdown_master_id):
    query = text("""
        SELECT 
            idd.ID AS DROPDOWN_DETAILS_ID,
            idd.DROPDOWN_MASTER_ID,
            idd.DROPDOWN_KEY,
            idd.TYPE,
            idd.STATUS AS DETAIL_STATUS,
            idd.CREATED_ON AS DETAIL_CREATED_ON,
            idd.UPDATED_ON AS DETAIL_UPDATED_ON,
            idd.CREATED_BY AS DETAIL_CREATED_BY,
            idd.UPDATED_BY AS DETAIL_UPDATED_BY,
            idv.ID AS DROPDOWN_VALUE_ID,
            idv.VALUE,
            idv.LANG_ID
        FROM IX_DROPDOWN_DETAILS idd
        LEFT JOIN IX_DROPDOWN_VALUES idv 
            ON idd.ID = idv.DROPDOWN_DETAILS_ID
        WHERE idd.DROPDOWN_MASTER_ID = :dropdown_master_id
        ORDER BY idd.ID, idv.LANG_ID
    """)
    result = db.execute(query, {'dropdown_master_id': dropdown_master_id}).mappings().all()
    
    # Convert to list of dictionaries and apply camelCase mapping
    if type(result) == list:
        new_result = []
        for tmp_obj in result:
            # Convert RowMapping to regular dict first
            tmp_dict = dict(tmp_obj)
            # Convert datetime objects to strings
            for key, value in tmp_dict.items():
                if hasattr(value, 'strftime'):  # Check if it's a datetime object
                    tmp_dict[key] = value.strftime("%Y-%m-%d %H:%M:%S")
            tmp_dict = map_snakecase_to_camelcase(tmp_dict)
            new_result.append(tmp_dict)
        return new_result
    else:
        # Handle single result case
        result_dict = dict(result)
        for key, value in result_dict.items():
            if hasattr(value, 'strftime'):  # Check if it's a datetime object
                result_dict[key] = value.strftime("%Y-%m-%d %H:%M:%S")
        result_dict = map_snakecase_to_camelcase(result_dict)
        return result_dict
    
    
def fetchroleslist(db, request, userId):
        query = text("""
                    SELECT DISTINCT
                    name,
                    type,
                    isActive,
                    description,
                    id,
                    userType
                FROM (
                    SELECT 
                        r.NAME AS name,
                        r.TYPE AS type,   
                        r.IS_ACTIVE AS isActive,
                        r.DESCRIPTION AS description,
                        r.ID AS id,
                        r.USER_TYPE AS userType
                    FROM IX_ROLES r
                    JOIN IX_USER_ROLE iur ON r.ID = iur.ROLE_ID
                    WHERE iur.USER_ID = :user_id

                    UNION

                    SELECT 
                        r.NAME AS name,
                        r.TYPE AS type,
                        r.IS_ACTIVE AS isActive,
                        r.DESCRIPTION AS description,
                        r.ID AS id,
                        r.USER_TYPE AS userType
                    FROM IX_ROLES r
                    JOIN DEPARTMENT_LEVEL_ROLES dlr ON r.ID = dlr.ROLE_ID
                    JOIN DEPARTMENT_USERS du ON du.LEVEL_ID = dlr.LEVEL_ID
                    WHERE du.USER_ID = :user_id
                    AND du.IS_ACTIVE = 1
                    AND dlr.IS_ACTIVE = 1
                ) roles
        """)
        
        result = db.execute(query, {"user_id": userId}).mappings().all()
        return result
    
    
def fetchusersbyroleid(db, request,role_id):
        query = text("""
            SELECT DISTINCT USER_ID, SOURCE, FULL_NAME, FULL_NAME_AR,IS_ACTIVE,USER_SOURCE
            FROM (
                SELECT du.USER_ID, iud.SOURCE, iud.FULL_NAME, iud.FULL_NAME_AR,dlr.IS_ACTIVE ,'dept'as USER_SOURCE
                FROM DEPARTMENT_USERS du
                JOIN IX_USER_DETAILS iud ON du.USER_ID = iud.USER_ID
                JOIN DEPARTMENT_LEVEL_ROLES dlr ON du.LEVEL_ID = dlr.LEVEL_ID
                WHERE dlr.ROLE_ID = :role_id and dlr.IS_ACTIVE =1
 
                UNION
 
                SELECT iur.USER_ID, iud2.SOURCE, iud2.FULL_NAME, iud2.FULL_NAME_AR, 1 as IS_ACTIVE,'ixuser' as USER_SOURCE
                FROM IX_USER_ROLE iur
                JOIN IX_USER_DETAILS iud2 ON iur.USER_ID = iud2.USER_ID
                WHERE iur.ROLE_ID = :role_id
            ) all_users
            ORDER BY SOURCE, USER_ID
        """)
        result = db.execute(query, {"role_id": role_id}).fetchall()

        users = []
        for row in result:
            user = {
                "userId": row[0],
                "source": row[1],
                "fullName": row[2],
                "fullNameAr": row[3],
                "user_source":row[5]
            }
            users.append(user)

        return users

def removeUserFromDU(db, userId, roleId):
    query = text("""
        UPDATE DEPARTMENT_USERS 
        SET IS_ACTIVE = 0
        WHERE USER_ID = :user_id 
        AND LEVEL_ID IN (
            SELECT LEVEL_ID FROM DEPARTMENT_LEVEL_ROLES 
            WHERE ROLE_ID = :role_id)
        """)
    result = db.execute(query,{"user_id":userId, "role_id":roleId})
    return {"deleted": True} if result.rowcount > 0 else {"deleted": False}


def removeUserFromIUR(db, userId, roleId):
    query = text("""
        DELETE FROM IX_USER_ROLE 
        WHERE USER_ID = :user_id AND ROLE_ID = :role_id
    """)
    result=db.execute(query, {"user_id":userId, "role_id":roleId})
    return {"deleted": True} if result.rowcount > 0 else {"deleted": False}

def DeptUserData(db, user_id):
    query = text("""
        SELECT 
            dm.NAME_EN AS department_name,
            lm.LEVEL_EN AS level_name,
            lm.ID AS level_id,
            lm.LEVEL_CODE as role_name 
        FROM DEPARTMENT_USERS du
        INNER JOIN DEPARTMENT_MASTER dm ON du.DEPT_ID = dm.ID
        INNER JOIN DEPARTMENT_LEVELS dl ON du.LEVEL_ID = dl.ID
        INNER JOIN LEVELS_MASTER lm ON dl.LEVEL_ID = lm.ID
        WHERE du.USER_ID = :user_id
            AND du.IS_ACTIVE = 1
            AND dl.IS_ASSIGNED =1
        ORDER BY dm.NAME_EN, lm.LEVEL_ORDER
        """)
    
    result = db.execute(query, {"user_id":user_id}).fetchall()
    if not result:
        return {
            "output":[]
        }
    
    result_list = []
    for row in result:
        result_list.append({
            "departmentName": row.department_name,
            "levelNames": row.level_name,
            "levelIds": str(row.level_id),
            "roleNames": row.role_name,
            "userId": user_id
        })
    
    return result_list