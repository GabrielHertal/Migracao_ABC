from context.database_fb import get_connection 
import time
from datetime import datetime
from Utils.json_manager import carregar_json 
from Utils.functions import dado_valido
import os

def migrar_dados():
    print(f"Iniciando a migração de dados em {datetime.now()}")
    with get_connection() as connection:
        cursor = connection.cursor()
        try:
            dados = carregar_json(os.getenv("CAMINHO_JSON"))
            for dado in dados:
                print(f"Migrando dado: {dado.get('codigo')}")
                sql_cad115 = """ SELECT SI_INSERE_ENTIDADE.o_cod115  
                                   FROM SI_INSERE_ENTIDADE(1)"""
                cursor.execute(sql_cad115)
                cod_115 = cursor.fetchone()[0]
                if cod_115 is None:
                    raise ValueError(f"Erro ao cadastrar 115")
                print(f"Cadastro 115 realizado com sucesso. Código: {cod_115}")
                sql_cadM640 = """insert into m604titulos values (null,null,null,null,?,0,1,null) returning a604cod;"""
                cursor.execute(sql_cadM640, (cod_115,))
                cod_m640 = cursor.fetchone()[0]
                if cod_m640 is None:
                    raise ValueError(f"Erro ao cadastrar M640")
                print(f"Cadastro M640 realizado com sucesso. Código: {cod_m640}")
                sql_vinculaM6 = """update or insert into m6paciente (a6cod,a6fki115cod_grupo,a6fki115cod,a6situacao) values (?,1,?,'A')"""
                cursor.execute(sql_vinculaM6, (dado.get('codigo'), cod_115))
                cod_cidade = None
                if dado.get("cep") is not None: 
                    if int(dado.get("cep")) >= 89700000 and int(dado.get("cep")) <= 89729999: 
                        cod_cidade = 4204301
                sql_update115 = """update i115cliente_fornencedor
                                      set a115nome = ?
                                        , a115endereco = ?
                                        , a115end_bairro = ?
                                        , a115cep = ?
                                        , a115end_complemento = ?
                                        , a115end_numero = ?
                                        , a115data_cadastro = ?
                                        , A115FK133COD_CIDADE = ?
                                    where a115cod = ?"""
                cursor.execute(sql_update115, (
                    dado.get('nome'),
                    dado.get('endereco'),
                    dado.get('bairro'),
                    dado.get('cep'),
                    dado.get('complemento_end'),
                    dado.get('numero_end'),
                    dado.get('datacad'),
                    cod_cidade,
                    cod_115,
                ))
                print(f"Atualização do cadastro 115 realizada com sucesso. Código: {cod_115}")
                sql_atualiza135 = """update or insert into i135pessoa_fisica (a135data_nascimento
                                                                             ,a135falecido
                                                                             ,a135fk115cod_grupo
                                                                             ,a135fk115cod)
                                     values(?,'N',1,?)"""
                cursor.execute(sql_atualiza135, (
                    dado.get('datanasc'),
                    cod_115
                ))
                if(dado.get("fone_tipo") == 1):
                     if dado_valido("fone", dado.get("fone")) and dado_valido("ddd_fone", dado.get("ddd_fone")): 
                        sql_telefone_res = "execute procedure si_insere_fone(1,?,?,1,null,null,'S',55,?)"
                        cursor.execute(sql_telefone_res, (cod_115,dado.get("fone"),dado.get("ddd_fone"),))
                elif(dado.get("fone_tipo") == 3):
                    if dado_valido("fone", dado.get("fone")) and dado_valido("ddd_fone", dado.get("ddd_fone")):
                        # print(f"Telefone celular: {dado.get('fone')} DDD: {dado.get('ddd_fone')}")
                        sql_telefone_cel = "execute procedure si_insere_fone(1,?,?,3,null,null,'S',55,?)"
                        cursor.execute(sql_telefone_cel, (cod_115,dado.get("fone"),dado.get("ddd_fone"),))
                if(dado.get("fone2_tipo") == 1):
                    if dado_valido("fone", dado.get("fone2")) and dado_valido("ddd_fone2", dado.get("ddd_fone2")): 
                        sql_telefone_res = "execute procedure si_insere_fone(1,?,?,1,null,null,'S',55,?)"
                    cursor.execute(sql_telefone_res, (cod_115,dado.get("fone2"),dado.get("ddd_fone2"),))
                elif(dado.get("fone2_tipo") == 3):
                    if dado_valido("fone", dado.get("fone2")) and dado_valido("ddd_fone2", dado.get("ddd_fone2")):
                        # print(f"Telefone celular: {dado.get('fone2')} DDD: {dado.get('ddd_fone2')}")
                        sql_telefone_cel = "execute procedure si_insere_fone(1,?,?,3,null,null,'S',55,?)"
                        cursor.execute(sql_telefone_cel, (cod_115,dado.get("fone2"),dado.get("ddd_fone2"),))
                if dado.get("cpf_cnpj") is not None:
                    sql_cad_cpf = "execute procedure si_insere_documento(1,?,?,?,null)"
                    cursor.execute(
                        sql_cad_cpf,
                        (cod_115, 1, dado.get("cpf_cnpj"),)
                    )
                if dado.get("inscricaoest") is not None:
                    sql_cad_rg = "execute procedure si_insere_documento(1,?,?,?,null)"
                    cursor.execute(sql_cad_rg, (cod_115,101,dado.get("inscricaoest"),))
                if dado.get("email") is not None:
                    sql_cad_email = "execute procedure SI_INSERE_END_ELETRONICO(1,?,?,1,null,null,'S');"
                    cursor.execute(sql_cad_email, (cod_115, dado.get("email")))
                sql_ajusta_gn = """select gen_id(gen_m6paciente_id,(select coalesce(max(a6cod), 0) 
                                                                      from m6paciente)
                                    - gen_id(gen_m6paciente_id, 0))
                            from rdb$database"""
                cursor.execute(sql_ajusta_gn)
                novo_valor = cursor.fetchone()[0]
                print(f"Ajuste do gerador de m6paciente realizado com sucesso. Novo valor: {novo_valor}")
        except Exception as e:
            print(f"Erro durante a migração: {e}")
            print(dado)
            print("Realizando rollback da transação.")
            connection.rollback()
        finally:
            cursor.close()
