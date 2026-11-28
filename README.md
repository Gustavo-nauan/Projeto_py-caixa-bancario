# Caixa Bancário

Sistema simples de caixa bancário em Python com banco de dados SQLite, cobrindo estrutura inicial, criação de tabelas, proteção de senhas com hash, validações de entrada, CRUD de clientes e CRUD de contas.

## Como rodar

Execute o menu principal do sistema:

```bash
python main.py
```

Execute os testes de clientes e contas:

```bash
python teste_clientes.py
python teste_contas.py
```

## Estrutura de pastas

```text
.
├── main.py
├── teste_clientes.py
├── teste_contas.py
├── .gitignore
├── README.md
└── app/
    ├── __init__.py
    ├── database.py
    ├── seguranca.py
    ├── validacoes.py
    ├── clientes.py
    └── contas.py
```

## Etapa 5 - Operações financeiras e extrato

A Etapa 5 adiciona a formatação de valores em reais (`app/formatacao.py`) e as operações de depósito, saque, transferência entre contas, consulta de saldo e listagem de extrato (`app/transacoes.py`).

Para executar os testes desta etapa:

```bash
python teste_transacoes.py
```
