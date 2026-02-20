from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from routes.index import subRouter,subRouter2
from connections.sql_db_connection import Base, get_engine
from fastapi.responses import JSONResponse
from connections.sql_db_connection import getDB
from connections.ldap_connection import ldapConnect
from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
from config import UPLOAD_FOLDER
from connections.redis_connection import redisConnect
from utils.response_formatter import (
    server_error_response, validation_error_response, 
    success_response, error_response
)
# from logger import setup_logging
# import time

origins = [
    "http://localhost:3000",
    "*"
]

Base.metadata.create_all(bind=get_engine())

# logger = setup_logging()

def initializeRouter(_app):
    _app.include_router(subRouter)
    _app.include_router(subRouter2)

def launchApp():
    app = FastAPI()
    initializeRouter(app)
    return app

app = launchApp()

# Global exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with standardized response format"""
    return JSONResponse(
        content=error_response(
            errors=f"HTTP {exc.status_code}: {exc.detail}",
            message=exc.detail,
            status_code=str(exc.status_code)
        ),
        status_code=exc.status_code
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with standardized response format"""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": " -> ".join(str(loc) for loc in error["loc"]),
            "message": error["msg"]
        })
    
    return JSONResponse(
        content=validation_error_response(
            errors=errors,
            message="Validation failed"
        ),
        status_code=422
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle all other exceptions with standardized response format"""
    return JSONResponse(
        content=server_error_response(
            message="Internal server error",
            error_details=str(exc)
        ),
        status_code=500
    )

# @app.middleware("http")
# async def log_requests(request: Request, call_next):
#     start_time = time.time()
#     client_ip = request.client.host
#     method = request.method
#     url = request.url.path

#     try:
#         response = await call_next(request)
#         status_code = response.status_code
#     except Exception as e:
#         process_time = round((time.time() - start_time) * 1000, 2)
#         logger.exception(f"{client_ip} | {method} {url} | Status: 500 | {process_time}ms")
#         raise

#     process_time = round((time.time() - start_time) * 1000, 2)

#     if status_code == 200:
#         logger.info(f"{client_ip} | {method} {url} | Status: {status_code} | {process_time}ms")
#     else:
#         logger.warning(f"{client_ip} | {method} {url} | Status: {status_code} | {process_time}ms")

#     return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE","PATCH"],
    allow_headers=["*"]
)

@app.on_event("startup")
async def startup_event():
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
        print(f"Created folder: {UPLOAD_FOLDER}")
    else:
        print(f"Folder already exists: {UPLOAD_FOLDER}")

@app.get('/healthcheck')
async def healthCheck():
    return JSONResponse(
        content=success_response(
            data={"status": "healthy"},
            message="Success"
        ),
        media_type="application/json"
    )

@app.get('/getDBStatus')
async def databaseCheck(db : Session = Depends(getDB)):
    try:
        db.execute(text("SELECT 1"))
        return JSONResponse(
            content=success_response(
                data={"status": "healthy"},
                message="Success"
            ),
            status_code=200
        )
    except Exception as error:
        print(error)
        return JSONResponse(
            content=error_response(
                errors="Database connection failed",
                message="Database connection error",
                status_code="503"
            ),
            status_code=503
        )
    

@app.get('/getRedisStatus')
async def redisCheck():
    try:
        redisConnect()
        return JSONResponse(
            content=success_response(
                data={"status": "healthy"},
                message="Success"
            ),
            status_code=200
        )
    except Exception as error:
        print(error)
        return JSONResponse(
            content=error_response(
                errors="Redis connection failed",
                message="Redis connection error",
                status_code="503"
            ),
            status_code=503
        )
    
@app.get('/getLdapStatus')
async def ldapCheck():
    try:
        ldapConnect()
        return JSONResponse(
            content=success_response(
                data={"status": "healthy"},
                message="Success"
            ),
            status_code=200
        )
    except Exception as error:
        print(error)
        return JSONResponse(
            content=error_response(
                errors="LDAP connection failed",
                message="LDAP connection error",
                status_code="503"
            ),
            status_code=503
        )

# if __name__ == "__main__":
#     uvicorn.run(app, host="0.0.0.0", port=8000)