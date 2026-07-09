from sqlalchemy.orm import Session
from models import BoardingSlot
from schemas import BoardingSlotCreate, BoardingSlotUpdate
from fastapi import HTTPException

class BoardingSlotService:
    def get_all(db: Session):
        return db.query(BoardingSlot).all()
    
    def get_by_id(db: Session, id: int):
        return db.query(BoardingSlot).filter(BoardingSlot.id == id).first()
    
    def create(db: Session, data: BoardingSlotCreate):
        check = db.query(BoardingSlot).filter(BoardingSlot.slot_number == data.slot_number).first()
        if check:
            raise HTTPException(status_code=400, detail="Slot number already exists")
        
        try:
            new_slot = BoardingSlot(**data.model_dump())
            db.add(new_slot)
            db.commit()
            db.refresh(new_slot)
            return new_slot
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=f"Lỗi hệ thống khi lưu dữ liệu: {str(e)}")
        
    def update(db: Session, id: int, slot_update: BoardingSlotUpdate):
        check = db.query(BoardingSlot).filter(BoardingSlot.id == id).first()
        if not check:
            raise HTTPException(status_code=404, detail="Không tìm thấy khoang lưu trú để cập nhật")

        if slot_update.slot_number and slot_update.slot_number != check.slot_number:
            dup_check = db.query(BoardingSlot).filter(BoardingSlot.slot_number == slot_update.slot_number).first()
            if dup_check:
                raise HTTPException(status_code=400, detail="Slot number already exists")

        try:
            update_data = slot_update.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                setattr(check, key, value)
                
            db.commit()
            db.refresh(check)
            return check
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=f"Lỗi hệ thống khi cập nhật: {str(e)}")

    @staticmethod
    def delete(db: Session, slot_id: int):
        check = db.query(BoardingSlot).filter(BoardingSlot.id == slot_id).first()
        if not check:
            raise HTTPException(status_code=404, detail="Không tìm thấy khoang lưu trú để xóa")

        try:
            db.delete(check)
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=f"Lỗi hệ thống khi xóa: {str(e)}")