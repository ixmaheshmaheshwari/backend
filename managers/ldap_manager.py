from config import SEARCH_BASE
from fastapi.exceptions import HTTPException
import base64
import hashlib
from fastapi.responses import JSONResponse
from managers import queries, raw_queries
from models import admin_models
import json
from fastapi.encoders import jsonable_encoder
from utils.auth_decode import generate_jwt

def verify_ssha_password(plain_password: str, stored_password: bytes) -> bool:
    stored_password = stored_password.decode("utf-8")
    if stored_password.startswith("{SSHA256}"):
        decoded = base64.b64decode(stored_password[len("{SSHA256}"):])
        hash_bytes = decoded[:32]  # SHA-256 hash is 32 bytes
        salt = decoded[32:]
        test_hash = hashlib.sha256(plain_password.encode() + salt).digest()
        return test_hash == hash_bytes
    elif stored_password.startswith("{SSHA}"):
        decoded = base64.b64decode(stored_password[len("{SSHA}"):])
        hash_bytes = decoded[:20]  # SHA-1 hash is 20 bytes
        salt = decoded[20:]
        test_hash = hashlib.sha1(plain_password.encode() + salt).digest()
        return test_hash == hash_bytes
    else:
        return False

def authenticate_ldap_user(ldapClient, username: str, password: str):
    search_filter = "(uid={})".format(username)
    attributes = ["uid", "cn", "sn", "userPassword"]
    ldapClient.search(SEARCH_BASE, "(objectClass=*)", attributes=["*"])
    resp = ldapClient.search(SEARCH_BASE, search_filter, attributes = attributes)
    if not ldapClient.entries:
        raise HTTPException(detail="Invalid Credentials", status_code=401)
    stored_pass = ldapClient.entries[0]["userPassword"].value
    if not verify_ssha_password(password, stored_pass):
            raise HTTPException(status_code=401, detail="Invalid Credentials")
    ldapClient.unbind()
    return True


def fetchCreds(conn, db, payload):
    try:
        #remove this after testing
        tokenPayload = {
                "user_id" : 'ixadmin' ,
                "user_name" : 'ixadmin',
                "roles" : 'admin'
            }
        # search_filter = "(uid={})".format(payload['USER_NAME'])
        # resp = conn.search(SEARCH_BASE, search_filter, attributes = ["uid", "userPassword"])
        # if not conn.entries:
        #     raise HTTPException(detail="Invalid Credentials", status_code=401)
        # stored_pass = conn.entries[0]["userPassword"].value
        # if not verify_ssha_password(payload['PASSWORD'], stored_pass):
        #         raise HTTPException(status_code=401, detail="Invalid Credentials")
        # conn.unbind()
        # check = queries.fetchWithConditions(db, admin_models.IXUserDetails, "None", (admin_models.IXUserDetails.USER_NAME == payload['USER_NAME']))
        # checkUser = jsonable_encoder(check)
        # if(len(checkUser)):
        #     assignedRoles = raw_queries.getAssignedRoles(db, checkUser[0]['USER_ID'])
        #     # JWT LOGIC
        #     keys = ["ID", "NAME", "USER_TYPE", "DESCRIPTION"]
        #     jsonResult = [dict(zip(keys, row)) for row in assignedRoles]
        #     roles = [role['NAME'] for role in jsonResult]
        #     tokenPayload = {
        #         "user_id" : checkUser[0]['USER_ID'],
        #         "user_name" : checkUser[0]['USER_NAME'],
        #         "roles" : ",".join(roles)
        #     }
        token = generate_jwt(tokenPayload)
        return JSONResponse(content={"message" : "Login Successful", "token" : token}, status_code=200, media_type="application/json")
        # else:
        #     return JSONResponse(content={"message" : "You're not onboarded yet"}, status_code=400, media_type="application/json")
    except Exception as error:
        return JSONResponse(content={"message" : "Login Unsuccessful - {}".format(error)}, status_code=401, media_type="application/json")
    
def getAllUsers(conn, search):
     search_filter = "(uid=*)"
     if search and search!="":
         search_filter = f"(uid=*{search}*)"
     resp = conn.search(SEARCH_BASE, search_filter, attributes = ["uid",'cn','sn','mail',"givenName","mobile"])
     if not conn.entries:
        return []
     else:
        # uids = [{"userId",entry['attributes']['uid'][0],"firstName":entry['attributes']['givenName'][0]} for entry in conn.response if 'attributes' in entry and 'uid' in entry['attributes']]uids=[]
        uids = []
        for entry in conn.response :
            if 'attributes' in entry and 'uid' in entry['attributes']:
                attributes = entry['attributes']
                print(attributes)
                tmpobj={"userId":attributes["uid"][0], "firstName":attributes["givenName"][0],"lastName":attributes["sn"][0],"fullName":attributes["cn"][0],"emailId":attributes["mail"][0],"contactNumber":attributes["mobile"][0]}
                uids.append(tmpobj)
        conn.unbind()
        return uids
     
def getParticularUser(conn, uid):
     search_filter = "(uid={})".format(uid)
     resp = conn.search(SEARCH_BASE, search_filter, attributes = ["uid",'cn','sn','mail',"givenName","mobile"])
     if not conn.entries:
        return HTTPException(status_code=404, detail="User not found")
     else:
        uids = []
        for entry in conn.response :
            if 'attributes' in entry and 'uid' in entry['attributes']:
                attributes = entry['attributes']
                print(attributes)
                tmpobj={"userId":attributes["uid"][0], "firstName":attributes["givenName"][0],"lastName":attributes["sn"][0],"fullName":attributes["cn"][0],"emailId":attributes["mail"][0],"contactNumber":attributes["mobile"][0]}
                uids.append(tmpobj)

        if len(uids)>0:
            uids = uids[0]
        conn.unbind()
        return json.loads(json.dumps(uids))

    