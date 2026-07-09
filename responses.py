from pydantic import BaseModel
from fastapi import Request
from fastapi.responses import JSONResponse
from datetime import datetime

class BoardingSlotResponse(BaseModel):
    id: int
    slot_number: str
    room_size: str
    price_per_day: float
    status: str

def standard_response(request: Request, status_code: int, message: str, data: any = None, error: str= None):
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "error": error,
            "data": data,
            "path": request.url.path,
            "timestamp": datetime.now().isoformat()
        }
    )