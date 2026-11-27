from context.database_pg import get_connection
import time 
from datetime import datetime
from Utils.json_manager import salvar_json
from Utils.functions import somente_numeros, normalize_date,normalizar_cpf
from pathlib import Path
import os

def tratar_dados(dados):
    return {
        "codigo": somente_numeros(dados.get("codigo")),
        "grupo": dados.get("grupo"),
        "nome": dados.get("nome"),
        "endereco": dados.get("endereco"),
        "bairro": dados.get("bairro"),
        "cep": somente_numeros(dados.get("cep")),
        "fone": somente_numeros(dados.get("fone")),
        "datacad": normalize_date(dados.get("datacad")),
        "email": dados.get("email"),
        "cpf_cnpj": normalizar_cpf(dados.get("cpf_cnpj")),
        "inscricaoest": somente_numeros(dados.get("inscricaoest")), #Possivelmente seja o RG, mas não tenho certeza
        "fone2": somente_numeros(dados.get("fone2")),
        "complemento_end": dados.get("complemento_end"),
        "numero_end": dados.get("numero_end"),
        "status": dados.get("status"),
        "codigo_pais_dream": somente_numeros(dados.get("codigo_pais_dream")), #Sempre 27, por que é o Brasil na base DREAM
        "fone_tipo": dados.get("fone_tipo"),
        "fone2_tipo": dados.get("fone2_tipo"),
        "email2": dados.get("email2")
    }

def buscar_dados():
    """Busca dados do banco de dados PostgreSQL e retorna como uma lista de dicionários."""
    arquivo = Path(os.getenv("CAMINHO_JSON"))
    if arquivo.exists():
        print(f"Arquivo {arquivo} já existe. Removendo o arquivo antigo.")
        arquivo.unlink()  
        time.sleep(1)
    with get_connection() as connection:
        cursor = connection.cursor()
        try:
            cursor.execute("""select clientes.codigo
                                   , clientes.grupo --Não sei, mas pode ser útil
                                   , clientes.nome
                                   , clientes.endereco
                                   , clientes.bairro
                                   , clientes.cep
                                   , clientes.fone
                                   , clientes.datacad
                                   , (case clientes.email
                                        when '' then null
                                        else clientes.email
                                      end) as email
                                   , clientes.cpf_cnpj
                                   , clientes.inscricaoest --acredito que seja o RG na realidade
                                   , clientes.fone2
                                   , (case clientes.complemento
                                         when '' then null
                                         else clientes.complemento
                                      end) as complemento_end
                                   , (case clientes.numero
                                         when '' then null
                                         else clientes.numero
                                      end) as numero_end
                                   , clientes.status
                                   , 27 as codigo_pais_dream
                                   , clientes.fone_tipo
                                   , clientes.fone2_tipo
                                   , (case clientes.email2
                                         when '' then null
                                        else clientes.email2
                                      end) as email2
                                from clientes
                               where clientes.codigo in (select dados_spc.cliente
                                                           from dados_spc)
                               order by clientes.codigo;""")  
            colunas = [desc[0] for desc in cursor.description]
            registros = cursor.fetchall()
            registros_dict = [dict(zip(colunas, registro)) for registro in registros]
            dados = [tratar_dados(registro) for registro in registros_dict]
            salvar_json(arquivo, dados)
        finally:
            cursor.close()
            
def Buscar_dados():
    print(f"Iniciando a busca de dados em {datetime.now()}")
    buscar_dados()
    print(f"Busca de dados concluída em {datetime.now()}")