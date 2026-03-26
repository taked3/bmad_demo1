from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from db.database import Base


class WorkPhase(Base):
    __tablename__ = "work_phase"

    id = Column(Integer, primary_key=True, autoincrement=True)
    work_order_id = Column(Integer, ForeignKey("work_order.id"), nullable=False)
    phase_name = Column(String(50), nullable=False)
    sequence = Column(Integer, nullable=False)  # 0=felmérés … 4=kiszállítás
    estimated_hours = Column(Float, default=0.0)   # ÓRA egységben
    remaining_hours = Column(Float, default=0.0)   # ÓRA egységben
    actual_hours = Column(Float, default=0.0)      # ÓRA egységben
    planned_completion_date = Column(String(20), nullable=True)  # ISO 8601
    waiting_days = Column(Integer, default=0)  # Csak anyagbeszerzési fázishoz
    is_complete = Column(Boolean, default=False)

    work_order = relationship("WorkOrder", back_populates="phases")
