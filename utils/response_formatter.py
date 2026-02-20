from typing import Any, List, Dict, Optional, Union
from datetime import datetime
import json

class ResponseFormatter:
    """
    Standardized response formatter for Taqa Backend APIs
    """
    
    @staticmethod
    def success(
        data: Any = None,
        message: str = "Success",
        total_records: int = 0,
        current_page: int = 0,
        page_size: int = 10
    ) -> Dict[str, Any]:
        """
        Format successful response
        
        Args:
            data: Response data
            message: Success message
            total_records: Total number of records
            current_page: Current page number
            page_size: Items per page
        """
        response = {
            "output": data if data is not None else [],
            "errors": [
                {
                    "status": message,
                    "code": 0,
                    "detail": None
                }
            ],
            "pageInfo": {
                "totalRecords": str(total_records),
                "currentPageNo": str(current_page),
                "pageSize": str(page_size)
            }
        }
        
        return response
    
    @staticmethod
    def error(
        errors: Union[str, List[str], Dict],
        message: str = "Error occurred",
        data: Any = None,
        status_code: str = "-1"
    ) -> Dict[str, Any]:
        """
        Format error response
        
        Args:
            errors: Error details (string, list of strings, or dict)
            message: Error message
            data: Additional data (if any)
            status_code: Error code
        """
        # Convert errors to list format
        if isinstance(errors, str):
            error_list = [{"status": message, "code": -1, "detail": errors}]
        elif isinstance(errors, list):
            error_list = [{"status": message, "code": -1, "detail": error} for error in errors]
        elif isinstance(errors, dict):
            error_list = [{"status": message, "code": -1, "detail": errors}]
        else:
            error_list = [{"status": message, "code": -1, "detail": str(errors)}]
        
        response = {
            "output": data if data is not None else [],
            "errors": error_list,
            "pageInfo": {}
        }
        
        return response
    
    @staticmethod
    def paginated(
        data: List[Any],
        total_count: int,
        page: int,
        page_size: int,
        message: str = "Success"
    ) -> Dict[str, Any]:
        """
        Format paginated response
        
        Args:
            data: List of data items
            total_count: Total number of items
            page: Current page number
            page_size: Items per page
            message: Success message
        """
        return ResponseFormatter.success(
            data=data,
            message=message,
            total_records=total_count,
            current_page=page,
            page_size=page_size
        )
    
    @staticmethod
    def list_response(
        data: List[Any],
        message: str = "Success"
    ) -> Dict[str, Any]:
        """
        Format list response
        
        Args:
            data: List of data items
            message: Success message
        """
        return ResponseFormatter.success(
            data=data,
            message=message,
            total_records=len(data) if data else 0
        )
    
    @staticmethod
    def single_item(
        data: Any,
        message: str = "Success"
    ) -> Dict[str, Any]:
        """
        Format single item response
        
        Args:
            data: Single data item
            message: Success message
        """
        return ResponseFormatter.success(
            data=[data] if data is not None else [],
            message=message,
            total_records=1 if data is not None else 0
        )
    
    @staticmethod
    def created(
        data: Any,
        message: str = None,
        entity_name: str = "Resource"
    ) -> Dict[str, Any]:
        """
        Format created response
        
        Args:
            data: Created resource data
            message: Success message
            entity_name: Name of the resource
        """
        if message is None:
            message = f"{entity_name} created successfully"
        return ResponseFormatter.success(
            data=[data] if data is not None else [],
            message=message,
            total_records=1 if data is not None else 0
        )
    
    @staticmethod
    def updated(
        data: Any,
        message: str = None,
        entity_name: str = "Resource"
    ) -> Dict[str, Any]:
        """
        Format updated response
        
        Args:
            data: Updated resource data
            message: Success message
            entity_name: Name of the resource
        """
        if message is None:
            message = f"{entity_name} updated successfully"
        return ResponseFormatter.success(
            data=[data] if data is not None else [],
            message=message,
            total_records=1 if data is not None else 0
        )
    
    @staticmethod
    def deleted(
        message: str = None,
        entity_name: str = "Resource"
    ) -> Dict[str, Any]:
        """
        Format deleted response
        
        Args:
            message: Success message
            entity_name: Name of the resource
        """
        if message is None:
            message = f"{entity_name} deleted successfully"
        return ResponseFormatter.success(
            data=[],
            message=message,
            total_records=0
        )
    
    @staticmethod
    def validation_error(
        errors: List[Dict],
        message: str = "Validation failed"
    ) -> Dict[str, Any]:
        """
        Format validation error response
        
        Args:
            errors: List of validation errors
            message: Error message
        """
        return ResponseFormatter.error(
            errors=errors,
            message=message
        )
    
    @staticmethod
    def not_found(
        message: str = None,
        resource_type: str = "Resource"
    ) -> Dict[str, Any]:
        """
        Format not found response
        
        Args:
            message: Error message
            resource_type: Type of resource not found
        """
        if message is None:
            message = f"{resource_type} not found"
        return ResponseFormatter.success(
            data=[],
            # message=f"{resource_type} not found",
            message=message
        )
    
    @staticmethod
    def unauthorized(
        message: str = "Unauthorized access"
    ) -> Dict[str, Any]:
        """
        Format unauthorized response
        
        Args:
            message: Error message
        """
        return ResponseFormatter.error(
            errors="Unauthorized",
            message=message
        )
    
    @staticmethod
    def forbidden(
        message: str = "Access forbidden"
    ) -> Dict[str, Any]:
        """
        Format forbidden response
        
        Args:
            message: Error message
        """
        return ResponseFormatter.error(
            errors="Forbidden",
            message=message
        )
    
    @staticmethod
    def server_error(
        message: str = "Internal server error",
        error_details: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Format server error response
        
        Args:
            message: Error message
            error_details: Detailed error information
        """
        return ResponseFormatter.error(
            errors=error_details or message,
            message=message
        )

# Convenience functions for quick access
def success_response(data=None, message="Success", **kwargs):
    return ResponseFormatter.success(data=data, message=message, **kwargs)

def error_response(errors, message="Error occurred", **kwargs):
    return ResponseFormatter.error(errors=errors, message=message, **kwargs)

def paginated_response(data, total_count, page, page_size, **kwargs):
    return ResponseFormatter.paginated(data=data, total_count=total_count, page=page, page_size=page_size, **kwargs)

def list_response(data, **kwargs):
    return ResponseFormatter.list_response(data=data, **kwargs)

def single_item_response(data, **kwargs):
    return ResponseFormatter.single_item(data=data, **kwargs)

def created_response(data, message=None, entity_name="Resource", **kwargs):
    return ResponseFormatter.created(data=data, message=message, entity_name=entity_name, **kwargs)

def updated_response(data, message=None, entity_name="Resource", **kwargs):
    return ResponseFormatter.updated(data=data, message=message, entity_name=entity_name, **kwargs)

def deleted_response(message=None, entity_name="Resource", **kwargs):
    return ResponseFormatter.deleted(message=message, entity_name=entity_name, **kwargs)

def validation_error_response(errors, **kwargs):
    return ResponseFormatter.validation_error(errors=errors, **kwargs)

def not_found_response(message=None, resource_type="Resource", **kwargs):
    return ResponseFormatter.not_found(message=f" {resource_type} not found", resource_type=resource_type, **kwargs)

def unauthorized_response(**kwargs):
    return ResponseFormatter.unauthorized(**kwargs)

def forbidden_response(**kwargs):
    return ResponseFormatter.forbidden(**kwargs)

def server_error_response(**kwargs):
    return ResponseFormatter.server_error(**kwargs) 