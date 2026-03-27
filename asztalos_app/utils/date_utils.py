from datetime import date, timedelta
from math import ceil

DAILY_HOURS = 6  # Napi munkaóra konstans


def get_next_workday(d: date) -> date:
    """Ha d hétvégére esik, a következő hétfőt adja vissza; egyébként d-t.

    Returns:
        date — első munkanap d-től (beleértve d-t is, ha az munkanap).
    """
    while d.weekday() >= 5:  # 5=szombat, 6=vasárnap
        d += timedelta(days=1)
    return d


def calculate_end_date(start_date: date, hours: float) -> date:
    """Befejezési dátum kiszámítása adott kezdő dátumtól és óraszámtól.

    Napi 6 munkaórával számol, hétfő–péntek munkanapokkal (hétvégéket kihagyja).

    Args:
        start_date: Kezdő dátum (a számítás erre a munkanapra indul).
        hours: Elvégzendő munkaórák száma (float, óra egységben).

    Returns:
        date — a befejezési dátum (az a munkanap, amelyen az összes óra elfér).
    """
    if hours <= 0:
        return start_date
    days_needed = ceil(hours / DAILY_HOURS)
    current = get_next_workday(start_date)
    days_counted = 1
    while days_counted < days_needed:
        current += timedelta(days=1)
        current = get_next_workday(current)
        days_counted += 1
    return current


def calculate_working_days(hours: float) -> int:
    """Munkaórák átváltása szükséges munkanapok számába (felfelé kerekítve).

    Args:
        hours: Munkaórák száma (float, óra egységben).

    Returns:
        int — szükséges munkanapok száma (0 ha hours <= 0).
    """
    if hours <= 0:
        return 0
    return ceil(hours / DAILY_HOURS)


def add_working_days(start_date: date, days: int) -> date:
    """Adott számú munkanapot ad hozzá egy dátumhoz (hétvégéket átugorja).

    Args:
        start_date: Kiindulási dátum.
        days: Hozzáadandó munkanapok száma.

    Returns:
        date — a start_date utáni `days` munkanapot.
    """
    if days <= 0:
        return start_date
    current = start_date
    for _ in range(days):
        current += timedelta(days=1)
        current = get_next_workday(current)
    return current
