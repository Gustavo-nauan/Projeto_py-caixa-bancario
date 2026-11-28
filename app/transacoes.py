from app.database import conectar  # Importa a função que abre conexão com o banco de dados
from app.validacoes import (  # Importa as validações de regras bancárias
    validar_conta_ativa,  # Verifica se a conta está com status ativa
    validar_limite_saque,  # Verifica se o saque respeita o limite por operação
    validar_saldo_suficiente,  # Verifica se a conta tem saldo para a operação
    validar_transferencia,  # Verifica se origem e destino são diferentes e se o destino está ativo
)  # Fecha o bloco de importação das validações


def ler_conta(conexao, conta_id):  # Busca os dados de uma conta usando uma conexão já aberta
    sql = "SELECT * FROM contas WHERE id = ?"  # Monta a consulta SQL para buscar a conta pelo id
    cursor = conexao.execute(sql, (conta_id,))  # Executa a consulta passando o id da conta como parâmetro
    return cursor.fetchone()  # Devolve a linha da conta encontrada ou None


def registrar_transacao(conexao, conta_id, tipo, valor_centavos, saldo_apos_centavos, conta_destino_id=None):  # Grava uma transação no histórico usando a conexão aberta
    sql = "INSERT INTO transacoes (conta_id, tipo, valor_centavos, saldo_apos_centavos, conta_destino_id) VALUES (?, ?, ?, ?, ?)"  # Monta o comando SQL de inserção na tabela transacoes
    dados = (conta_id, tipo, valor_centavos, saldo_apos_centavos, conta_destino_id)  # Agrupa os dados da transação em uma tupla
    conexao.execute(sql, dados)  # Executa o INSERT sem dar commit nem fechar a conexão


def depositar(conta_id, valor_centavos):  # Realiza um depósito em uma conta ativa e registra a transação
    if valor_centavos <= 0:  # Verifica se o valor do depósito é zero ou negativo
        return (False, "O valor deve ser maior que zero.")  # Impede depósito com valor inválido
    conexao = conectar()  # Abre uma única conexão com o banco de dados
    try:  # Garante que a conexão será fechada ao final da função
        conta = ler_conta(conexao, conta_id)  # Busca os dados atuais da conta
        if conta is None:  # Verifica se a conta informada não existe
            return (False, "Conta não encontrada.")  # Devolve erro quando a conta não é encontrada
        if not validar_conta_ativa(conta["status"]):  # Confere se a conta está ativa para receber depósito
            return (False, "Operação não realizada.")  # Devolve erro padrão após a validação imprimir o motivo
        novo_saldo = conta["saldo_centavos"] + valor_centavos  # Soma o valor depositado ao saldo atual da conta
        sql_saldo = "UPDATE contas SET saldo_centavos = ? WHERE id = ?"  # Monta o comando SQL para atualizar o saldo
        conexao.execute(sql_saldo, (novo_saldo, conta_id))  # Atualiza o saldo da conta no banco
        registrar_transacao(conexao, conta_id, "deposito", valor_centavos, novo_saldo)  # Registra a operação de depósito no extrato
        conexao.commit()  # Salva o novo saldo e o registro de transação juntos no banco
        return (True, "Depósito realizado com sucesso.")  # Devolve sucesso ao concluir o depósito
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados


def sacar(conta_id, valor_centavos):  # Realiza um saque validando status, limite e saldo e registra a transação
    if valor_centavos <= 0:  # Verifica se o valor do saque é zero ou negativo
        return (False, "O valor deve ser maior que zero.")  # Impede saque com valor inválido
    conexao = conectar()  # Abre uma única conexão com o banco de dados
    try:  # Garante que a conexão será fechada ao final da função
        conta = ler_conta(conexao, conta_id)  # Busca os dados atuais da conta
        if conta is None:  # Verifica se a conta informada não existe
            return (False, "Conta não encontrada.")  # Devolve erro quando a conta não é encontrada
        if not validar_conta_ativa(conta["status"]):  # Confere se a conta está ativa
            return (False, "Operação não realizada.")  # Devolve erro padrão após a validação imprimir o motivo
        if not validar_limite_saque(valor_centavos):  # Confere se o valor não ultrapassa o limite por saque
            return (False, "Operação não realizada.")  # Devolve erro padrão após a validação imprimir o motivo
        if not validar_saldo_suficiente(conta["saldo_centavos"], valor_centavos):  # Confere se a conta possui saldo suficiente
            return (False, "Operação não realizada.")  # Devolve erro padrão após a validação imprimir o motivo
        novo_saldo = conta["saldo_centavos"] - valor_centavos  # Subtrai o valor sacado do saldo atual da conta
        sql_saldo = "UPDATE contas SET saldo_centavos = ? WHERE id = ?"  # Monta o comando SQL para atualizar o saldo
        conexao.execute(sql_saldo, (novo_saldo, conta_id))  # Atualiza o saldo da conta no banco
        registrar_transacao(conexao, conta_id, "saque", valor_centavos, novo_saldo)  # Registra a operação de saque no extrato
        conexao.commit()  # Salva o novo saldo e o registro de transação juntos no banco
        return (True, "Saque realizado com sucesso.")  # Devolve sucesso ao concluir o saque
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados


