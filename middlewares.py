from fastapi import Request, HTTPException
from connections.ldap_connection import ldapConnect
from managers.ldap_manager import fetchCreds

async def checkUser(req:Request):
    request_body = await req.json()
    if ("name" not in request_body.keys()):
        raise HTTPException(status_code=401, detail="Auth failed")
    else:
        next


async def checkUserLdap(req : Request):
    request_body = await req.json()
    if ("username" not in request_body.keys()):
        raise HTTPException(status_code=401, detail="Auth failed")
    else:
        instance = ldapConnect()
        if instance:
            response = fetchCreds(instance, request_body['username'], request_body['password'])
            next
        else:
            raise HTTPException(status_code=401, detail="Auth failed")