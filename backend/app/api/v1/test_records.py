from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import IntegrationTestRecord
from app.schemas.test_record import TestRecordCreate, TestRecordResponse

router = APIRouter(prefix="/test-records", tags=["Integration test"])


@router.post("", response_model=TestRecordResponse, status_code=201)
def create_record(data: TestRecordCreate, db: Session = Depends(get_db)):
    record = IntegrationTestRecord(message=data.message)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("", response_model=list[TestRecordResponse])
def list_records(db: Session = Depends(get_db)):
    query = select(IntegrationTestRecord).order_by(IntegrationTestRecord.id.desc()).limit(10)
    return db.scalars(query).all()