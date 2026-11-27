from Migration import get_data_pg
from datetime import datetime

def main():
    print(f"Iniciando em {datetime.now()}")
    get_data_pg.Buscar_dados()

    print(f"Finalizando em {datetime.now()}")

if __name__ == "__main__":
    main()