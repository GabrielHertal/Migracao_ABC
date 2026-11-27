from __future__ import annotations
import os
from collections.abc import Generator
from contextlib import contextmanager
import firebird.driver
from dotenv import load_dotenv
from firebird.driver import Connection
load_dotenv()

def _required_setting(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"A variável de ambiente {name} não foi configurada. "
        )
    return value

def connect() -> Connection:
    host = _required_setting("DB_HOST")
    port = os.getenv("DB_PORT", "3050")
    database = _required_setting("DB_DATABASE")
    return firebird.driver.connect(
        database=f"{host}/{port}:{database}",
        user=_required_setting("DB_USER"),
        password=_required_setting("DB_PASSWORD"),
        charset=os.getenv("DB_CHARSET", "UTF8"),
    )

@contextmanager
def get_connection() -> Generator[Connection, None, None]:
    """Fornece uma conexão e garante seu fechamento ao fim do bloco.
    Exemplo::
        from database import get_connection
        with get_connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute("SELECT * FROM CLIENTES")
                registros = cursor.fetchall()
            finally:
                cursor.close()
    """
    connection = connect()
    try:
        yield connection
    except Exception:
        print("Executando Rollback")
        connection.rollback()
        raise
    else:
        print("Commitando...")
        connection.commit()
    finally:
        print("Conexão fechada...")
        connection.close()