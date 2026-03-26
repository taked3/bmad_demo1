from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from db.database import Base

# Státusz konstansok
WORK_STATUS_AKTIV = "aktív"
WORK_STATUS_FELFUGGESZTETT = "felfüggesztett"
WORK_STATUS_LEZART = "lezárt"
WORK_STATUS_LEMONDOTT = "lemondott"

# Fázis konstansok
PHASE_FELMERES = "felmérés"
PHASE_TERVEZES = "tervezés"
PHASE_ANYAGBESZERZES = "anyagbeszerzés"
PHASE_GYARTAS = "gyártás"
PHASE_KISZALLITAS = "kiszállítás"
PHASE_ORDER = [
    PHASE_FELMERES,
    PHASE_TERVEZES,
    PHASE_ANYAGBESZERZES,
    PHASE_GYARTAS,
    PHASE_KISZALLITAS,
]


class WorkOrder(Base):
    __tablename__ = "work_order"

    id = Column(Integer, primary_key=True, autoincrement=True)
    client_id = Column(Integer, ForeignKey("client.id"), nullable=False)
    description = Column(String(1000), nullable=False)
    status = Column(String(50), default=WORK_STATUS_AKTIV)
    current_phase = Column(String(50), default=PHASE_FELMERES)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    closed_at = Column(DateTime, nullable=True)
    quote_material_cost = Column(Float, nullable=True)
    quote_labor_cost = Column(Float, nullable=True)
    quote_deadline = Column(String(20), nullable=True)  # ISO 8601, pl. "2026-04-15"
    quote_generated_at = Column(DateTime, nullable=True)

    client = relationship("Client", back_populates="work_orders")
    phases = relationship(
        "WorkPhase", back_populates="work_order", cascade="all, delete-orphan"
    )
    extra_items = relationship(
        "ExtraWorkItem", back_populates="work_order", cascade="all, delete-orphan"
    )
