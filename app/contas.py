import random  # Importa funções para sortear números aleatórios
import sqlite3  # Importa o módulo SQLite para tratar erros de integridade
from app.database import conectar  # Importa a função que abre conexão com o banco de dados

TIPOS_VALIDOS = ("corrente", "poupanca")  # Define os únicos tipos de conta aceitos pelo sistema


def gerar_numero_conta(conexao):  # Sorteia um número único de 6 dígitos que ainda não existe na tabela contas
    while True:  # Repete o sorteio até encontrar um número disponível
        numero = str(random.randint(100000, 999999))  # Sorteia um número entre 100000 e 999999 e transforma em texto
        sql = "SELECT id FROM contas WHERE numero = ?"  # Monta a consulta para verificar se o número já está em uso
        existente = conexao.execute(sql, (numero,)).fetchone()  # Procura uma conta com o número sorteado
        if existente is None:  # Confere se nenhuma conta usa esse número
            return numero  # Devolve o número livre encontrado


def abrir_conta(cliente_id, tipo):  # Cria uma nova conta bancária para um cliente e devolve id e número
    if tipo not in TIPOS_VALIDOS:  # Verifica se o tipo informado está entre os tipos permitidos
        return None  # Devolve None quando o tipo da conta é inválido
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Executa a abertura da conta tratando erro de cliente inexistente
        numero = gerar_numero_conta(conexao)  # Gera um número único de 6 dígitos para a nova conta
        sql = "INSERT INTO contas (numero, tipo, cliente_id) VALUES (?, ?, ?)"  # Monta o comando SQL usando os padrões de agência, saldo e status
        cursor = conexao.execute(sql, (numero, tipo, cliente_id))  # Executa a inserção da nova conta no banco
        conexao.commit()  # Confirma e salva a conta no banco de dados
        return (cursor.lastrowid, numero)  # Devolve uma tupla com o id criado e o número da conta
    except sqlite3.IntegrityError:  # Captura erro quando o cliente informado não existe no banco
        return None  # Devolve None indicando que a conta não pôde ser aberta
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados


def buscar_conta_por_numero(numero):  # Procura uma conta no banco usando o número da conta
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Garante o fechamento da conexão após a consulta
        sql = "SELECT * FROM contas WHERE numero = ?"  # Monta a consulta SQL para buscar pelo número da conta
        cursor = conexao.execute(sql, (numero,))  # Executa a consulta passando o número como parâmetro
        return cursor.fetchone()  # Devolve a linha encontrada ou None se não existir
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados


def buscar_conta_por_id(conta_id):  # Procura uma conta no banco usando o id da conta
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Garante o fechamento da conexão após a consulta
        sql = "SELECT * FROM contas WHERE id = ?"  # Monta a consulta SQL para buscar pelo id da conta
        cursor = conexao.execute(sql, (conta_id,))  # Executa a consulta passando o id como parâmetro
        return cursor.fetchone()  # Devolve a linha encontrada ou None se não existir
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados


def listar_contas_do_cliente(cliente_id):  # Devolve todas as contas de um cliente ordenadas pelo id
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Garante o fechamento da conexão após a consulta
        sql = "SELECT * FROM contas WHERE cliente_id = ? ORDER BY id"  # Monta a consulta SQL filtrando pelo cliente e ordenando por id
        cursor = conexao.execute(sql, (cliente_id,))  # Executa a consulta passando o id do cliente
        return cursor.fetchall()  # Devolve todas as contas encontradas para o cliente
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados


def alterar_tipo_conta(conta_id, novo_tipo):  # Altera o tipo de uma conta somente se ela estiver ativa
    if novo_tipo not in TIPOS_VALIDOS:  # Verifica se o novo tipo informado é permitido
        return False  # Devolve falso quando o tipo é inválido
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Garante o fechamento da conexão após a atualização
        sql = "UPDATE contas SET tipo = ? WHERE id = ? AND status = ?"  # Monta o comando SQL para atualizar apenas conta ativa
        cursor = conexao.execute(sql, (novo_tipo, conta_id, "ativa"))  # Executa a atualização passando os parâmetros com segurança
        conexao.commit()  # Confirma a alteração no banco de dados
        return cursor.rowcount > 0  # Devolve verdadeiro se alterou alguma conta ou falso caso contrário
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados


def encerrar_conta(conta_id):  # Altera o status de uma conta para encerrada se ela existir, estiver ativa e tiver saldo zerado
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Garante o fechamento da conexão ao final da operação
        sql_busca = "SELECT status, saldo_centavos FROM contas WHERE id = ?"  # Monta consulta para verificar status e saldo da conta
        conta = conexao.execute(sql_busca, (conta_id,)).fetchone()  # Busca os dados atuais da conta pelo id
        if conta is None:  # Verifica se a conta não foi encontrada no banco
            return (False, "Conta não encontrada.")  # Devolve falso com a mensagem de conta inexistente
        if conta["status"] == "encerrada":  # Verifica se a conta já foi encerrada anteriormente
            return (False, "Esta conta já está encerrada.")  # Devolve falso avisando que já está encerrada
        if conta["saldo_centavos"] != 0:  # Verifica se ainda existe saldo diferente de zero na conta
            return (False, "Só é possível encerrar uma conta com saldo zerado.")  # Devolve falso avisando que o saldo precisa estar zerado
        sql_encerrar = "UPDATE contas SET status = ? WHERE id = ?"  # Monta comando SQL para mudar o status para encerrada
        conexao.execute(sql_encerrar, ("encerrada", conta_id))  # Atualiza o status da conta sem apagar o registro
        conexao.commit()  # Confirma o encerramento no banco de dados
        return (True, "Conta encerrada com sucesso.")  # Devolve verdadeiro com a mensagem de sucesso
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados
