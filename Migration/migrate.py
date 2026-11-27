from context.database_fb import get_connection 
import time
from datetime import datetime
from Utils.json_manager import carregar_json 
import os




def migrar_dados():
    print(f"Iniciando a migração de dados em {datetime.now()}")
    with get_connection() as connection:
        cursor = connection.cursor()
        try:
            dados = carregar_json(os.getenv("CAMINHO_JSON"))
            for dado in dados:
                raise NotImplementedError("A lógica de migração ainda não foi implementada.")
        finally:
            cursor.close()