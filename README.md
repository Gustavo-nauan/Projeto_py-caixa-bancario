# Caixa Bancário

Simulação de um sistema de caixa bancário executado no terminal, com cadastro de clientes, abertura e gerenciamento de contas, movimentações financeiras e extrato, implementando operações de CRUD completas em banco de dados relacional.

## Tecnologias

- Python 3 (somente biblioteca padrão: `sqlite3`, `pathlib`, `hashlib`, `hmac`, `os`, `random`, `string` e `decimal`).
- SQLite para persistência local dos dados em `app/banco.db`.

## Como rodar

1. Abra o terminal na pasta raiz do projeto.
2. Execute o programa principal:

```bash
python main.py
```

3. Siga as opções exibidas no menu para cadastrar um cliente, abrir uma conta, fazer login e realizar operações.

### Como rodar os testes

Com o terminal na pasta raiz do projeto, execute cada arquivo de teste:

```bash
python teste_clientes.py
python teste_contas.py
python teste_transacoes.py
```

## Estrutura de pastas

```text
.
|-- main.py                  # Ponto de entrada do programa e menu principal.
|-- teste_clientes.py        # Testa hash de senha e CRUD de clientes.
|-- teste_contas.py          # Testa abertura, listagem, alteração de tipo e encerramento de contas.
|-- teste_transacoes.py      # Testa depósitos, saques, transferências, saldos e extratos.
|-- .gitignore               # Ignora ambiente virtual, cache do Python e arquivo do banco.
|-- README.md                # Documentação do projeto.
`-- app/
    |-- __init__.py          # Marca a pasta app como um pacote Python.
    |-- database.py          # Configura a conexão SQLite e cria as tabelas do banco.
    |-- seguranca.py         # Gera e verifica hashes de senha com PBKDF2-SHA256 e sal.
    |-- validacoes.py        # Valida CPF, senha forte, valores monetários e regras bancárias.
    |-- formatacao.py        # Converte valores em centavos para texto no padrão brasileiro.
    |-- entrada.py           # Funções auxiliares para leitura de textos, confirmações e tipo de conta.
    |-- clientes.py          # Operações de CRUD de clientes diretamente no banco.
    |-- contas.py            # Operações de CRUD de contas diretamente no banco.
    |-- transacoes.py        # Operações financeiras (depósito, saque, transferência, saldo e extrato).
    |-- autenticacao.py      # Fluxos de cadastro inicial e login com limite de tentativas.
    |-- menu_cliente.py      # Menu exibido após o login para gerenciar contas e dados do cliente.
    `-- menu_conta.py        # Menu de operações dentro de uma conta específica.
```

## Funcionalidades

### Cliente
- Cadastrar novo cliente junto com a abertura da primeira conta.
- Consultar dados do cliente (por CPF ou por ID) e listar clientes cadastrados.
- Atualizar nome, telefone e e-mail do cliente autenticado.
- Excluir o cadastro do cliente (permitido apenas quando não houver contas vinculadas).

### Conta
- Abrir conta corrente ou conta poupança com número único de 6 dígitos.
- Consultar contas do cliente, buscar por número ou ID e consultar saldo atual.
- Alterar o tipo da conta entre corrente e poupança (apenas para contas ativas).
- Encerrar conta com saldo zerado, mudando o status para encerrada.

### Transações
- Depositar valores em conta ativa.
- Sacar valores respeitando saldo disponível e limite por operação.
- Transferir valores entre contas diferentes e ativas, com confirmação do destinatário.
- Consultar o extrato completo em ordem cronológica com saldo após cada operação.

## Tabela de operações CRUD

| Entidade  | Create (Criar) | Read (Consultar) | Update (Atualizar) | Delete (Excluir / Encerrar) |
| :--- | :--- | :--- | :--- | :--- |
| Cliente | `criar_cliente` (Menu Principal -> 1. Cadastrar cliente / abrir conta) | `buscar_cliente_por_cpf`, `buscar_cliente_por_id`, `listar_clientes` (usadas no login, transferências e menus) | `atualizar_cliente` (Menu do Cliente -> 4. Atualizar meus dados) | `excluir_cliente` (Menu do Cliente -> 5. Excluir meu cadastro) |
| Conta | `abrir_conta` (Menu Principal -> 1 e Menu do Cliente -> 2. Abrir nova conta) | `buscar_conta_por_numero`, `buscar_conta_por_id`, `listar_contas_do_cliente`, `consultar_saldo` (Menu do Cliente -> 1 e 3; Menu da Conta -> 1) | `alterar_tipo_conta` (Menu da Conta -> 6. Alterar tipo da conta) | `encerrar_conta` (Menu da Conta -> 7. Encerrar conta; faz encerramento lógico alterando o status) |
| Transação | `depositar`, `sacar`, `transferir` via `registrar_transacao` (Menu da Conta -> 2, 3 e 4) | `listar_extrato` (Menu da Conta -> 5. Extrato) | Não existe | Não existe |

