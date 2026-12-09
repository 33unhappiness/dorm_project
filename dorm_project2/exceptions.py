class DormitoryError(Exception):
    pass

class InvalidCredentialsError(DormitoryError):
    pass

class ValidationError(DormitoryError):
    def __init__(self, errors: list[str]):
        self.errors = errors
        super().__init__("; ".join(errors))