import sqlite3  # importado para poder capturar o erro sqlite3.IntegrityError (CPF repetido)
from app.database import conectar  # importa a função que abre a conexão com o banco


def criar_cliente(nome, cpf, senha_hash, data_nascimento=None, telefone=None, email=None):  # CREATE: cadastra um cliente novo
    conexao = conectar()  # abre a conexão com o banco
    try:  # tenta executar o cadastro
        cursor = conexao.execute(  # executa o comando SQL de inserção
            "INSERT INTO clientes (nome, cpf, senha_hash, data_nascimento, telefone, email) "  # colunas que serão preenchidas
            "VALUES (?, ?, ?, ?, ?, ?)",  # cada ? será trocado por um valor da tupla abaixo, na mesma ordem
            (nome, cpf, senha_hash, data_nascimento, telefone, email),  # valores enviados com segurança
        )
        conexao.commit()  # confirma e grava a alteração no banco
        return cursor.lastrowid  # devolve o id que o banco gerou para o novo cliente
    except sqlite3.IntegrityError:  # acontece se o CPF já existir (regra UNIQUE da tabela)
        return None  # devolve None para avisar quem chamou que o cadastro falhou
    finally:  # este bloco roda sempre, dando certo ou errado
        conexao.close()  # fecha a conexão


def buscar_cliente_por_cpf(cpf):  # READ: procura um cliente pelo CPF (usado no login)
    conexao = conectar()  # abre a conexão com o banco
    linha = conexao.execute("SELECT * FROM clientes WHERE cpf = ?", (cpf,)).fetchone()  # busca no máximo uma linha com esse CPF
    conexao.close()  # fecha a conexão
    return linha  # devolve a linha encontrada, ou None se não existir


def buscar_cliente_por_id(cliente_id):  # READ: procura um cliente pelo id
    conexao = conectar()  # abre a conexão com o banco
    linha = conexao.execute("SELECT * FROM clientes WHERE id = ?", (cliente_id,)).fetchone()  # busca no máximo uma linha com esse id
    conexao.close()  # fecha a conexão
    return linha  # devolve a linha encontrada, ou None se não existir


def listar_clientes():  # READ: lista todos os clientes cadastrados
    conexao = conectar()  # abre a conexão com o banco
    linhas = conexao.execute("SELECT * FROM clientes ORDER BY nome").fetchall()  # busca todos os clientes em ordem alfabética
    conexao.close()  # fecha a conexão
    return linhas  # devolve a lista de clientes (vazia se não houver nenhum)


def atualizar_cliente(cliente_id, nome, telefone, email):  # UPDATE: altera os dados de contato de um cliente
    conexao = conectar()  # abre a conexão com o banco
    cursor = conexao.execute(  # executa o comando SQL de atualização
        "UPDATE clientes SET nome = ?, telefone = ?, email = ? WHERE id = ?",  # troca esses três campos só do cliente indicado
        (nome, telefone, email, cliente_id),  # valores enviados com segurança
    )
    conexao.commit()  # confirma e grava a alteração
    alterou = cursor.rowcount > 0  # rowcount diz quantas linhas mudaram: maior que 0 significa que o cliente existia
    conexao.close()  # fecha a conexão
    return alterou  # devolve True se atualizou, False se o id não existe


def excluir_cliente(cliente_id):  # DELETE: remove um cliente, mas só se ele não tiver contas
    conexao = conectar()  # abre a conexão com o banco
    total_contas = conexao.execute(  # conta quantas contas pertencem a esse cliente
        "SELECT COUNT(*) FROM contas WHERE cliente_id = ?", (cliente_id,)  # comando de contagem filtrado pelo cliente
    ).fetchone()[0]  # pega o primeiro (e único) valor da linha de resultado
    if total_contas > 0:  # se o cliente tem alguma conta, não pode ser excluído
        conexao.close()  # fecha a conexão antes de sair
        return False  # devolve False para avisar que a exclusão foi bloqueada
    cursor = conexao.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))  # apaga o cliente indicado
    conexao.commit()  # confirma e grava a exclusão
    apagou = cursor.rowcount > 0  # True se alguma linha foi realmente apagada
    conexao.close()  # fecha a conexão
    return apagou  # devolve True se apagou, False se o id não existe