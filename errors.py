"""API errors carrying a stable code so the frontend can translate them.

JSON form: {"error": "<English message>", "code": "<code>", "params": {...}}.
The frontend looks up "errors.<code>" in its translations (interpolating
params) and falls back to the English message.
"""

import json


class ApiError(ValueError):
    def __init__(self, code, message, **params):
        super().__init__(message)
        self.code = code
        self.params = params

    def to_json(self):
        return {"error": str(self), "code": self.code, "params": self.params}


def error_response(status, code, message, **params):
    """Flask response tuple for an error."""
    return json.dumps(ApiError(code, message, **params).to_json(), default=str), status
