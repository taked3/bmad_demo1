from sqlalchemy import desc

from db.database import get_session
from models.client import Client


def create_client(name: str, contact_info: str) -> tuple[bool, str | None]:
    """Új ügyfél létrehozása. Visszatér: (sikeres, hibaüzenet|None)"""
    if not name or not name.strip():
        return False, "A név megadása kötelező"
    try:
        with get_session() as session:
            client = Client(name=name.strip(), contact_info=contact_info.strip() if contact_info else "")
            session.add(client)
        return True, None
    except Exception as e:
        return False, str(e)


def update_client(client_id: int, name: str, contact_info: str) -> tuple[bool, str | None]:
    """Meglévő ügyfél adatainak frissítése. Visszatér: (sikeres, hibaüzenet|None)"""
    if not name or not name.strip():
        return False, "A név megadása kötelező"
    try:
        with get_session() as session:
            client = session.get(Client, client_id)
            if client is None:
                return False, "Az ügyfél nem található"
            client.name = name.strip()
            client.contact_info = contact_info.strip() if contact_info else ""
        return True, None
    except Exception as e:
        return False, str(e)


def get_all_clients() -> list:
    """Összes ügyfél lekérése, created_at szerint rendezve (legfrissebb elöl)."""
    with get_session() as session:
        clients = session.query(Client).order_by(desc(Client.created_at)).all()
        session.expunge_all()
        return clients


def get_client_by_id(client_id: int):
    """Egyetlen ügyfél lekérése id alapján. None ha nem létezik."""
    with get_session() as session:
        client = session.get(Client, client_id)
        if client:
            session.expunge(client)
        return client
