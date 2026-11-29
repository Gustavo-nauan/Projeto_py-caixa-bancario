from app.clientes import (  # Importa funções de gerenciamento do cadastro do cliente
    atualizar_cliente,  # Atualiza nome, telefone e e-mail do cliente
    buscar_cliente_por_id,  # Recarrega os dados do cliente pelo id
    excluir_cliente,  # Exclui o cliente quando não há contas vinculadas
)  # Fecha o bloco de importação de clientes
from app.contas import (  # Importa funções de consulta e abertura de contas
    abrir_conta,  # Abre uma nova conta para o cliente
    buscar_conta_por_numero,  # Busca uma conta pelo número digitado
    listar_contas_do_cliente,  # Lista todas as contas pertencentes ao cliente
)  # Fecha o bloco de importação de contas
from app.entrada import confirmar, ler_texto_opcional, ler_tipo_conta  # Importa funções auxiliares de entrada
from app.formatacao import formatar_dinheiro  # Importa a formatação de valores em reais
from app.menu_conta import menu_conta  # Importa o menu de operações de uma conta


def listar_contas(cliente_id):  # Exibe todas as contas do cliente com número, tipo, status e saldo
    contas = listar_contas_do_cliente(cliente_id)  # Busca todas as contas do cliente no banco
    if len(contas) == 0:  # Verifica se o cliente ainda não possui nenhuma conta
        print("Você ainda não tem contas.")  # Informa que não há contas cadastradas
        return  # Encerra a listagem
    for conta in contas:  # Percorre cada conta encontrada para o cliente
        saldo_texto = formatar_dinheiro(conta["saldo_centavos"])  # Formata o saldo da conta em reais
        print("Número:", conta["numero"], "| Tipo:", conta["tipo"], "| Status:", conta["status"], "| Saldo:", saldo_texto)  # Exibe os dados da conta em uma linha


def abrir_nova_conta(cliente_id):  # Pergunta o tipo e abre uma nova conta para o cliente
    tipo = ler_tipo_conta()  # Pede ao usuário para escolher entre corrente e poupança
    resultado = abrir_conta(cliente_id, tipo)  # Abre a nova conta no banco de dados
    if resultado is None:  # Verifica se ocorreu erro ao abrir a conta
        print("Não foi possível abrir a conta.")  # Informa que a abertura falhou
        return  # Encerra a função
    print("Nova conta aberta com sucesso! Número:", resultado[1])  # Mostra o número gerado para a nova conta


def escolher_conta(cliente):  # Pede o número da conta, valida o dono e abre o menu da conta
    numero = input("Digite o número da conta: ").strip()  # Lê o número da conta removendo espaços nas pontas
    conta = buscar_conta_por_numero(numero)  # Procura a conta pelo número informado
    if conta is None or conta["cliente_id"] != cliente["id"]:  # Verifica se a conta não existe ou pertence a outro cliente
        print("Conta não encontrada para este cliente.")  # Impede o acesso a conta inexistente ou de terceiros
        return  # Encerra a escolha de conta
    menu_conta(conta["id"])  # Abre o menu de operações da conta escolhida


