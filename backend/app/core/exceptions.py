class APIError(Exception):
    def __init__(
        self,
        status_code: int,
        error: str,
        message: str,
        field_errors: dict[str, str] | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.error = error
        self.message = message
        self.field_errors = field_errors