def busca_responsavel(cod_115,cursor) -> int:
    sql_busca_responsavel = """select m6paciente.a6fki115cod
                                 from m6paciente
                                where m6paciente.a6cod = ?"""
    cursor.execute(sql_busca_responsavel, (cod_115,))
    resultado = cursor.fetchone()
    if resultado:
        return resultado[0]
    else:
        return None
            
def migrar_autorizados(): 
    print(f"Iniciando a migração de autorizados em {datetime.now()}")
    with get_connection() as connection:
        cursor = connection.cursor()
        try:
            dados = carregar_json(os.getenv("CAMINHO_JSON_AUTORIZADOS"))
            sql_ajusta_gn = """select gen_id(gen_m6paciente_id,(select max(m6paciente.a6cod)
                                                                  from m6paciente))
                                 from rdb$database"""
            cursor.execute(sql_ajusta_gn)
            connection.commit()
            for dado in dados:
                sql_cad115 = """SELECT SI_INSERE_ENTIDADE.o_cod115  
                                  FROM SI_INSERE_ENTIDADE(1)"""
                cursor.execute(sql_cad115)
                cod_115 = cursor.fetchone()[0]
                if cod_115 is None:
                    raise ValueError(f"Erro ao cadastrar 115")
                cod_responsavel = busca_responsavel(dado.get("codigo"),cursor)
                sql_vinculaM6 = """update or insert into m6paciente (a6cod,a6fki115cod_grupo,a6fki115cod,a6situacao, a6fki115cod_responsavel) values (null,1,?,'A',?)"""
                cursor.execute(sql_vinculaM6, (cod_115, cod_responsavel))
                sql_update115 = """update i115cliente_fornencedor
                                      set a115nome = ?
                                    where a115cod = ?"""
                cursor.execute(sql_update115, (dado.get('autorizado_nome'), cod_115))
                if dado.get("data_nascimento") is not None:
                    data_nascimento = dado.get("data_nascimento")
                    if isinstance(data_nascimento, str):
                        data_nascimento = datetime.fromisoformat(data_nascimento)
                    if data_nascimento.year > 2026:
                        continue
                    sql_cad135 = """update or insert into i135pessoa_fisica (a135data_nascimento,A135FK115COD,A135FK115COD_GRUPO) values (?,?,1)"""
                    cursor.execute(sql_cad135, (data_nascimento, cod_115))
                switcher = {
                    "FILHO": '1',
                    "FILHA": '1',
                    "ESPOSA": '0',
                    "MARIDO": '0'
                }
                result = switcher.get(dado.get("autorizado_tipo"), '0')
                if dado.get("autorizado_tipo") is not None:
                    sql_cad_autorizado = """update or insert into f324dependente values(1,?,?,?);"""
                    cursor.execute(sql_cad_autorizado, (cod_responsavel, cod_115, result))
        except Exception as e:
            print(f"Erro durante a migração: {e}")
            print("Realizando rollback da transação.")
            connection.rollback()
        finally:
            cursor.close()