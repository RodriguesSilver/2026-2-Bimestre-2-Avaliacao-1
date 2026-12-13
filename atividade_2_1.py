import re

PADRAO_CHAMADO = re.compile(r"""
    (?<![A-Za-z0-9_])   # Lookbehind negativo: impede letra, dígito ou '_' imediatamente antes
    (?:CH|INC|REQ)      # Grupo de não captura com os prefixos permitidos
    -                   # Separador literal hífen
    [0-9]{4}            # Exatamente quatro algarismos ASCII (0 a 9)
    (?![A-Za-z0-9_])    # Lookahead negativo: impede letra, dígito ou '_' imediatamente depois
""", re.VERBOSE)

casos_teste = {
    "Chamado CH-2048 aberto": ["CH-2048"],
    "Tickets: (INC-0007) e [REQ-9910].": ["INC-0007", "REQ-9910"],
    "CH-1000": ["CH-1000"],
    "": [],
    "XCH-2048": [],
    "CH-20480": [],
    "REQ-20A8": [],
    "ch-2048": [],
    "ID_CH-2048": [],
    "CH-2048_OLD": [],
}

for entrada, esperado in casos_teste.items():
    obtido = PADRAO_CHAMADO.findall(entrada)
    assert obtido == esperado, f"Falha em {entrada!r}: obtido {obtido}, esperado {esperado}"

print("Todos os testes passaram com sucesso!")
