import sqlite3  # Importa o módulo SQLite para tratar erros de integridade
from app.database import conectar  # Importa a função que abre conexão com o banco de dados


def criar_cliente(nome, cpf, senha_hash, data_nascimento=None, telefone=None, email=None):  # Insere um novo cliente no banco e devolve o id criado
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Executa a inserção tratando erro de CPF repetido
        sql = "INSERT INTO clientes (nome, cpf, data_nascimento, telefone, email, senha_hash) VALUES (?, ?, ?, ?, ?, ?)"  # Monta o comando SQL de inserção com parâmetros seguros
        dados = (nome, cpf, data_nascimento, telefone, email, senha_hash)  # Agrupa os valores do cliente em uma tupla
        cursor = conexao.execute(sql, dados)  # Executa o comando SQL passando os dados com segurança
        conexao.commit()  # Confirma e salva a gravação no banco de dados
        return cursor.lastrowid  # Devolve o id gerado automaticamente para o novo cliente
    except sqlite3.IntegrityError:  # Captura erro quando o CPF já está cadastrado no banco
        return None  # Devolve None indicando que o cliente não foi criado
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados


def buscar_cliente_por_cpf(cpf):  # Procura um cliente no banco usando o CPF
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Garante o fechamento da conexão após a consulta
        sql = "SELECT * FROM clientes WHERE cpf = ?"  # Monta a consulta SQL para buscar pelo CPF
        cursor = conexao.execute(sql, (cpf,))  # Executa a consulta passando o CPF como parâmetro
        return cursor.fetchone()  # Devolve a linha encontrada ou None se não existir
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados


def buscar_cliente_por_id(cliente_id):  # Procura um cliente no banco usando o id
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Garante o fechamento da conexão após a consulta
        sql = "SELECT * FROM clientes WHERE id = ?"  # Monta a consulta SQL para buscar pelo id
        cursor = conexao.execute(sql, (cliente_id,))  # Executa a consulta passando o id como parâmetro
        return cursor.fetchone()  # Devolve a linha encontrada ou None se não existir
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados


def listar_clientes():  # Devolve todos os clientes cadastrados em ordem alfabética pelo nome
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Garante o fechamento da conexão após a consulta
        sql = "SELECT * FROM clientes ORDER BY nome"  # Monta a consulta SQL ordenando os clientes pelo nome
        cursor = conexao.execute(sql)  # Executa a consulta no banco de dados
        return cursor.fetchall()  # Devolve todas as linhas encontradas
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados


def atualizar_cliente(cliente_id, nome, telefone, email):  # Atualiza nome, telefone e e-mail de um cliente existente
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Garante o fechamento da conexão após a atualização
        sql = "UPDATE clientes SET nome = ?, telefone = ?, email = ? WHERE id = ?"  # Monta o comando SQL de atualização com parâmetros
        dados = (nome, telefone, email, cliente_id)  # Agrupa os novos dados e o id do cliente em uma tupla
        cursor = conexao.execute(sql, dados)  # Executa o comando de atualização no banco
        conexao.commit()  # Salva a alteração no banco de dados
        return cursor.rowcount > 0  # Devolve verdadeiro se alguma linha foi alterada ou falso caso contrário
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados


def excluir_cliente(cliente_id):  # Exclui um cliente somente se ele não possuir nenhuma conta vinculada
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Garante o fechamento da conexão ao final da operação
        sql_contas = "SELECT id FROM contas WHERE cliente_id = ? LIMIT 1"  # Monta consulta para verificar se existe alguma conta do cliente
        conta_existente = conexao.execute(sql_contas, (cliente_id,)).fetchone()  # Busca pelo menos uma conta ligada ao cliente
        if conta_existente is not None:  # Verifica se foi encontrada alguma conta mesmo que encerrada
            return False  # Devolve falso sem apagar o cliente para manter o histórico
        sql_excluir = "DELETE FROM clientes WHERE id = ?"  # Monta o comando SQL para remover o cliente
        cursor = conexao.execute(sql_excluir, (cliente_id,))  # Executa a exclusão passando o id do cliente
        conexao.commit()  # Confirma a remoção no banco de dados
        return cursor.rowcount > 0  # Devolve verdadeiro se o cliente foi apagado ou falso se não existia
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados
