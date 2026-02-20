import traceback
from fastapi.encoders import jsonable_encoder
from sqlalchemy import func, cast, Integer, or_, and_
from sqlalchemy.sql.sqltypes import String

from utils.general_helpers import map_camelcase_to_snakecase, map_snakecase_to_camelcase
from datetime import datetime

def getCount(db, tableName, payload):
    count = db.query(func.count()).select_from(tableName).filter(payload).scalar()
    return count

def fetchWithPaginationAndSearch(db, tableName, skip, limit, payload, orderbyColumn):
    # order = func.coalesce(orderbyColumn, tableName.CREATED_ON)
    result = db.query(tableName).filter(payload).order_by(orderbyColumn.desc()).limit(limit).offset(skip).all()
    formated_result = []
    for res in result:
        # Convert SQLAlchemy model to dictionary first, then to camelCase
        res_dict = jsonable_encoder(res)
        formated_result.append(map_snakecase_to_camelcase(res_dict))
    return formated_result

def createMultipleEntries(db, payload, model, auto_commit=True):
    # print(payload)
    # payload = map_camelcase_to_snakecase(payload)
    payload = jsonable_encoder(payload)
    obj = []
    for pay in payload:
        pay = map_camelcase_to_snakecase(pay)
        if 'CREATED_BY' in pay and pay.get('CREATED_BY') and (not pay.get('CREATED_ON')):
            pay['CREATED_ON'] = datetime.now()
        if 'IS_ACTIVE' in pay:
            pay['IS_ACTIVE'] = 1


        if isinstance(pay, dict):
            result = model(**pay)
        else:
            result = model(**pay.dict())
        obj.append(result)
    db.add_all(obj)
    if auto_commit:
        db.commit()
        for instance in obj:
            db.refresh(instance)
    
    return {"status": True, "id": 1, "object": {}}

    return True

def createSingleEntry(db, payload, model, auto_commit=True):
    try:
        # print('payload before is',payload)
        payload = map_camelcase_to_snakecase(payload)
        
        # Get valid model columns to filter out invalid fields
        valid_columns = [column.name for column in model.__table__.columns]
        filtered_payload = {k: v for k, v in payload.items() if k in valid_columns}
        
        
        if 'IS_ACTIVE' in filtered_payload:
            filtered_payload['IS_ACTIVE'] = 1
        if 'CREATED_ON' in filtered_payload:
            filtered_payload['CREATED_ON'] = datetime.now()
        if 'CREATED_DATE' in filtered_payload: 
            filtered_payload['CREATED_DATE'] = datetime.now()
        if 'UPDATED_ON' in filtered_payload:
            filtered_payload['UPDATED_ON'] = datetime.now()
        if 'UPDATED_BY' in filtered_payload:
            filtered_payload['UPDATED_BY'] = payload['UPDATED_BY']      
        if isinstance(payload, dict):
            try:
                result = model(**filtered_payload)
            except Exception as model_error:
                raise
        else:
            result = model(**filtered_payload)
            
        try:
            db.add(result)
            db.flush() 
            
            if auto_commit:
                db.commit()
                db.refresh(result)
        except Exception as db_error:
            # print('Database error:', str(db_error))
            if auto_commit:
                db.rollback()
            raise
        
        # Convert SQLAlchemy model to dictionary first, then to camelCase
        result_dict = jsonable_encoder(result)
        result_camelcase = map_snakecase_to_camelcase(result_dict)
        resultid= 'NA'
        if hasattr(result, "ID"):
            resultid = result.ID
        elif hasattr(result, "USER_ID"):
            resultid = result.USER_ID
        return {"status": True, "id": resultid, "object": result_camelcase}
        
    except Exception as e:
        # print('Error in createSingleEntry:', str(e))
        if auto_commit:
            db.rollback()
        raise

def updateSingleEntry(db, tableName, payload, columnName, columnValue, auto_commit=True):
    try:
        payload = map_camelcase_to_snakecase(payload)
        
        
        valid_columns = [column.name for column in tableName.__table__.columns]
        
        filtered_payload = {k: v for k, v in payload.items() if k in valid_columns}
        if 'UPDATED_ON' in filtered_payload:
            filtered_payload['UPDATED_ON'] = datetime.now()
        # print('filtered_payload', columnName, columnValue, filtered_payload)
        check = db.query(tableName).filter(columnName == columnValue).first()
        if not jsonable_encoder(check):
            return False
        else:
           
            db.query(tableName).filter(columnName == columnValue).update(filtered_payload, synchronize_session = False)
            db.flush()

            if(auto_commit):
                db.commit()
                db.refresh(check)
            return True
    except Exception as e:
        # print('Error in updateSingleEntry:', str(e))
        # print('Traceback:', traceback.format_exc())
        if auto_commit:
            db.rollback()
        raise