def transferir(conta_origem_id, conta_destino_id, valor_centavos):  # Transfere um valor entre duas contas de forma segura com rollback em caso de erro
    if valor_centavos <= 0:  # Verifica se o valor da transferência é zero ou negativo
        return (False, "O valor deve ser maior que zero.")  # Impede transferência com valor inválido
    conexao = conectar()  # Abre uma única conexão para toda a transferência
    try:  # Garante que a conexão será fechada ao final da função
        conta_origem = ler_conta(conexao, conta_origem_id)  # Busca os dados da conta de origem
        conta_destino = ler_conta(conexao, conta_destino_id)  # Busca os dados da conta de destino
        if conta_origem is None or conta_destino is None:  # Verifica se alguma das duas contas não existe
            return (False, "Conta não encontrada.")  # Devolve erro quando origem ou destino não existe
        if not validar_transferencia(conta_origem_id, conta_destino_id, conta_destino["status"]):  # Valida destino diferente da origem e destino ativo
            return (False, "Operação não realizada.")  # Devolve erro padrão após a validação imprimir o motivo
        if not validar_conta_ativa(conta_origem["status"]):  # Confere se a conta de origem está ativa
            return (False, "Operação não realizada.")  # Devolve erro padrão após a validação imprimir o motivo
        if not validar_saldo_suficiente(conta_origem["saldo_centavos"], valor_centavos):  # Confere se a origem tem saldo suficiente
            return (False, "Operação não realizada.")  # Devolve erro padrão após a validação imprimir o motivo
        try:  # Protege as alterações no banco para desfazer tudo se ocorrer algum erro
            novo_saldo_origem = conta_origem["saldo_centavos"] - valor_centavos  # Calcula o novo saldo da conta de origem
            novo_saldo_destino = conta_destino["saldo_centavos"] + valor_centavos  # Calcula o novo saldo da conta de destino
            sql_saldo = "UPDATE contas SET saldo_centavos = ? WHERE id = ?"  # Monta o comando SQL para atualizar o saldo de uma conta
            conexao.execute(sql_saldo, (novo_saldo_origem, conta_origem_id))  # Subtrai o valor do saldo da conta de origem
            conexao.execute(sql_saldo, (novo_saldo_destino, conta_destino_id))  # Soma o valor ao saldo da conta de destino
            registrar_transacao(conexao, conta_origem_id, "transferencia_enviada", valor_centavos, novo_saldo_origem, conta_destino_id)  # Registra a saída na conta de origem apontando o destino
            registrar_transacao(conexao, conta_destino_id, "transferencia_recebida", valor_centavos, novo_saldo_destino, None)  # Registra a entrada na conta de destino
            conexao.commit()  # Confirma todas as alterações da transferência em um único commit
            return (True, "Transferência realizada com sucesso.")  # Devolve sucesso ao concluir a transferência
        except Exception:  # Captura qualquer erro durante a gravação da transferência
            conexao.rollback()  # Desfaz todas as alterações feitas antes do erro
            return (False, "Erro ao realizar a transferência. Nenhum valor foi alterado.")  # Informa que nada foi alterado
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados


def consultar_saldo(conta_id):  # Consulta e devolve o saldo atual da conta em centavos ou None se não existir
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Garante que a conexão será fechada após a consulta
        conta = ler_conta(conexao, conta_id)  # Busca os dados da conta pelo id
        if conta is None:  # Verifica se a conta não foi encontrada
            return None  # Devolve None quando a conta não existe
        return conta["saldo_centavos"]  # Devolve o saldo inteiro em centavos da conta
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados


def listar_extrato(conta_id):  # Devolve todas as transações de uma conta em ordem cronológica
    conexao = conectar()  # Abre uma conexão com o banco de dados
    try:  # Garante que a conexão será fechada após a consulta
        sql = "SELECT * FROM transacoes WHERE conta_id = ? ORDER BY id"  # Monta a consulta SQL ordenando do primeiro ao último registro
        cursor = conexao.execute(sql, (conta_id,))  # Executa a consulta passando o id da conta
        return cursor.fetchall()  # Devolve todas as linhas do extrato encontradas
    finally:  # Bloco executado sempre ao final da função
        conexao.close()  # Fecha a conexão com o banco de dados
