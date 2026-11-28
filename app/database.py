import sqlite3  # Importa o módulo padrão do Python para usar o banco SQLite
from pathlib import Path  # Importa a classe Path para montar caminhos de arquivo

CAMINHO_BANCO = Path(__file__).parent / "banco.db"  # Define o caminho do arquivo banco.db dentro da pasta app

SQL_TABELAS = """  -- Guarda os comandos SQL que criam as tabelas do sistema
CREATE TABLE IF NOT EXISTS clientes (  -- Cria a tabela de clientes se ela ainda não existir
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- Identificador único gerado automaticamente para cada cliente
    nome TEXT NOT NULL,  -- Nome completo obrigatório do cliente
    cpf TEXT NOT NULL UNIQUE,  -- CPF obrigatório e único para evitar cadastro repetido
    data_nascimento TEXT,  -- Data de nascimento opcional do cliente
    telefone TEXT,  -- Telefone de contato opcional do cliente
    email TEXT,  -- E-mail opcional do cliente
    senha_hash TEXT NOT NULL,  -- Senha protegida com hash obrigatório
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP  -- Data e hora automáticas do cadastro
);  -- Finaliza a definição da tabela de clientes

CREATE TABLE IF NOT EXISTS contas (  -- Cria a tabela de contas bancárias se ela ainda não existir
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- Identificador único gerado automaticamente para cada conta
    numero TEXT NOT NULL UNIQUE,  -- Número único de 6 dígitos da conta
    agencia TEXT NOT NULL DEFAULT '0001',  -- Número padrão da agência bancária
    tipo TEXT NOT NULL CHECK(tipo IN ('corrente','poupanca')),  -- Tipo da conta permitido apenas como corrente ou poupanca
    saldo_centavos INTEGER NOT NULL DEFAULT 0,  -- Saldo da conta armazenado em centavos como número inteiro
    status TEXT NOT NULL DEFAULT 'ativa' CHECK(status IN ('ativa','encerrada')),  -- Situação da conta permitida como ativa ou encerrada
    cliente_id INTEGER NOT NULL REFERENCES clientes(id),  -- Referência ao cliente dono da conta
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP  -- Data e hora automáticas da abertura da conta
);  -- Finaliza a definição da tabela de contas

CREATE TABLE IF NOT EXISTS transacoes (  -- Cria a tabela de transações se ela ainda não existir
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- Identificador único gerado automaticamente para cada transação
    conta_id INTEGER NOT NULL REFERENCES contas(id),  -- Referência à conta onde ocorreu a transação
    tipo TEXT NOT NULL,  -- Tipo da operação bancária realizada
    valor_centavos INTEGER NOT NULL CHECK(valor_centavos > 0),  -- Valor movimentado em centavos sempre maior que zero
    saldo_apos_centavos INTEGER NOT NULL,  -- Saldo da conta em centavos logo após a transação
    conta_destino_id INTEGER REFERENCES contas(id),  -- Conta de destino usada quando a operação for transferência
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP  -- Data e hora automáticas da transação
);  -- Finaliza a definição da tabela de transações
"""  # Fecha o texto com os comandos SQL das tabelas


def conectar():  # Abre e configura uma conexão com o banco de dados SQLite
    conexao = sqlite3.connect(CAMINHO_BANCO)  # Conecta ao arquivo banco.db criando-o se necessário
    conexao.row_factory = sqlite3.Row  # Permite acessar as colunas das consultas pelo nome
    conexao.execute("PRAGMA foreign_keys = ON")  # Ativa a verificação de chaves estrangeiras no SQLite
    return conexao  # Devolve a conexão pronta para uso


def criar_tabelas():  # Cria todas as tabelas necessárias no banco de dados
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Garante que a conexão será fechada mesmo se ocorrer erro
        conexao.executescript(SQL_TABELAS)  # Executa todos os comandos SQL de criação das tabelas
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados
