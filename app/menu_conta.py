from app.clientes import buscar_cliente_por_id  # Importa a busca de cliente pelo id para exibir o titular
from app.contas import (  # Importa funções de consulta e alteração de contas
    alterar_tipo_conta,  # Altera o tipo de uma conta ativa
    buscar_conta_por_id,  # Busca uma conta pelo seu id
    buscar_conta_por_numero,  # Busca uma conta pelo seu número de 6 dígitos
    encerrar_conta,  # Encerra uma conta com saldo zerado
)  # Fecha o bloco de importação de contas
from app.entrada import confirmar, ler_tipo_conta  # Importa funções de confirmação e escolha de tipo de conta
from app.formatacao import formatar_dinheiro  # Importa a formatação de centavos para reais
from app.transacoes import (  # Importa as operações financeiras da conta
    consultar_saldo,  # Consulta o saldo atual em centavos
    depositar,  # Realiza um depósito na conta
    listar_extrato,  # Lista as transações da conta em ordem cronológica
    sacar,  # Realiza um saque na conta
    transferir,  # Transfere dinheiro entre duas contas
)  # Fecha o bloco de importação de transações
from app.validacoes import obter_valor  # Importa a leitura validada de valores em centavos


def nome_do_tipo(tipo):  # Converte o tipo técnico da transação em um nome legível para o usuário
    if tipo == "deposito":  # Verifica se a transação é um depósito
        return "Depósito"  # Devolve o nome formatado de depósito
    elif tipo == "saque":  # Verifica se a transação é um saque
        return "Saque"  # Devolve o nome formatado de saque
    elif tipo == "transferencia_enviada":  # Verifica se é uma transferência enviada
        return "Transferência enviada"  # Devolve o nome formatado de transferência enviada
    elif tipo == "transferencia_recebida":  # Verifica se é uma transferência recebida
        return "Transferência recebida"  # Devolve o nome formatado de transferência recebida
    return tipo  # Devolve o próprio texto caso seja outro tipo


def exibir_extrato(conta_id):  # Mostra todas as transações registradas na conta e o saldo atual
    extrato = listar_extrato(conta_id)  # Busca todas as transações da conta no banco
    if len(extrato) == 0:  # Verifica se a conta ainda não possui movimentações
        print("Nenhuma transação nesta conta.")  # Informa que o extrato está vazio
        return  # Encerra a exibição do extrato
    print("=== Extrato da Conta ===")  # Imprime o título do extrato
    print("Data | Tipo | Valor | Saldo após")  # Imprime o cabeçalho das colunas do extrato
    for item in extrato:  # Percorre cada transação em ordem cronológica
        tipo_bonito = nome_do_tipo(item["tipo"])  # Converte o tipo da transação para texto legível
        valor_formatado = formatar_dinheiro(item["valor_centavos"])  # Formata o valor movimentado em reais
        saldo_apos_formatado = formatar_dinheiro(item["saldo_apos_centavos"])  # Formata o saldo após a operação em reais
        print(item["criado_em"], "|", tipo_bonito, "|", valor_formatado, "|", saldo_apos_formatado)  # Mostra uma linha completa da transação
    saldo_atual = consultar_saldo(conta_id)  # Consulta o saldo atual da conta
    print("Saldo atual:", formatar_dinheiro(saldo_atual))  # Exibe o saldo atual formatado ao final do extrato


