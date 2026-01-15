

class AppBaseException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

# --- General ---
class ResourceNotFoundException(AppBaseException):
    pass

class NotFoundErrorException(AppBaseException):
    pass

class DuplicateErrorException(AppBaseException):
    pass

class BusinessRuleException(AppBaseException):
    pass

class DatabaseErrorException(AppBaseException): # תוקן מ-Erorr
    pass

# --- Auth & Users ---
class IncorrectPasswordException(AppBaseException):
    pass

class IncorrectEmailException(AppBaseException):
    pass

class UserAccessDeniedException(AppBaseException):
    pass

class UserIsNotExistException(AppBaseException):
    pass

class UserAlreadyExistsException(AppBaseException):
    pass

class MemberNotFoundException(AppBaseException):
    pass

class IncorrectPhoneNumberException(AppBaseException):
    pass

# --- Gym Logic ---
class ClassIsFullException(AppBaseException):
    pass

class SubscriptionAlreadyExistException(AppBaseException):
    pass

class SubscriptionNotExistException(AppBaseException):
    pass


class DatabaseErorrException:
    pass