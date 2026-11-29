from app.autenticacao import cadastrar_cliente_e_conta, fazer_login  # Importa os fluxos de cadastro e login
from app.database import criar_tabelas  # Importa a função que cria as tabelas do banco de dados
from app.menu_cliente import menu_cliente  # Importa o menu exibido após o login do cliente


def exibir_menu_principal():  # Exibe as opções do menu inicial e devolve a escolha do usuário
    print("=== Caixa Bancário ===")  # Mostra o título do sistema na tela
    print("1. Cadastrar cliente / abrir conta")  # Mostra a opção de cadastro de cliente e abertura de conta
    print("2. Acessar conta")  # Mostra a opção de acesso a uma conta existente
    print("0. Sair")  # Mostra a opção para encerrar o programa
    opcao = input("Escolha uma opção: ").strip()  # Lê a opção digitada removendo espaços nas pontas
    return opcao  # Devolve a opção escolhida para o fluxo principal


def main():  # Controla o laço principal do programa de caixa bancário
    criar_tabelas()  # Garante que as tabelas do banco existam antes de iniciar o menu
    while True:  # Mantém o menu ativo até o usuário escolher sair
        opcao = exibir_menu_principal()  # Mostra o menu e captura a opção digitada
        if opcao == "1":  # Verifica se o usuário escolheu cadastrar cliente ou abrir conta
            cadastrar_cliente_e_conta()  # Chama o fluxo de cadastro de cliente e abertura da primeira conta
        elif opcao == "2":  # Verifica se o usuário escolheu acessar conta
            cliente = fazer_login()  # Tenta autenticar o cliente por CPF e senha
            if cliente is not None:  # Verifica se o login foi bem-sucedido
                menu_cliente(cliente)  # Abre o menu do cliente autenticado
        elif opcao == "0":  # Verifica se o usuário escolheu sair do sistema
            print("Encerrando o sistema. Até logo!")  # Exibe a mensagem de despedida
            break  # Sai do laço infinito para finalizar o programa
        else:  # Trata qualquer texto diferente das opções válidas
            print("Opção inválida. Tente novamente.")  # Informa que a opção digitada não existe


if __name__ == "__main__":  # Garante que o programa só rode automaticamente quando este arquivo for executado direto
    main()  # Chama a função principal do sistema
