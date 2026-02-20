from ldap3 import Connection, ALL, Server
from config import LDAP_SERVER_URL
from fastapi.exceptions import HTTPException

def ldapConnect():
    try:
        ADMIN_BASE_DN = "uid=admin,ou=system"
        server = Server(LDAP_SERVER_URL, get_info=ALL)
        conn = Connection(server, user=ADMIN_BASE_DN, password="secret", auto_bind=True, authentication="SIMPLE")
        if conn.bound:
            return conn
        else:
            raise HTTPException(status_code=503, detail="LDAP Service Unavailable")
    except Exception as error:
        return HTTPException(status_code=503, detail="Something went wrong - {}".format(error))


            
        
    