def menu_conta(conta_id):  # Controla o menu de operações de uma conta específica
    while True:  # Mantém o menu da conta ativo até o usuário voltar ou encerrar a conta
        conta = buscar_conta_por_id(conta_id)  # Relê os dados atualizados da conta a cada volta
        if conta is None:  # Verifica se a conta não foi encontrada
            print("Conta não encontrada.")  # Informa que a conta não existe
            return  # Sai do menu da conta
        print("=== Conta número " + conta["numero"] + " - " + conta["tipo"] + " - " + conta["status"] + " ===")  # Mostra o cabeçalho atualizado da conta
        print("1. Consultar saldo")  # Mostra a opção de consulta de saldo
        print("2. Depositar")  # Mostra a opção de depósito
        print("3. Sacar")  # Mostra a opção de saque
        print("4. Transferir")  # Mostra a opção de transferência
        print("5. Extrato")  # Mostra a opção de extrato
        print("6. Alterar tipo da conta")  # Mostra a opção de alterar o tipo da conta
        print("7. Encerrar conta")  # Mostra a opção de encerrar a conta
        print("0. Voltar")  # Mostra a opção para voltar ao menu do cliente
        opcao = input("Escolha uma opção: ").strip()  # Lê a opção escolhida removendo espaços nas pontas
        if opcao == "1":  # Trata a consulta de saldo
            saldo = consultar_saldo(conta_id)  # Busca o saldo atual em centavos
            print("Saldo atual:", formatar_dinheiro(saldo))  # Exibe o saldo formatado em reais
        elif opcao == "2":  # Trata a operação de depósito
            valor = obter_valor("Digite o valor do depósito: ")  # Lê e valida o valor em centavos
            sucesso, mensagem = depositar(conta_id, valor)  # Executa o depósito na conta
            print(mensagem)  # Mostra o resultado retornado pela operação
        elif opcao == "3":  # Trata a operação de saque
            valor = obter_valor("Digite o valor do saque: ")  # Lê e valida o valor em centavos
            sucesso, mensagem = sacar(conta_id, valor)  # Executa o saque na conta
            print(mensagem)  # Mostra o resultado retornado pela operação
        elif opcao == "4":  # Trata a operação de transferência
            numero_destino = input("Digite o número da conta de destino: ").strip()  # Pede o número da conta que vai receber
            conta_destino = buscar_conta_por_numero(numero_destino)  # Procura a conta de destino pelo número informado
            if conta_destino is None:  # Verifica se a conta de destino não existe
                print("Conta de destino não encontrada.")  # Informa que a conta informada não foi localizada
            else:  # Prossegue quando a conta de destino foi encontrada
                titular = buscar_cliente_por_id(conta_destino["cliente_id"])  # Busca o nome do titular da conta de destino
                print("Titular:", titular["nome"], "| Conta:", conta_destino["numero"])  # Mostra os dados do destinatário antes de pedir o valor
                valor = obter_valor("Digite o valor da transferência: ")  # Lê e valida o valor a transferir em centavos
                if confirmar("Confirmar transferência de " + formatar_dinheiro(valor) + " para " + titular["nome"] + "?"):  # Pede confirmação antes de transferir
                    sucesso, mensagem = transferir(conta_id, conta_destino["id"], valor)  # Executa a transferência entre as contas
                    print(mensagem)  # Mostra o resultado retornado pela transferência
                else:  # Caso o usuário desista na confirmação
                    print("Transferência cancelada.")  # Informa que a transferência foi cancelada
        elif opcao == "5":  # Trata a exibição do extrato
            exibir_extrato(conta_id)  # Mostra o histórico completo de transações da conta
        elif opcao == "6":  # Trata a alteração do tipo da conta
            novo_tipo = ler_tipo_conta()  # Pergunta qual será o novo tipo da conta
            alterou = alterar_tipo_conta(conta_id, novo_tipo)  # Tenta alterar o tipo da conta no banco
            if alterou:  # Verifica se a alteração foi realizada
                print("Tipo da conta alterado com sucesso.")  # Informa que o tipo foi atualizado
            else:  # Caso a alteração não tenha ocorrido
                print("Não foi possível alterar o tipo (a conta pode estar encerrada).")  # Explica o motivo da falha
        elif opcao == "7":  # Trata o encerramento da conta
            if confirmar("Tem certeza que deseja encerrar esta conta?"):  # Pede confirmação antes de encerrar
                sucesso, mensagem = encerrar_conta(conta_id)  # Tenta encerrar a conta no banco
                print(mensagem)  # Mostra o resultado retornado pelo encerramento
                if sucesso:  # Verifica se a conta foi encerrada com sucesso
                    return  # Sai do menu da conta após o encerramento
        elif opcao == "0":  # Trata o retorno ao menu anterior
            break  # Sai do laço para voltar ao menu do cliente
        else:  # Trata qualquer opção não prevista no menu
            print("Opção inválida. Tente novamente.")  # Informa que a opção digitada é inválida
