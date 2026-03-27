from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from db.database import get_session
from models.client import Client
from models.extra_work_item import ExtraWorkItem
from models.work_order import (
    PHASE_FELMERES,
    PHASE_ORDER,
    WORK_STATUS_AKTIV,
    WORK_STATUS_FELFUGGESZTETT,
    WORK_STATUS_LEZART,
    WORK_STATUS_LEMONDOTT,
    WorkOrder,
)
from models.work_phase import WorkPhase
from services.capacity_service import recalculate_all


def create_work_order(
    client_id: int,
    description: str,
    phase_hours: dict[str, float] | None = None,
) -> tuple[bool, str | None]:
    """Új munka létrehozása adott ügyfélhez, mind az 5 fázis WorkPhase rekorddal.

    Args:
        client_id: Az ügyfél azonosítója.
        description: A munka leírása (kötelező, nem üres).
        phase_hours: Opcionális dict — kulcsok: fázis nevek (PHASE_ORDER), értékek: tervezett
            munkaórák. Ha megadva, a fázisok estimated_hours és remaining_hours értékeit
            beállítja. Ha None vagy üres, 0.0 default értékekkel hoz létre minden fázist.

    Returns:
        (True, None) siker esetén; (False, hibaüzenet) hiba esetén.
    """
    if not description or not description.strip():
        return False, "A leírás megadása kötelező"
    try:
        with get_session() as session:
            client = session.get(Client, client_id)
            if client is None:
                return False, "Az ügyfél nem található"
            wo = WorkOrder(
                client_id=client_id,
                description=description.strip(),
                status=WORK_STATUS_AKTIV,
                current_phase=PHASE_FELMERES,
            )
            session.add(wo)
            session.flush()  # wo.id lekérése commit előtt
            for seq, phase_name in enumerate(PHASE_ORDER):
                hours = float((phase_hours or {}).get(phase_name, 0.0))
                hours = max(0.0, hours)  # negatív óra nem megengedett
                phase = WorkPhase(
                    work_order_id=wo.id,
                    phase_name=phase_name,
                    sequence=seq,
                    estimated_hours=hours,
                    remaining_hours=hours,  # remaining = estimated indulásnál
                    actual_hours=0.0,
                    waiting_days=0,
                    is_complete=False,
                )
                session.add(phase)
    except Exception as e:
        return False, str(e)
    try:
        recalculate_all()
    except Exception:
        pass
    return True, None


def get_work_orders_by_client(client_id: int) -> list[WorkOrder]:
    """Adott ügyfél összes munkájának lekérése, created_at DESC sorrendben.

    Returns:
        WorkOrder objektumok listája (üres lista ha nincs találat).
    """
    try:
        with get_session() as session:
            orders = (
                session.query(WorkOrder)
                .filter(WorkOrder.client_id == client_id)
                .order_by(WorkOrder.created_at.desc())
                .all()
            )
            return orders
    except Exception:
        return []


def get_work_order_by_id(work_order_id: int) -> WorkOrder | None:
    """Egyetlen munka lekérése id alapján; eager-loadolja a client, phases és extra_items relationship-eket.

    Returns:
        WorkOrder object vagy None ha nem található.
    """
    try:
        with get_session() as session:
            stmt = (
                select(WorkOrder)
                .options(
                    joinedload(WorkOrder.client),
                    joinedload(WorkOrder.phases),
                    joinedload(WorkOrder.extra_items),
                )
                .where(WorkOrder.id == work_order_id)
            )
            result = session.execute(stmt)
            return result.scalars().first()
    except Exception:
        return None


