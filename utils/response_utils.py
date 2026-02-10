from typing import Any, List

from fastapi.responses import ORJSONResponse


def success_response(
    data: Any | List[Any] = [],
    message: str = "successful transaction",
    status: str = "success",
):
    # Always return data as list
    if not isinstance(data, list):
        data = [data]

    return ORJSONResponse({"data": data, "message": message, "status": status})


def error_response(message: str = "failed transaction", status: str = "error", status_code: int = 200):
    return ORJSONResponse({"data": [], "message": message, "status": status}, status_code=status_code)
