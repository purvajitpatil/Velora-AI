from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from typing import Any, Dict


class AppException(HTTPException):
    def __init__(self, status_code: int, detail: str, code: str = "error"):
        super().__init__(status_code=status_code, detail=detail)
        self.code = code


class NotFoundException(AppException):
    def __init__(self, resource: str, resource_id: str):
        super().__init__(status_code=404, detail=f"{resource} with id '{resource_id}' not found", code="not_found")


class UnauthorizedException(AppException):
    def __init__(self, message: str = "Not authenticated"):
        super().__init__(status_code=401, detail=message, code="unauthorized")


class ForbiddenException(AppException):
    def __init__(self, message: str = "Not enough permissions"):
        super().__init__(status_code=403, detail=message, code="forbidden")


class ConflictException(AppException):
    def __init__(self, message: str):
        super().__init__(status_code=409, detail=message, code="conflict")


class ValidationException(AppException):
    def __init__(self, message: str):
        super().__init__(status_code=422, detail=message, code="validation_error")


def structured_error_response(status_code: int, detail: str, code: str = "error") -> Dict[str, Any]:
    return {"error": {"code": code, "message": detail}}


async def global_exception_handler(request: Request, exc: Exception):
    if isinstance(exc, AppException):
        return JSONResponse(
            status_code=exc.status_code,
            content=structured_error_response(exc.status_code, exc.detail, exc.code),
        )
    return JSONResponse(
        status_code=500,
        content=structured_error_response(500, "Internal server error", "internal_error"),
    )