def advance_phase(work_order_id: int) -> tuple[bool, str | None]:
    """Munka fázisának előreléptetése (felmérés → tervezés → ... → kiszállítás).

    Csak aktív státuszú munkán működik; utolsó fázisnál hibát ad vissza.
    Beállítja az aktuális WorkPhase.is_complete = True értéket.

    Returns:
        (True, None) siker esetén; (False, hibaüzenet) hiba esetén.
    """
    try:
        with get_session() as session:
            wo = session.get(WorkOrder, work_order_id)
            if wo is None:
                return False, "A munka nem található"
            if wo.status != WORK_STATUS_AKTIV:
                return False, "A munka nem aktív"
            current_idx = PHASE_ORDER.index(wo.current_phase)
            if current_idx >= len(PHASE_ORDER) - 1:
                return False, "Már az utolsó fázisban van"
            current_phase_obj = next(
                (p for p in wo.phases if p.phase_name == wo.current_phase), None
            )
            if current_phase_obj:
                current_phase_obj.is_complete = True
            wo.current_phase = PHASE_ORDER[current_idx + 1]
    except Exception as e:
        return False, str(e)
    try:
        recalculate_all()
    except Exception:
        pass
    return True, None


def revert_phase(work_order_id: int) -> tuple[bool, str | None]:
    """Munka fázisának visszaléptetése az előző fázisba.

    Csak aktív státuszú munkán működik; első fázisnál hibát ad vissza.
    Visszaállítja az aktuális WorkPhase.is_complete = False értéket.

    Returns:
        (True, None) siker esetén; (False, hibaüzenet) hiba esetén.
    """
    try:
        with get_session() as session:
            wo = session.get(WorkOrder, work_order_id)
            if wo is None:
                return False, "A munka nem található"
            if wo.status != WORK_STATUS_AKTIV:
                return False, "A munka nem aktív"
            current_idx = PHASE_ORDER.index(wo.current_phase)
            if current_idx <= 0:
                return False, "Már az első fázisban van"
            current_phase_obj = next(
                (p for p in wo.phases if p.phase_name == wo.current_phase), None
            )
            if current_phase_obj:
                current_phase_obj.is_complete = False
            wo.current_phase = PHASE_ORDER[current_idx - 1]
    except Exception as e:
        return False, str(e)
    try:
        recalculate_all()
    except Exception:
        pass
    return True, None


def suspend_work_order(work_order_id: int) -> tuple[bool, str | None]:
    """Munka felfüggesztése: aktív → felfüggesztett.

    Returns:
        (True, None) siker esetén; (False, hibaüzenet) hiba esetén.
    """
    try:
        with get_session() as session:
            wo = session.get(WorkOrder, work_order_id)
            if wo is None:
                return False, "A munka nem található"
            if wo.status != WORK_STATUS_AKTIV:
                return False, "A munka nem aktív"
            wo.status = WORK_STATUS_FELFUGGESZTETT
    except Exception as e:
        return False, str(e)
    try:
        recalculate_all()
    except Exception:
        pass
    return True, None


def close_work_order(work_order_id: int) -> tuple[bool, str | None]:
    """Munka lezárása: aktív vagy felfüggesztett → lezárt; closed_at beállítása.

    Returns:
        (True, None) siker esetén; (False, hibaüzenet) hiba esetén.
    """
    try:
        with get_session() as session:
            wo = session.get(WorkOrder, work_order_id)
            if wo is None:
                return False, "A munka nem található"
            if wo.status not in (WORK_STATUS_AKTIV, WORK_STATUS_FELFUGGESZTETT):
                return False, "A munka nem aktív vagy felfüggesztett"
            wo.status = WORK_STATUS_LEZART
            wo.closed_at = datetime.now(timezone.utc)
    except Exception as e:
        return False, str(e)
    try:
        recalculate_all()
    except Exception:
        pass
    return True, None


def cancel_work_order(work_order_id: int) -> tuple[bool, str | None]:
    """Munka lemondása: aktív vagy felfüggesztett → lemondott.

    Returns:
        (True, None) siker esetén; (False, hibaüzenet) hiba esetén.
    """
    try:
        with get_session() as session:
            wo = session.get(WorkOrder, work_order_id)
            if wo is None:
                return False, "A munka nem található"
            if wo.status not in (WORK_STATUS_AKTIV, WORK_STATUS_FELFUGGESZTETT):
                return False, "A munka nem aktív vagy felfüggesztett"
            wo.status = WORK_STATUS_LEMONDOTT
    except Exception as e:
        return False, str(e)
    try:
        recalculate_all()
    except Exception:
        pass
    return True, None


