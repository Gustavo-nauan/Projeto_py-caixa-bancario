import sqlite3  # biblioteca padrão do Python para trabalhar com o banco de dados SQLite
from pathlib import Path  # classe para manipular caminhos de arquivos de forma segura

CAMINHO_BANCO = Path(__file__).parent / "banco.db"  # o arquivo banco.db fica na mesma pasta deste arquivo

SQL_TABELAS = """
CREATE TABLE IF NOT EXISTS clientes (  -- cria a tabela de clientes se ela ainda não existir
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- identificador único, gerado automaticamente
    nome TEXT NOT NULL,  -- nome completo do cliente (obrigatório)
    cpf TEXT NOT NULL UNIQUE,  -- CPF obrigatório e sem repetição entre clientes
    data_nascimento TEXT,  -- data de nascimento (opcional)
    telefone TEXT,  -- telefone (opcional)
    email TEXT,  -- e-mail (opcional)
    senha_hash TEXT NOT NULL,  -- senha embaralhada (hash), nunca em texto puro
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP  -- data e hora do cadastro, preenchida sozinha
);

CREATE TABLE IF NOT EXISTS contas (  -- cria a tabela de contas se ela ainda não existir
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- identificador único da conta
    numero TEXT NOT NULL UNIQUE,  -- número da conta, sem repetição
    agencia TEXT NOT NULL DEFAULT '0001',  -- agência padrão 0001
    tipo TEXT NOT NULL CHECK(tipo IN ('corrente', 'poupanca')),  -- só aceita esses dois tipos
    saldo_centavos INTEGER NOT NULL DEFAULT 0,  -- saldo em centavos (inteiro evita erro de arredondamento)
    status TEXT NOT NULL DEFAULT 'ativa' CHECK(status IN ('ativa', 'encerrada')),  -- só aceita esses dois status
    cliente_id INTEGER NOT NULL REFERENCES clientes(id),  -- dono da conta (chave estrangeira)
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP  -- data e hora da abertura da conta
);

CREATE TABLE IF NOT EXISTS transacoes (  -- cria a tabela de transações se ela ainda não existir
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- identificador único da transação
    conta_id INTEGER NOT NULL REFERENCES contas(id),  -- conta que fez a operação
    tipo TEXT NOT NULL,  -- tipo da operação: deposito, saque, transferencia_enviada, etc.
    valor_centavos INTEGER NOT NULL CHECK (valor_centavos > 0),  -- valor sempre maior que zero
    saldo_apos_centavos INTEGER NOT NULL,  -- saldo da conta logo depois da operação (usado no extrato)
    conta_destino_id INTEGER REFERENCES contas(id),  -- conta que recebeu (só em transferências)
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP  -- data e hora da operação
);
"""


def conectar():  # define a função que abre a conexão com o banco
    conexao = sqlite3.connect(CAMINHO_BANCO)  # abre (ou cria) o arquivo do banco de dados
    conexao.row_factory = sqlite3.Row  # permite acessar colunas pelo nome, ex: linha["nome"]
    conexao.execute("PRAGMA foreign_keys = ON")  # liga a checagem de chaves estrangeiras (o SQLite vem com ela desligada)
    return conexao  # devolve a conexão pronta para quem chamou a função


def criar_tabelas():  # define a função que cria as tabelas
    conexao = conectar()  # abre a conexão com o banco
    conexao.executescript(SQL_TABELAS)  # executa todos os comandos SQL de uma vez
    conexao.close()  # fecha a conexão para liberar o arquivo