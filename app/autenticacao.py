from app.clientes import buscar_cliente_por_cpf, criar_cliente  # Importa funções de busca e criação de cliente
from app.contas import abrir_conta, buscar_conta_por_id  # Importa funções para abrir e consultar conta
from app.entrada import (  # Importa funções auxiliares de leitura de dados
    ler_texto_obrigatorio,  # Lê um texto obrigatório sem aceitar vazio
    ler_texto_opcional,  # Lê um texto opcional que aceita Enter vazio
    ler_tipo_conta,  # Lê a escolha do tipo de conta corrente ou poupanca
)  # Fecha o bloco de importação das funções de entrada
from app.seguranca import gerar_hash_senha, verificar_senha  # Importa funções de geração e verificação de hash de senha
from app.validacoes import obter_cpf, validar_senha  # Importa validações de CPF e senha forte


def cadastrar_cliente_e_conta():  # Executa o cadastro completo de um novo cliente e abre sua primeira conta
    nome = ler_texto_obrigatorio("Digite o nome completo: ")  # Solicita o nome obrigatório do cliente
    cpf = obter_cpf("Digite o CPF (somente números): ")  # Solicita e valida um CPF com 11 dígitos
    if buscar_cliente_por_cpf(cpf) is not None:  # Verifica se já existe cliente cadastrado com esse CPF
        print("Já existe um cliente cadastrado com esse CPF.")  # Informa que o CPF já está em uso
        return  # Encerra o fluxo de cadastro sem duplicar cliente
    data_nascimento = ler_texto_opcional("Digite a data de nascimento (DD/MM/AAAA, Enter para pular): ")  # Lê a data de nascimento opcional
    telefone = ler_texto_opcional("Digite o telefone (Enter para pular): ")  # Lê o telefone opcional
    email = ler_texto_opcional("Digite o e-mail (Enter para pular): ")  # Lê o e-mail opcional
    while True:  # Repete a criação da senha até a confirmação conferir
        senha = validar_senha()  # Pede e valida uma senha forte
        confirmacao = input("Confirme a senha: ")  # Pede que o usuário digite a senha novamente
        if senha == confirmacao:  # Verifica se as duas senhas digitadas são iguais
            break  # Sai do laço quando a senha foi confirmada corretamente
        print("As senhas não conferem. Tente novamente.")  # Avisa que as senhas digitadas são diferentes
    senha_hash = gerar_hash_senha(senha)  # Gera o hash seguro da senha antes de salvar no banco
    cliente_id = criar_cliente(nome, cpf, senha_hash, data_nascimento, telefone, email)  # Salva o novo cliente no banco de dados
    if cliente_id is None:  # Verifica se houve falha ao criar o cliente
        print("Não foi possível cadastrar o cliente.")  # Informa que o cadastro não pôde ser concluído
        return  # Encerra o fluxo sem tentar abrir conta
    tipo = ler_tipo_conta()  # Pergunta se a primeira conta será corrente ou poupança
    resultado_conta = abrir_conta(cliente_id, tipo)  # Abre a primeira conta vinculada ao cliente recém-criado
    if resultado_conta is None:  # Verifica se houve falha ao abrir a conta
        print("Cliente cadastrado, mas não foi possível abrir a conta.")  # Avisa sobre a falha na abertura da conta
        return  # Encerra o fluxo de cadastro
    conta_id = resultado_conta[0]  # Pega o id da conta recém-aberta
    numero_conta = resultado_conta[1]  # Pega o número de 6 dígitos da conta recém-aberta
    conta = buscar_conta_por_id(conta_id)  # Busca os dados completos da conta para obter a agência
    print("Cliente cadastrado com sucesso!")  # Confirma que o cliente foi cadastrado
    print("Agência:", conta["agencia"], "| Número:", numero_conta, "| Tipo:", conta["tipo"])  # Mostra os dados da conta aberta


def fazer_login():  # Autentica um cliente por CPF e senha com limite de 3 tentativas
    cpf = obter_cpf("Digite seu CPF (somente números): ")  # Solicita e valida o CPF para login
    cliente = buscar_cliente_por_cpf(cpf)  # Procura o cliente no banco de dados pelo CPF
    if cliente is None:  # Verifica se o CPF não foi encontrado no cadastro
        print("CPF não cadastrado. Faça o cadastro primeiro.")  # Orienta o usuário a se cadastrar antes
        return None  # Devolve None indicando que o login não foi feito
    for tentativa in range(3):  # Permite até 3 tentativas para acertar a senha
        senha = input("Digite sua senha: ")  # Lê a senha digitada pelo usuário
        if verificar_senha(senha, cliente["senha_hash"]):  # Confere se a senha corresponde ao hash salvo
            print("Login realizado com sucesso.")  # Informa que o acesso foi liberado
            return cliente  # Devolve a linha com os dados do cliente autenticado
        restantes = 2 - tentativa  # Calcula quantas tentativas ainda restam
        print("Senha incorreta. Tentativas restantes:", restantes)  # Informa erro de senha e tentativas restantes
    print("Número máximo de tentativas atingido.")  # Avisa que todas as tentativas foram esgotadas
    return None  # Devolve None indicando falha na autenticação
