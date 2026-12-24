class AppError(Exception):
    status_code = 400
    def __init__(self, detail: str):
        self.detail = detail

class NotAuthenticatedError(AppError):
    status_code = 401

class AccessDeniedError(AppError):
    status_code = 403

class NotFoundError(AppError):
    status_code = 404

class ValidationAppError(AppError):
    status_code = 422