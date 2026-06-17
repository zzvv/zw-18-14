import os, uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from app.core.database import get_db
from app.models.models import Vehicle, VehicleAttachment
from app.schemas.schemas import VehicleOut, VehicleCreate, VehicleAttachmentOut
from app.routers.auth import get_current_user, require_role

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf", ".bmp", ".webp"}
MAX_FILE_SIZE = 10 * 1024 * 1024

router = APIRouter()

@router.get("", response_model=List[VehicleOut])
def list_vehicles(status: Optional[str] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(Vehicle).options(joinedload(Vehicle.attachments)).filter(Vehicle.is_active == True)
    if status: q = q.filter(Vehicle.status == status)
    return q.all()

@router.post("", response_model=VehicleOut)
def create_vehicle(data: VehicleCreate, db: Session = Depends(get_db), _: Vehicle = require_role("admin", "dispatcher")):
    if db.query(Vehicle).filter(Vehicle.plate_no == data.plate_no).first():
        raise HTTPException(status_code=400, detail="车牌号已存在")
    v = Vehicle(**data.dict()); db.add(v); db.commit(); db.refresh(v)
    v = db.query(Vehicle).options(joinedload(Vehicle.attachments)).filter(Vehicle.id == v.id).first()
    return v

@router.get("/{vid}", response_model=VehicleOut)
def get_vehicle(vid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    v = db.query(Vehicle).options(joinedload(Vehicle.attachments)).filter(Vehicle.id == vid, Vehicle.is_active == True).first()
    if not v: raise HTTPException(status_code=404, detail="车辆不存在")
    return v

@router.put("/{vid}", response_model=VehicleOut)
def update_vehicle(vid: int, data: VehicleCreate, db: Session = Depends(get_db), _: Vehicle = require_role("admin", "dispatcher")):
    v = db.query(Vehicle).filter(Vehicle.id == vid).first()
    if not v: raise HTTPException(status_code=404, detail="车辆不存在")
    for k, val in data.dict().items(): setattr(v, k, val)
    db.commit()
    v = db.query(Vehicle).options(joinedload(Vehicle.attachments)).filter(Vehicle.id == vid).first()
    return v

@router.delete("/{vid}")
def delete_vehicle(vid: int, db: Session = Depends(get_db), _: Vehicle = require_role("admin")):
    v = db.query(Vehicle).filter(Vehicle.id == vid).first()
    if not v: raise HTTPException(status_code=404, detail="车辆不存在")
    v.is_active = False; db.commit()
    return {"message": "车辆已禁用"}

@router.post("/{vid}/attachments", response_model=VehicleAttachmentOut)
async def upload_attachment(vid: int, file_type: str, file: UploadFile = File(...), db: Session = Depends(get_db), _: Vehicle = require_role("admin", "dispatcher")):
    v = db.query(Vehicle).filter(Vehicle.id == vid).first()
    if not v:
        raise HTTPException(status_code=404, detail="车辆不存在")
    if file_type not in ("inspection_cert", "insurance_policy"):
        raise HTTPException(status_code=400, detail="附件类型无效，仅支持 inspection_cert 或 insurance_policy")
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式 {ext}，仅支持 jpg/jpeg/png/pdf/bmp/webp")
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="文件大小超过 10MB 限制")
    stored_name = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(UPLOAD_DIR, stored_name)
    with open(file_path, "wb") as f:
        f.write(content)
    existing = db.query(VehicleAttachment).filter(VehicleAttachment.vehicle_id == vid, VehicleAttachment.file_type == file_type).first()
    if existing:
        old_path = os.path.join(UPLOAD_DIR, existing.stored_name)
        if os.path.exists(old_path):
            os.remove(old_path)
        existing.original_name = file.filename or stored_name
        existing.stored_name = stored_name
        existing.file_path = file_path
        existing.file_size = len(content)
        db.commit()
        db.refresh(existing)
        return existing
    att = VehicleAttachment(
        vehicle_id=vid,
        file_type=file_type,
        original_name=file.filename or stored_name,
        stored_name=stored_name,
        file_path=file_path,
        file_size=len(content),
    )
    db.add(att)
    db.commit()
    db.refresh(att)
    return att

@router.get("/{vid}/attachments", response_model=List[VehicleAttachmentOut])
def list_attachments(vid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    v = db.query(Vehicle).filter(Vehicle.id == vid).first()
    if not v:
        raise HTTPException(status_code=404, detail="车辆不存在")
    return db.query(VehicleAttachment).filter(VehicleAttachment.vehicle_id == vid).all()

@router.delete("/{vid}/attachments/{att_id}")
def delete_attachment(vid: int, att_id: int, db: Session = Depends(get_db), _: Vehicle = require_role("admin", "dispatcher")):
    att = db.query(VehicleAttachment).filter(VehicleAttachment.id == att_id, VehicleAttachment.vehicle_id == vid).first()
    if not att:
        raise HTTPException(status_code=404, detail="附件不存在")
    old_path = os.path.join(UPLOAD_DIR, att.stored_name)
    if os.path.exists(old_path):
        os.remove(old_path)
    db.delete(att)
    db.commit()
    return {"message": "附件已删除"}
