from Migration import get_data_pg, migrate
from datetime import datetime

def main():
    date_ini = datetime.now()
    print(f"Iniciando em {datetime.now()}")
    get_data_pg.Buscar_dados()
    migrate.migrar_dados()
    migrate.migrar_autorizados()
    print(f"Finalizando em {datetime.now()}")
    date_fim = datetime.now()
    tempo_execucao = date_fim - date_ini
    print(f"Tempo de execução: {tempo_execucao}") #Não sei se tem um jeito mais certo de fazer isso, mas assim da pra ter uma noção.

if __name__ == "__main__":
    main()