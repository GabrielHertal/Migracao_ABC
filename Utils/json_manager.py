import json
from pathlib import Path
 
def carregar_json(caminho_arquivo):
    """Carrega um arquivo JSON e retorna os dados como uma lista de dicionários."""
    with open(caminho_arquivo, 'r', encoding='utf-8') as arquivo:
        dados = json.load(arquivo)
        return dados
           

def salvar_json(caminho_arquivo, dados):
    """Salva uma lista de dicionários em um arquivo JSON."""
    with open(caminho_arquivo, 'w', encoding='utf-8') as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=4, default=str)