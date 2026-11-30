from context.database_pg import get_connection
import time 
import re
from datetime import datetime
from Utils.json_manager import salvar_json
from Utils.functions import somente_numeros, normalize_date,normalizar_cpf,inserir_9_telefone,normalizar_latin1
from pathlib import Path
import os

def tratar_autorizados(dados):
    autorizado = (dados.get("autorizado") or "").strip()

    # Captura a data no final: 27/06/2018 ou 13-01-2015
    match = re.search(r"\s*-\s*(\d{2}[/-]\d{2}[/-]\d{4})$", autorizado)

    nome = autorizado
    tipo = None
    data_nascimento = None

    if match:
        data_nascimento = match.group(1)
        parte_anterior = autorizado[:match.start()].strip()
        # Separa o tipo, quando informado: "NOME - FILHO"
        partes = re.split(r"\s+-\s+", parte_anterior)
        tipos = {"FILHO", "FILHA", "ESPOSO", "ESPOSA", "MARIDO", "CONJUGE", "PAI", "MAE", "TIO", "TIA", "PRIMO", "PRIMA"}
        if len(partes) > 1 and partes[-1].upper() in tipos:
            nome = " - ".join(partes[:-1]).strip()
            tipo = partes[-1].strip()
        else:
            nome = parte_anterior
    return {
        "codigo": somente_numeros(dados.get("cliente")),
        "autorizado_nome": normalizar_latin1(nome),
        "autorizado_tipo": normalizar_latin1(tipo),
        "data_nascimento": normalize_date(data_nascimento, nascimento=True),
    }

def busca_autorizados():
    arquivo = Path(os.getenv("CAMINHO_JSON_AUTORIZADOS"))
    if arquivo.exists():
        print(f"Arquivo {arquivo} já existe. Removendo o arquivo antigo.")
        arquivo.unlink()  
        time.sleep(1)
    with get_connection() as connection:
        cursor = connection.cursor()
        try:
            cursor.execute("""select clientes_autorizados.cliente
                                   , clientes_autorizados.autorizado
                                from clientes_autorizados
                               order by  1 """)  
            colunas = [desc[0] for desc in cursor.description]
            registros = cursor.fetchall()
            registros_dict = [dict(zip(colunas, registro)) for registro in registros]
            dados = [tratar_autorizados(registro) for registro in registros_dict]
            salvar_json(arquivo, dados)
        finally:
            cursor.close()

def tratar_dados(dados):
    return {
        "codigo": somente_numeros(dados.get("codigo")),
        "grupo": dados.get("grupo"),
        "nome": dados.get("nome"),
        "endereco": normalizar_latin1(dados.get("endereco")),
        "bairro": normalizar_latin1(dados.get("bairro")),
        "cep": somente_numeros(dados.get("cep")),
        "ddd_fone": somente_numeros(dados.get("ddd_fone")),
        "fone": inserir_9_telefone(dados.get("fone")),
        "datacad": normalize_date(dados.get("datacad")),
        "datanasc": normalize_date(dados.get("datanasc"), nascimento=True),
        "email": normalizar_latin1(dados.get("email")),
        "cpf_cnpj": normalizar_cpf(dados.get("cpf_cnpj")),
        "inscricaoest": somente_numeros(dados.get("inscricaoest")), #Possivelmente seja o RG, mas não tenho certeza
        "ddd_fone2": somente_numeros(dados.get("ddd_fone2")),
        "fone2": inserir_9_telefone(dados.get("fone2")),
        "complemento_end": normalizar_latin1(dados.get("complemento_end")),
        "numero_end": dados.get("numero_end"),
        "status": dados.get("status"),
        "codigo_pais_dream": somente_numeros(dados.get("codigo_pais_dream")), #Sempre 27, por que é o Brasil na base DREAM
        "fone_tipo": 3 if str(dados.get("fone") or "").startswith("9")
                        else 1 if str(dados.get("fone") or "").startswith("3")
                        else dados.get("fone_tipo"),
        "fone2_tipo": 3 if str(dados.get("fone2") or "").startswith("9")
                            else 1 if str(dados.get("fone2") or "").startswith("3")
                            else dados.get("fone2_tipo"),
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
                                   , substring(clientes.fone from 2 for 2) as ddd_fone
                                   , substring(clientes.fone from 6) as fone
                                   , clientes.datacad
                                   , dados_spc.datanasc
                                   , (case clientes.email
                                               when '' then null
                                       else clientes.email
                                     end) as email
                                   , clientes.cpf_cnpj
                                   , clientes.inscricaoest --acredito que seja o RG na realidade
                                   , substring(clientes.fone2 from 2 for 2) as ddd_fone2
                                   , substring(clientes.fone2 from 6) as fone2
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
                                   , case clientes.fone_tipo
                                       when '4' then 1
                                       else null
                                     end as fone_tipo
                                   , case clientes.fone2_tipo
                                       when '0' then 3
                                       else null
                                     end as fone2_tipo
                                   , (case clientes.email2
                                           when '' then null
                                       else clientes.email2
                                     end) as email2
                                from clientes
                                join dados_spc on dados_spc.cliente = clientes.codigo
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
    busca_autorizados()
    print(f"Busca de dados concluída em {datetime.now()}")