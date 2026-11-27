from collections.abc import Generator
from contextlib import contextmanager
import os 

import psycopg 

from dotenv import load_dotenv
load_dotenv()

def connect() -> psycopg.Connection:
    """Estabelece uma conexão com o banco de dados PostgreSQL usando pyodbc."""
    try:
        return psycopg.connect(f"dbname={os.getenv('DB_DATABASE_PG')} user={os.getenv('DB_USER_PG')} password={os.getenv('DB_PASSWORD_PG')}")
    except psycopg.Error as e:
        print("Erro ao conectar ao banco de dados PostgreSQL:", e)
        raise

@contextmanager
def get_connection() -> Generator[psycopg.Connection, None, None]:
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