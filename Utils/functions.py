from datetime import datetime,date

def somente_numeros(value):
    if value is None:
        return None
    value = str(value).strip()
    if not value:
        return None
    return (
        value
        .replace(".", "")
        .replace("-", "")
        .replace("(", "")
        .replace(")", "")
        .replace(" ", "")
    )

def normalizar_cpf(value):
    value = somente_numeros(value)
    if value is None:
        return None
    return value.zfill(11)

def normalize_date(valor, nascimento=False):
    if valor is None or valor == "":
        return None
    if isinstance(valor, datetime):
        valor = valor.date()
    if not isinstance(valor, date):
        formatos = [
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",
            "%d/%m/%Y",
        ]
        for formato in formatos:
            try:
                valor = datetime.strptime(valor, formato).date()
                break
            except ValueError:
                continue
        else:
            return None
    if nascimento and valor.year > 2026:
        valor = valor.replace(year=valor.year - 1000)
    return valor

def normalize_datetime(value):
    if value is None:
        return None

    # Já é datetime
    if isinstance(value, datetime):
        return value

    # Se receber apenas uma date
    if isinstance(value, date):
        return datetime.combine(value, datetime.min.time())

    value = str(value).strip()

    if value == "":
        return None

    formatos = [
        "%Y-%m-%dT%H:%M:%S",       # 2025-08-14T13:24:38
        "%Y-%m-%d %H:%M:%S",       # 2025-08-14 13:24:38
        "%Y-%m-%dT%H:%M:%S.%f",    # 2025-08-14T13:24:38.123
        "%Y-%m-%d %H:%M:%S.%f",    # 2025-08-14 13:24:38.123
        "%d/%m/%Y %H:%M:%S",       # 14/08/2025 13:24:38
        "%d/%m/%Y %H:%M",          # 14/08/2025 13:24
        "%Y-%m-%d",                 # 2025-08-14
        "%d/%m/%Y",                 # 14/08/2025
    ]

    for formato in formatos:
        try:
            return datetime.strptime(value, formato)
        except ValueError:
            continue

    return None

def inserir_9_telefone(value):
    value = somente_numeros(value)

    if value is None:
        return None

    # Número sem DDD com 8 dígitos
    if len(value) == 8 and not value.startswith("3"):
        return f"9{value}"

    # Número com DDD e 11 dígitos, mas terceiro dígito é 0
    if len(value) == 11 and value[2] == "0":
        return f"{value[:2]}9{value[3:]}"

    return value

def normalizar_latin1(texto):
    if texto is None:
        return None

    if not isinstance(texto, str):
        return texto

    substituicoes = {
        "•": "-",
        "–": "-",
        "—": "-",
        "“": '"',
        "”": '"',
        "‘": "'",
        "’": "'",
        "…": "...",
        "ˆ": "Ê",
        "€": "E",
    }

    for caractere, substituto in substituicoes.items():
        texto = texto.replace(caractere, substituto)

    return texto.encode("latin-1", errors="replace").decode("latin-1")

def cpf_valido(valor):
    if valor is None:
        return False
    cpf = "".join(digito for digito in str(valor) if digito.isdigit())
    if len(cpf) != 11 or len(set(cpf)) == 1:
        return False
    soma = sum(int(digito) * (10 - indice) for indice, digito in enumerate(cpf[:9]))
    primeiro_digito = (soma * 10 % 11) % 10
    if primeiro_digito != int(cpf[9]):
        return False
    soma = sum(int(digito) * (11 - indice) for indice, digito in enumerate(cpf[:10]))
    segundo_digito = (soma * 10 % 11) % 10
    return segundo_digito == int(cpf[10])

def dado_valido(campo, valor):
    if valor is None or str(valor).strip() == "":
        return False
    if campo == "cpf":
        return cpf_valido(valor)
    if campo.startswith("ddd_"):
        return str(valor).isdigit() and len(str(valor)) == 2
    if campo.startswith("fone") or campo.startswith("telefone"):
        return str(valor).isdigit() and len(str(valor)) in (8, 9)
    return True