def atualizar_dados(cliente):  # Mostra os dados atuais e permite alterar nome, telefone e e-mail
    telefone_atual = cliente["telefone"]  # Pega o telefone atual salvo no cadastro
    if telefone_atual is None:  # Verifica se o telefone está vazio
        telefone_atual = "Não informado"  # Substitui None por texto amigável para exibição
    email_atual = cliente["email"]  # Pega o e-mail atual salvo no cadastro
    if email_atual is None:  # Verifica se o e-mail está vazio
        email_atual = "Não informado"  # Substitui None por texto amigável para exibição
    print("Dados atuais - Nome:", cliente["nome"], "| Telefone:", telefone_atual, "| E-mail:", email_atual)  # Mostra os dados atuais antes da edição
    novo_nome = ler_texto_opcional("Novo nome (Enter para manter): ")  # Lê um novo nome ou Enter para manter o atual
    if novo_nome is None:  # Verifica se o usuário manteve o nome anterior
        novo_nome = cliente["nome"]  # Preserva o nome atual do cliente
    novo_telefone = ler_texto_opcional("Novo telefone (Enter para manter): ")  # Lê um novo telefone ou Enter para manter
    if novo_telefone is None:  # Verifica se o usuário manteve o telefone anterior
        novo_telefone = cliente["telefone"]  # Preserva o telefone atual do cliente
    novo_email = ler_texto_opcional("Novo e-mail (Enter para manter): ")  # Lê um novo e-mail ou Enter para manter
    if novo_email is None:  # Verifica se o usuário manteve o e-mail anterior
        novo_email = cliente["email"]  # Preserva o e-mail atual do cliente
    atualizou = atualizar_cliente(cliente["id"], novo_nome, novo_telefone, novo_email)  # Salva os dados atualizados no banco
    if atualizou:  # Verifica se a atualização alterou o cadastro no banco
        print("Dados atualizados com sucesso.")  # Confirma a atualização dos dados
    else:  # Caso o cadastro não tenha sido atualizado
        print("Não foi possível atualizar os dados.")  # Informa que houve erro na atualização


def menu_cliente(cliente):  # Controla o menu principal do cliente após o login
    print("Bem-vindo(a), " + cliente["nome"] + "!")  # Exibe a mensagem de boas-vindas com o nome do cliente
    while True:  # Mantém o menu do cliente ativo até sair ou excluir o cadastro
        print("=== Menu do Cliente ===")  # Mostra o título do menu do cliente
        print("1. Minhas contas")  # Mostra a opção de listar contas
        print("2. Abrir nova conta")  # Mostra a opção de abrir outra conta
        print("3. Acessar uma conta")  # Mostra a opção de entrar em uma conta específica
        print("4. Atualizar meus dados")  # Mostra a opção de atualizar dados cadastrais
        print("5. Excluir meu cadastro")  # Mostra a opção de excluir o cadastro
        print("0. Sair da conta")  # Mostra a opção de encerrar a sessão do cliente
        opcao = input("Escolha uma opção: ").strip()  # Lê a opção escolhida removendo espaços nas pontas
        if opcao == "1":  # Trata a listagem de contas do cliente
            listar_contas(cliente["id"])  # Mostra todas as contas vinculadas ao cliente
        elif opcao == "2":  # Trata a abertura de uma nova conta
            abrir_nova_conta(cliente["id"])  # Executa o fluxo de abertura de conta
        elif opcao == "3":  # Trata o acesso a uma conta específica
            escolher_conta(cliente)  # Pede o número da conta e abre o menu da conta
        elif opcao == "4":  # Trata a atualização dos dados do cliente
            atualizar_dados(cliente)  # Executa o fluxo de atualização cadastral
            cliente = buscar_cliente_por_id(cliente["id"])  # Recarrega os dados atualizados do cliente do banco
        elif opcao == "5":  # Trata a exclusão do cadastro do cliente
            if confirmar("Tem certeza que deseja excluir seu cadastro?"):  # Pede confirmação antes de tentar excluir
                excluiu = excluir_cliente(cliente["id"])  # Tenta excluir o cliente no banco de dados
                if excluiu:  # Verifica se a exclusão foi concluída
                    print("Cadastro excluído com sucesso.")  # Confirma que o cadastro foi removido
                    return  # Sai do menu do cliente após excluir o cadastro
                else:  # Caso o cliente possua contas vinculadas
                    print("Não é possível excluir o cadastro: o cliente possui contas.")  # Explica por que o cadastro não foi excluído
        elif opcao == "0":  # Trata a saída da sessão do cliente
            print("Sessão encerrada.")  # Informa que o cliente saiu da conta
            break  # Sai do laço para voltar ao menu principal
        else:  # Trata qualquer opção não prevista no menu
            print("Opção inválida. Tente novamente.")  # Informa que a opção digitada é inválida