def reactivate_work_order(work_order_id: int) -> tuple[bool, str | None]:
    """Felfüggesztett munka visszaaktivál: felfüggesztett → aktív.

    Returns:
        (True, None) siker esetén; (False, hibaüzenet) hiba esetén.
    """
    try:
        with get_session() as session:
            wo = session.get(WorkOrder, work_order_id)
            if wo is None:
                return False, "A munka nem található"
            if wo.status != WORK_STATUS_FELFUGGESZTETT:
                return False, "A munka nem felfüggesztett"
            wo.status = WORK_STATUS_AKTIV
    except Exception as e:
        return False, str(e)
    try:
        recalculate_all()
    except Exception:
        pass
    return True, None


def get_active_orders() -> list[WorkOrder]:
    """Összes aktív és felfüggesztett munka lekérése, created_at DESC sorrendben.

    Eager-loadolja a client relationship-et (elkerüli az N+1 query-t).

    Returns:
        WorkOrder objektumok listája (üres lista ha nincs találat).
    """
    try:
        with get_session() as session:
            stmt = (
                select(WorkOrder)
                .options(joinedload(WorkOrder.client), joinedload(WorkOrder.phases))
                .where(WorkOrder.status.in_([WORK_STATUS_AKTIV, WORK_STATUS_FELFUGGESZTETT]))
                .order_by(WorkOrder.created_at.desc())
            )
            result = session.execute(stmt)
            return result.scalars().unique().all()
    except Exception:
        return []


def get_closed_orders() -> list[WorkOrder]:
    """Összes lezárt és lemondott munka lekérése, closed_at/created_at DESC sorrendben.

    Eager-loadolja a client relationship-et (elkerüli az N+1 query-t).

    Returns:
        WorkOrder objektumok listája (üres lista ha nincs találat).
    """
    try:
        with get_session() as session:
            from sqlalchemy import nullslast
            stmt = (
                select(WorkOrder)
                .options(joinedload(WorkOrder.client), joinedload(WorkOrder.phases))
                .where(WorkOrder.status.in_([WORK_STATUS_LEZART, WORK_STATUS_LEMONDOTT]))
                .order_by(
                    nullslast(WorkOrder.closed_at.desc()),
                    WorkOrder.created_at.desc(),
                )
            )
            result = session.execute(stmt)
            return result.scalars().unique().all()
    except Exception:
        return []


def add_extra_work_item(
    work_order_id: int, description: str, hours: float
) -> tuple[bool, str | None]:
    """Pótmunka tétel hozzáadása meglévő aktív munkához.

    A tételt elmenti az extra_work_item táblába, majd dominófrissítést indít
    (recalculate_all), hogy az összes aktív munka tervezett határideje frissüljön.

    Args:
        work_order_id: A munka azonosítója.
        description: Pótmunka leírása (kötelező, nem üres).
        hours: Becsült munkaidő órában (float, kötelező >0).

    Returns:
        (True, None) siker esetén; (False, hibaüzenet) hiba esetén.
    """
    if not description or not description.strip():
        return False, "A leírás megadása kötelező"
    if hours is None or hours <= 0:
        return False, "Az időnek pozitív számnak kell lennie"
    try:
        with get_session() as session:
            wo = session.get(WorkOrder, work_order_id)
            if wo is None:
                return False, "A munka nem található"
            if wo.status != WORK_STATUS_AKTIV:
                return False, "A munka nem aktív"
            item = ExtraWorkItem(
                work_order_id=work_order_id,
                description=description.strip(),
                hours=float(hours),
            )
            session.add(item)
    except Exception as e:
        return False, str(e)
    try:
        recalculate_all()
    except Exception:
        pass
    return True, None
