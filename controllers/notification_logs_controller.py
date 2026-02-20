from sqlalchemy import null
from managers import raw_queries, queries
from models import admin_models
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from services.formatters import formatNotificationLog

def fetchAllNotificationLogs(db, request, res, skip, limit, search, status, start_datetime, end_datetime):
    try:
        generateWhere = ["NL.MESSAGE LIKE '%{}%' OR NL.MESSAGE_AR LIKE '%{}%'".format(search, search)]
        generateWhere.append("NL.STATUS LIKE '%{}%'".format(status))
        if(start_datetime and end_datetime):
            generateWhere.append("(NL.CREATED_ON >= '{}' AND NL.CREATED_ON <= '{}')".format(start_datetime, end_datetime))
        print(generateWhere)
        result,count = raw_queries.fetchNotificationLogs(db, skip, limit, " AND ".join(generateWhere))
        output = formatNotificationLog(result)
        return JSONResponse(content={"output" : list(output), "errors":[{"status": "Success", "code": "0", "detail": "null"}], 
                "pageInfo" : {"currentPageNo" : (skip//limit), "pageSize" : limit,"totalRecords" : count},
                "message" : "Notification Logs fetched successfully"}, media_type="application/json", status_code=200)

    except Exception as error:
        return JSONResponse(content={"output" : None, "message" : "Something went wrong - {}".format(error)}, media_type="application/json", status_code=500)
    