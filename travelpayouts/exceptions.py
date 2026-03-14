import json


class ApiError(Exception):
    """Represents an exception returned by the remote API."""
    def __init__(self, message, status_code=None, payload=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.payload = payload

    def __str__(self):
        if isinstance(self.message, str):
            message = self.message
        else:
            message = json.dumps(self.message)

        if self.status_code is None:
            return message

        return '{}: {}'.format(self.status_code, message)
