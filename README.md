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

## Etapa 6 - Menus do sistema e como usar

Na Etapa 6 todos os módulos foram ligados ao `main.py` por meio dos arquivos `app/entrada.py`, `app/autenticacao.py`, `app/menu_cliente.py` e `app/menu_conta.py`.

Para usar o sistema completo, rode:

```bash
python main.py
```

Mapa dos menus:

```text
Menu Principal
├── 1. Cadastrar cliente / abrir conta
├── 2. Acessar conta (login por CPF e senha)
│   └── Menu do Cliente
│       ├── 1. Minhas contas
│       ├── 2. Abrir nova conta
│       ├── 3. Acessar uma conta
│       │   └── Menu da Conta
│       │       ├── 1. Consultar saldo
│       │       ├── 2. Depositar
│       │       ├── 3. Sacar
│       │       ├── 4. Transferir
│       │       ├── 5. Extrato
│       │       ├── 6. Alterar tipo da conta
│       │       ├── 7. Encerrar conta
│       │       └── 0. Voltar
│       ├── 4. Atualizar meus dados
│       ├── 5. Excluir meu cadastro
│       └── 0. Sair da conta
└── 0. Sair
```
