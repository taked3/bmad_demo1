"""Árajánlat service — Story 4.2.

Az árajánlat adatait a WorkOrder modell quote_* mezőiben tároljuk.
Nincs külön Quote tábla — egy munkához egy aktív árajánlat tartozik.
"""
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from db.database import get_session
from models.work_order import WorkOrder


def create_quote(
    work_order_id: int,
    material_cost: float,
    labor_cost: float,
    deadline_str: str,
) -> tuple[bool, str | None]:
    """Árajánlat adatainak mentése a WorkOrder rekordjába.

    Args:
        work_order_id: A munka azonosítója.
        material_cost: Anyagköltség Ft-ban (>= 0).
        labor_cost: Munkadíj Ft-ban (>= 0).
        deadline_str: Vállalt határidő, ISO 8601 formátum (pl. "2026-04-15").

    Returns:
        (True, None) siker esetén; (False, hibaüzenet) hiba esetén.
    """
    if material_cost is None or material_cost < 0:
        return False, "Az anyagköltség nem lehet negatív"
    if labor_cost is None or labor_cost < 0:
        return False, "A munkadíj nem lehet negatív"
    if not deadline_str or not deadline_str.strip():
        return False, "A vállalt határidő megadása kötelező"
    try:
        with get_session() as session:
            wo = session.get(WorkOrder, work_order_id)
            if wo is None:
                return False, "A munka nem található"
            wo.quote_material_cost = float(material_cost)
            wo.quote_labor_cost = float(labor_cost)
            wo.quote_deadline = deadline_str.strip()
            wo.quote_generated_at = datetime.now(timezone.utc)
    except Exception as e:
        return False, str(e)
    return True, None


def get_quote(work_order_id: int) -> dict | None:
    """Munka árajánlat adatainak lekérése.

    Returns:
        dict az összes quote mezővel, vagy None ha nincs mentett árajánlat.
        Kulcsok: material_cost, labor_cost, deadline, generated_at,
                 client_name, client_contact, description
    """
    try:
        with get_session() as session:
            stmt = (
                select(WorkOrder)
                .options(joinedload(WorkOrder.client))
                .where(WorkOrder.id == work_order_id)
            )
            result = session.execute(stmt)
            wo = result.scalars().first()
            if wo is None:
                return None
            if wo.quote_generated_at is None:
                return None
            return {
                "material_cost": wo.quote_material_cost or 0.0,
                "labor_cost": wo.quote_labor_cost or 0.0,
                "deadline": wo.quote_deadline or "",
                "generated_at": wo.quote_generated_at,
                "client_name": wo.client.name if wo.client else "",
                "client_contact": wo.client.contact_info if wo.client else "",
                "description": wo.description,
            }
    except Exception:
        return None