def bulkUpdate(db, tableName, batch, auto_commit=True):
    try: 
        
        batch = map_camelcase_to_snakecase(batch)
        print("Batch-----------",batch)
        db.bulk_update_mappings(tableName, batch)
        db.flush()
        if(auto_commit):
            db.commit()

            updateIDs = [update['ID'] for update in batch]
            print(updateIDs)
            updated_instances = db.query(tableName).filter(tableName.ID.in_(updateIDs)).all()

            for instance in updated_instances:
                db.refresh(instance)
        
        return True
    except Exception as e:
        print('Error in bulkUpdate:', str(e))
        # print('Traceback:', traceback.format_exc())
        if auto_commit:
            db.rollback()
        raise

def removeEntry(db, tableName, columnName, columnValue, auto_commit=True):
    try:
        check = db.query(tableName).filter(columnName == columnValue)
        filtered_payload={}
        if not check:
            return False
        else:
            check.delete(synchronize_session = False)
            db.flush()
            if(auto_commit):
                db.commit()
            return True
    except Exception as e:
        print('Error in removeEntry:', str(e))
        # print('Traceback:', traceback.format_exc())
        if auto_commit:
            db.rollback()
        raise
    
def fetchWithConditions(db, tableName, operator, payload):
    result = db.query(tableName).filter(payload).all()
    formated_result = []
    # print('result len ', len(result))
    if type(result) == list:
        for res in result:
            # Convert SQLAlchemy model to dictionary first, then to camelCase
            res_dict = jsonable_encoder(res)
            formated_result.append(map_snakecase_to_camelcase(res_dict))
    else:
        res_dict = jsonable_encoder(result)
        formated_result = map_snakecase_to_camelcase(res_dict)
    return formated_result


def fetchAll(db, tableName):
    result = db.query(tableName).all()
    formated_result = []
    for res in result:
        # Convert SQLAlchemy model to dictionary first, then to camelCase
        res_dict = jsonable_encoder(res)
        formated_result.append(map_snakecase_to_camelcase(res_dict))
    return formated_result

def simpleJoin(db, table1, table2, conditions = None):
    result = db.query(table1).join(table2).filter(conditions).all()
    formated_result = []
    for res in result:
        # Convert SQLAlchemy model to dictionary first, then to camelCase
        res_dict = jsonable_encoder(res)
        formated_result.append(map_snakecase_to_camelcase(res_dict))
    return formated_result

def deleteDropdownMapping(db, tableName, columnName, columnValue, columnName1, columnValue1, auto_commit=True):
    try:
        check = db.query(tableName).filter(columnName == columnValue, columnName1 == columnValue1)

        filtered_payload={}
        if not check:
            return False
        else:
            check.delete(synchronize_session = False)
            db.flush()
            if(auto_commit):
                db.commit()
            return True
    except Exception as e:
        print('Error in removeEntry:', str(e))
        # print('Traceback:', traceback.format_exc())
        if auto_commit:
            db.rollback()
        raise

def getMaxNVarCharId(db, tableName, columnName, startString):
    column_obj = getattr(tableName, columnName) if isinstance(columnName, str) else columnName
    stripped_column = func.replace(column_obj, startString, '')

    query = db.query(
        func.max(cast(stripped_column, Integer))
    ).filter(
        column_obj.like(f"{startString}%"),                   # starts with EXT_
        stripped_column.op('NOT LIKE')('%[^0-9]%')            # only digits after EXT_
    )

    max_value = query.scalar()
    next_number = (max_value or 0) + 1
    return next_number

def build_or_filter_ilike(model, filter_dict):
    """
    Given a SQLAlchemy model and a dict of {column_name: value},
    returns an OR filter expression using ilike for string columns and == for others.
    """
    filters = []
    for col, val in filter_dict.items():
        collist=col.split(',')
        tmpfilter=[]
        for colobj in collist:
            colobj = getattr(model, colobj, None)
            if colobj is not None:
                # Check if the column is a string type
                # print( ' ===== ',colobj , col, val)
                if hasattr(colobj, 'type') and isinstance(colobj.type, String):
                    tmpfilter.append(colobj.ilike(f"%{val}%"))
                else:
                    tmpfilter.append(colobj == val)
        if len(tmpfilter)>0:
            filters.append(or_(*tmpfilter))
        else :
            filters.append(tmpfilter[0])

    if not filters:
        return True
    return and_(*filters)


def fetchWithOrder(db, tableName, skip, limit, payload, orderbyColumn1,orderbyColumn2=None):
    
    result = db.query(tableName).filter(payload).order_by(tableName.IS_ACTIVE.desc(),orderbyColumn1.desc()).limit(limit).offset(skip).all()
    formated_result = []
    for res in result:
        # Convert SQLAlchemy model to dictionary first, then to camelCase
        res_dict = jsonable_encoder(res)
        formated_result.append(map_snakecase_to_camelcase(res_dict))
    return formated_result