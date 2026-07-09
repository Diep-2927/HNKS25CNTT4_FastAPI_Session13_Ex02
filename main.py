from fastapi import FastAPI, Depends, Request
from fastapi.exceptions import RequestValidationError, HTTPException
from sqlalchemy.orm import Session

from database import get_db, engine, Base
from schemas import BoardingSlotCreate, BoardingSlotUpdate
from responses import standard_response, BoardingSlotResponse
from services import BoardingSlotService

app = FastAPI()

Base.metadata.create_all(bind=engine)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return standard_response(
        request=request, 
        status_code=400, 
        message="Dữ liệu đầu vào không hợp lệ", 
        error="Bad Request", 
        data=exc.errors()
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    error_mapping = {
        400: "Bad Request",
        404: "Not Found",
        500: "Internal Server Error"
    }
    return standard_response(
        request=request,
        status_code=exc.status_code,
        message=exc.detail,
        error=error_mapping.get(exc.status_code, "Error"),
        data=None
    )

@app.post("/boarding-slots")
def create_boarding_slot(slot: BoardingSlotCreate, request: Request, db: Session = Depends(get_db)):
    new_slot = BoardingSlotService.create(db, slot)
    data_resp = BoardingSlotResponse.model_validate(new_slot).model_dump()
    return standard_response(request, 201, "Thêm khoang lưu trú thành công", data=data_resp)


@app.get("/boarding-slots")
def get_all_boarding_slots(request: Request, db: Session = Depends(get_db)):
    slots = BoardingSlotService.get_all(db)
    data_resp = [BoardingSlotResponse.model_validate(s).model_dump() for s in slots]
    return standard_response(request, 200, "Lấy danh sách thành công", data=data_resp)


@app.get("/boarding-slots/{slot_id}")
def get_boarding_slot(slot_id: int, request: Request, db: Session = Depends(get_db)):
    slot = BoardingSlotService.get_by_id(db, slot_id)
    if not slot:
        raise HTTPException(status_code=404, detail="Không tìm thấy khoang lưu trú")
        
    data_resp = BoardingSlotResponse.model_validate(slot).model_dump()
    return standard_response(request, 200, "Lấy thông tin thành công", data=data_resp)


@app.put("/boarding-slots/{slot_id}")
def update_boarding_slot(slot_id: int, slot_update: BoardingSlotUpdate, request: Request, db: Session = Depends(get_db)):
    updated_slot = BoardingSlotService.update(db, slot_id, slot_update)
    data_resp = BoardingSlotResponse.model_validate(updated_slot).model_dump()
    return standard_response(request, 200, "Cập nhật thành công", data=data_resp)


@app.delete("/boarding-slots/{slot_id}")
def delete_boarding_slot(slot_id: int, request: Request, db: Session = Depends(get_db)):
    BoardingSlotService.delete(db, slot_id)
    return standard_response(request, 200, "Xóa khoang lưu trú thành công", data=None)