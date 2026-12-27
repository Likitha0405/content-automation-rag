from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import RecordMixin


class IntegrationTestRecord(RecordMixin, Base):
    __tablename__ = "integration_test_records"

    message: Mapped[str] = mapped_column(String(200))