from flask import jsonify
from . import exceptions

# 1. מיפוי השגיאות לקודי HTTP
# (Mapping Exceptions to HTTP Status Codes)
EXCEPTION_STATUS_MAP = {
    # 404 - Not Found
    exceptions.ResourceNotFoundException: 404,
    exceptions.NotFoundErrorException: 404,
    exceptions.UserIsNotExistException: 404,
    exceptions.MemberNotFoundException: 404,
    exceptions.SubscriptionNotExistException: 404,

    # 400 - Bad Request
    exceptions.BusinessRuleException: 400,
    exceptions.ClassIsFullException: 400,
    exceptions.SubscriptionAlreadyExistException: 400,
    exceptions.IncorrectPhoneNumberException: 400,
    exceptions.DuplicateErrorException: 400,
    exceptions.UserAlreadyExistsException: 400,

    # 401 - Unauthorized
    exceptions.IncorrectPasswordException: 401,
    exceptions.IncorrectEmailException: 401,

    # 403 - Forbidden
    exceptions.UserAccessDeniedException: 403,

    # 500 - Internal Server Error
    exceptions.DatabaseErrorException: 500,
}

def register_exception_handlers(app):
    """
    פונקציה שמקבלת את אפליקציית ה-Flask
    ורושמת אליה את כל הטיפולים בשגיאות.
    """

    # פונקציה פנימית שתייצר לנו את ה-Handler לכל שגיאה
    def create_handler(status_code):
        def handler(error):
            # Flask מצפה שנחזיר (Response, Status Code)
            return jsonify({
                "error": True,
                "type": type(error).__name__,
                "message": getattr(error, "message", str(error))
            }), status_code
        return handler

    # לולאה שעוברת על המיפוי ורושמת את השגיאות ל-Flask
    for exc_class, status_code in EXCEPTION_STATUS_MAP.items():
        app.register_error_handler(exc_class, create_handler(status_code))

    # טיפול ברירת מחדל לשגיאות שלא תפסנו (אופציונלי)
    @app.errorhandler(500)
    def internal_server_error(e):
        return jsonify({
            "error": True,
            "type": "InternalServerError",
            "message": "An unexpected error occurred"
        }), 500