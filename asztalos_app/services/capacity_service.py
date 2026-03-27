"""Kapacitáskalkulátor service.

Ez az egyetlen fájl, ahol kapacitáslogika él (ARCH3).
Minden becslés- vagy fázisváltozáskor teljes újraszámítás történik.
"""
from datetime import date

from sqlalchemy.orm import joinedload
from sqlalchemy import select

from db.database import get_session
from models.work_order import (
    WorkOrder,
    WORK_STATUS_AKTIV,
    PHASE_ANYAGBESZERZES,
)
from utils.date_utils import calculate_end_date, add_working_days, calculate_working_days


def _get_active_works_with_phases() -> list:
    """Aktív munkák eager-loaded fázisokkal és pótmunka tételekkel, created_at ASC sorrendben."""
    with get_session() as session:
        stmt = (
            select(WorkOrder)
            .options(joinedload(WorkOrder.phases), joinedload(WorkOrder.extra_items))
            .where(WorkOrder.status == WORK_STATUS_AKTIV)
            .order_by(WorkOrder.created_at.asc())
        )
        result = session.execute(stmt)
        return result.scalars().unique().all()


def get_total_remaining_hours() -> float:
    """Összes aktív munka hátralévő órájának összege (fázisok + pótmunkák).

    Returns:
        float — összes hátralévő munkaóra; 0.0 ha nincs aktív munka.
    """
    works = _get_active_works_with_phases()
    total = 0.0
    for wo in works:
        for phase in wo.phases:
            if not phase.is_complete:
                total += phase.remaining_hours or 0.0
        for item in wo.extra_items:
            total += item.hours or 0.0
    return total


def get_capacity_load_info() -> dict:
    """Kapacitás terhelési információ a dashboard-hoz.

    Returns:
        dict:
            - earliest_start_date (date): legkorábbi vállalható dátum
            - total_remaining_hours (float): összes hátralévő óra
            - working_days_remaining (int): hátralévő munkanapok
            - load_level (str): "szabad" / "reszben_telitett" / "teli"
    """
    today = date.today()
    earliest = calculate_earliest_start()
    total_hours = get_total_remaining_hours()
    working_days = calculate_working_days(total_hours)

    if working_days <= 2:
        load_level = "szabad"
    elif working_days <= 10:
        load_level = "reszben_telitett"
    else:
        load_level = "teli"

    return {
        "earliest_start_date": earliest,
        "total_remaining_hours": total_hours,
        "working_days_remaining": working_days,
        "load_level": load_level,
    }


def calculate_earliest_start() -> date:
    """Legkorábbi vállalható kezdési dátum számítása.

    Az összes aktív munka hátralévő óráit összesíti, majd a mai dátumtól
    kiszámolja, mikor fejeződik be az utolsó aktív munka. Ezt követő
    első munkanapot adja vissza (vagyis az első szabad munkanapot).

    Az anyagbeszerzési fázis waiting_days értéke átfolyási idő:
    nem kapacitásfogyasztó, de tolja a határidőt.

    Returns:
        date — legkorábbi dátum, amelytől új munka vállalható.
    """
    today = date.today()
    works = _get_active_works_with_phases()
    if not works:
        return today

    total_hours = 0.0
    total_waiting_days = 0

    for wo in works:
        for phase in wo.phases:
            if not phase.is_complete:
                total_hours += phase.remaining_hours or 0.0
                if phase.phase_name == PHASE_ANYAGBESZERZES:
                    total_waiting_days += phase.waiting_days or 0
        for item in wo.extra_items:
            total_hours += item.hours or 0.0

    if total_hours <= 0 and total_waiting_days <= 0:
        return today

    end_date = calculate_end_date(today, total_hours)
    if total_waiting_days > 0:
        end_date = add_working_days(end_date, total_waiting_days)

    # A legkorábbi vállalható nap = az utolsó aktív munka befejezése + 1 munkanap
    earliest = add_working_days(end_date, 1)
    return earliest


def recalculate_all() -> None:
    """Minden aktív munka planned_completion_date frissítése dominó-számítással.

    A munkákat created_at ASC sorrendben dolgozza fel (régebbi munkák előbb).
    Minden munka befejezési dátumát szekvencionálisan számítja a mai dátumtól,
    figyelembe véve az előtte lévő munkák hátralévő idejét.

    Az anyagbeszerzési fázis waiting_days értéke átfolyási idő:
    nem von le kapacitást, de tolja a munka befejezési dátumát.
    """
    today = date.today()

    with get_session() as session:
        stmt = (
            select(WorkOrder)
            .options(joinedload(WorkOrder.phases), joinedload(WorkOrder.extra_items))
            .where(WorkOrder.status == WORK_STATUS_AKTIV)
            .order_by(WorkOrder.created_at.asc())
        )
        result = session.execute(stmt)
        works = result.scalars().unique().all()

        # Kumulatív óraösszeg az összes előző munka után
        cumulative_hours = 0.0
        cumulative_waiting_days = 0

        for wo in works:
            # A munka nem-befejezett fázisainak összesített adatai
            wo_remaining = 0.0
            wo_waiting_days = 0

            for phase in sorted(wo.phases, key=lambda p: p.sequence):
                if not phase.is_complete:
                    wo_remaining += phase.remaining_hours or 0.0
                    if phase.phase_name == PHASE_ANYAGBESZERZES:
                        wo_waiting_days += phase.waiting_days or 0
            # Pótmunkák óráinak hozzáadása a munka hátralévő idejéhez
            for item in wo.extra_items:
                wo_remaining += item.hours or 0.0

            # Ez a munka a kumulált előző munkák + saját hátralévő idő után fejeződik be
            total_hours_to_this = cumulative_hours + wo_remaining
            end_date = calculate_end_date(today, total_hours_to_this)

            # Waiting days: a kumulált előző + saját waiting days
            total_waiting = cumulative_waiting_days + wo_waiting_days
            if total_waiting > 0:
                end_date = add_working_days(end_date, total_waiting)

            # Frissítjük a munka aktuális (legkésőbbi nem-befejezett) fázisának dátumát
            active_phases = [p for p in wo.phases if not p.is_complete]
            if active_phases:
                last_phase = max(active_phases, key=lambda p: p.sequence)
                last_phase.planned_completion_date = end_date.isoformat()

            cumulative_hours += wo_remaining
            cumulative_waiting_days += wo_waiting_days