Para a entidade **Transação**, existem apenas operações de criação (Create) e leitura (Read), pois o histórico bancário deve ser imutável e nunca pode ser alterado nem apagado após o registro.

## Regras de negócio

- CPF deve conter exatamente 11 dígitos numéricos (pontos e traço são removidos automaticamente).
- Senha forte obrigatória: mínimo de 8 caracteres, com pelo menos uma letra maiúscula, uma minúscula, um número e um caractere especial.
- Todo valor monetário informado deve ser maior que zero e ter no máximo 2 casas decimais.
- Limite máximo de saque de R$ 2.000,00 por operação.
- Saques e transferências exigem saldo suficiente na conta de origem.
- Operações financeiras e alteração de tipo só são permitidas em contas com status `ativa`.
- Transferências exigem conta de destino diferente da conta de origem e com status `ativa`.
- Uma conta só pode ser encerrada quando o saldo estiver zerado.
- Um cliente que possua qualquer conta vinculada (ativa ou encerrada) não pode ter o cadastro excluído.
- O login permite no máximo 3 tentativas de senha por acesso.

## Decisões técnicas

- **Dinheiro em centavos (inteiro)**: todos os valores são armazenados como números inteiros em centavos para evitar erros de arredondamento típicos de números decimais em ponto flutuante (`float`). A conversão de entrada usa `Decimal` para garantir precisão exata.
- **Senha com hash PBKDF2 e sal aleatório**: a senha nunca é gravada em texto puro no banco; cada senha recebe um sal aleatório de 16 bytes e passa por 100.000 iterações de PBKDF2-SHA256, sendo verificada com `hmac.compare_digest`.
- **SQL parametrizado com `?`**: todos os comandos SQL passam valores por parâmetros em vez de concatenar texto, prevenindo ataques de SQL Injection.
- **Transferência atômica com `commit` e `rollback`**: a saída na conta de origem, a entrada na conta de destino e os dois registros de transação ocorrem na mesma conexão com um único `commit` ao final; se ocorrer erro no meio, o `rollback` desfaz tudo para não perder nem duplicar dinheiro.
- **Encerramento lógico de conta**: ao encerrar uma conta, apenas a coluna `status` muda para `encerrada` em vez de apagar a linha, preservando o histórico de transações e a integridade do banco.
- **Integridade no banco de dados**: o SQLite é configurado com `PRAGMA foreign_keys = ON`, além de restrições `UNIQUE` (como CPF e número da conta) e `CHECK` (tipos e status permitidos e valores maiores que zero).

## Diagrama das tabelas e relacionamentos

```text
clientes (1) ----------------< (N) contas (1) ----------------< (N) transacoes
------------------                 ------------------               --------------------------
id (PK)                            id (PK)                          id (PK)
nome                               numero (UNIQUE)                  conta_id (FK -> contas.id)
cpf (UNIQUE)                       agencia                          tipo
data_nascimento                    tipo (corrente/poupanca)         valor_centavos (> 0)
telefone                           saldo_centavos                   saldo_apos_centavos
email                              status (ativa/encerrada)         conta_destino_id (FK -> contas.id, opcional)
senha_hash                         cliente_id (FK -> clientes.id)   criado_em
criado_em                          criado_em
```

Relacionamentos:
- Um cliente pode possuir várias contas (`1 para N`).
- Uma conta pode possuir várias transações (`1 para N`).
- Uma transação de transferência enviada referencia também a conta de destino em `conta_destino_id`.

## Integrantes

Preencher com os nomes do grupo

## Limitações conhecidas

- A interface funciona apenas no terminal (linha de comando).
- O CPF é validado somente pelo formato (11 dígitos numéricos), sem cálculo dos dígitos verificadores.
- A senha aparece na tela enquanto é digitada, pois a leitura usa `input()` padrão.
