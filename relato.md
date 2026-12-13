# Relatório e Roteiro de Apresentação: Engenharia de Prompts e Expressões Regulares em Python

- **Instituição:** Instituto Federal de Educação, Ciência e Tecnologia do Rio Grande do Norte (IFRN)
- **Campus:** Natal-Central / DIATINF
- **Curso:** Superior em Tecnologia em Análise e Desenvolvimento de Sistemas (TADS)
- **Disciplina:** Sistemas Operacionais
- **Grupo de Trabalho (Dupla):** Arkângelo Maycon Ashley e Luiz Rodrigues

---

## 1. Requisito em Linguagem Natural e Exemplos

### Objetivo da Tarefa
Desenvolver e validar uma expressão regular em Python (utilizando `re.VERBOSE`) capaz de localizar identificadores de chamados em textos livres no formato `<PREFIXO>-<4_ALGARISMOS>`, aceitando os prefixos `CH`, `INC` ou `REQ` (em letras maiúsculas), seguidos de hífen e exatamente quatro algarismos ASCII (`0` a `9`). A expressão deve rejeitar correspondências parciais quando houver letras, algarismos ou sublinhado (`_`) imediatamente antes ou depois do código.

### Exemplos Positivos e Negativos
- **Entradas Positivas (devem ser extraídas):**
  - `"Chamado CH-2048 aberto"` → `["CH-2048"]`
  - `"Tickets: (INC-0007) e [REQ-9910]."` → `["INC-0007", "REQ-9910"]`
  - `"CH-1000"` → `["CH-1000"]`
- **Entradas Negativas (devem ser rejeitadas):**
  - `"XCH-2048"` → `[]`
  - `"CH-20480"` → `[]`
  - `"REQ-20A8"` → `[]`
  - `"ch-2048"` → `[]`
  - `"ID_CH-2048"` → `[]`

---

## 2. Prompt Inicial e Primeira Hipótese (Luiz)

### Prompt Inicial Enviado à IA
> *"Em Python, crie uma expressão regular com `re.VERBOSE` para extrair códigos de chamados no formato `CH-`, `INC-` ou `REQ-` seguidos de exatamente 4 dígitos de 0 a 9. Não aceite correspondências parciais dentro de palavras ou números maiores. Exemplos válidos: `CH-2048`, `(INC-0007)`. Exemplos inválidos: `XCH-2048`, `CH-20480`, `REQ-20A8`."*

### Primeira Regex Sugerida (Hipótese 1)
    import re

    PADRAO_V1 = re.compile(r"""
        \b(CH|INC|REQ)-[0-9]{4}\b
    """, re.VERBOSE)

---

## 3. Testes Executados e Contraexemplo Encontrado (Arkângelo)

Ao executar a bateria de testes localmente no Python com `PADRAO_V1.findall()`, foi identificado um erro crítico de captura:

- **Entrada de teste:** `"Chamado CH-2048 aberto"`
- **Saída obtida:** `['CH']`
- **Saída esperada:** `['CH-2048']`
- **Contraexemplo adicional de borda:** Entradas contendo sublinhado como `"ID_CH-2048"` dependem do comportamento implícito de `\b` (que trata `_` como caractere de palavra), tornando os limites menos explícitos para manutenção.

---

## 4. Diagnóstico e Prompt de Refinamento (Dupla)

### Diagnóstico
1. Os parênteses comuns `(CH|INC|REQ)` criaram um **grupo de captura**, fazendo com que `re.findall()` retornasse apenas o prefixo capturado em vez da correspondência completa do código.
2. A substituição de `\b` por **lookarounds negativos explícitos** `(?<![A-Za-z0-9_])` e `(?![A-Za-z0-9_])` deixa claro quais caracteres bloqueiam o início e o fim do identificador.

### Prompt de Refinamento Enviado à IA
> *"A regex anterior `\b(CH|INC|REQ)-[0-9]{4}\b` falhou no teste. Para a entrada `'Chamado CH-2048 aberto'`, `re.findall` retornou `['CH']`, mas eu esperava `['CH-2048']`. Corrija usando grupo de não captura `(?:...)` e lookarounds negativos para impedir letras ASCII, dígitos ou sublinhado imediatamente antes ou depois do código, mantendo `re.VERBOSE`."*

---

## 5. Versão Final, Execução e Limitações

### Comando para Executar no Terminal
    py atividade_2_1.py

### Resultado Obtido no Terminal
    Todos os testes passaram com sucesso!

### Código Comentado (`atividade_2_1.py`)
    import re

    PADRAO_CHAMADO = re.compile(r"""
        (?<![A-Za-z0-9_])   # Lookbehind negativo: impede letra, dígito ou '_' imediatamente antes
        (?:CH|INC|REQ)      # Grupo de não captura com os prefixos permitidos
        \-                  # Separador literal hífen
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

### Explicação Técnica, Riscos e Alternativa
- **Legibilidade e Estrutura:** O uso de `re.VERBOSE` permite comentar cada bloco da expressão. O grupo `(?:CH|INC|REQ)` agrupa as alternativas de prefixo sem capturar substring isolada, e `[0-9]{4}` restringe a exatamente quatro dígitos ASCII.
- **Desempenho (ReDoS):** A expressão não possui quantificadores aninhados (`+` ou `*` dentro de grupos), operando em tempo linear e evitando risco de *catastrophic backtracking*.
- **Limitação e Alternativa:** A regex verifica apenas o **formato sintático** do código, não realizando validação semântica (como verificar se o chamado existe no banco de dados). Caso o objetivo fosse apenas validar uma string isolada (sem buscar em um texto longo), métodos nativos de string como `str.startswith(("CH-", "INC-", "REQ-"))` e `str.isdigit()` seriam uma alternativa mais simples.

---

## 6. Declaração de Uso de IA e Privacidade
Utilizamos ferramenta de IA generativa para propor a expressão regular inicial, auxiliar a formatar o relato e auxiliar no refinamento após diagnosticar o erro de grupo de captura em `re.findall()`. Nenhum dado pessoal ou registro real foi compartilhado nos prompts (apenas exemplos sintéticos). Todo o código foi executado, testado localmente com casos de borda e revisado pela dupla.
