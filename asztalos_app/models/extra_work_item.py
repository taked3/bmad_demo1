from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from db.database import Base


class ExtraWorkItem(Base):
    __tablename__ = "extra_work_item"

    id = Column(Integer, primary_key=True, autoincrement=True)
    work_order_id = Column(Integer, ForeignKey("work_order.id"), nullable=False)
    description = Column(String(500), nullable=False)
    hours = Column(Float, nullable=False)  # ÓRA egységben
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    work_order = relationship("WorkOrder", back_populates="extra_items")
