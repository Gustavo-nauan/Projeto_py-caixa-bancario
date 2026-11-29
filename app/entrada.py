def ler_texto_obrigatorio(mensagem):  # Lê um texto do usuário repetindo até não ficar vazio
    while True:  # Mantém a leitura em repetição até receber um texto preenchido
        texto = input(mensagem).strip()  # Lê a entrada removendo espaços no início e no fim
        if texto != "":  # Verifica se o usuário digitou algum conteúdo
            return texto  # Devolve o texto válido digitado
        print("Este campo é obrigatório.")  # Avisa que o campo não pode ficar em branco


def ler_texto_opcional(mensagem):  # Lê um texto opcional devolvendo None se ficar vazio
    texto = input(mensagem).strip()  # Lê a entrada removendo espaços no início e no fim
    if texto == "":  # Verifica se o usuário apenas apertou Enter
        return None  # Devolve None indicando que o campo foi pulado
    return texto  # Devolve o texto preenchido sem espaços nas pontas


def confirmar(mensagem):  # Faz uma pergunta de confirmação e devolve verdadeiro ou falso
    resposta = input(mensagem + " (s/n): ").strip().lower()  # Lê a resposta removendo espaços e passando para minúsculas
    if resposta == "s" or resposta == "sim":  # Confere se o usuário confirmou com s ou sim
        return True  # Devolve verdadeiro quando o usuário confirma
    return False  # Devolve falso para qualquer outra resposta


def ler_tipo_conta():  # Exibe os tipos disponíveis e devolve corrente ou poupanca
    while True:  # Repete até o usuário escolher uma das duas opções válidas
        print("1. Conta corrente")  # Mostra a opção de conta corrente
        print("2. Conta poupança")  # Mostra a opção de conta poupança
        opcao = input("Escolha o tipo da conta: ").strip()  # Lê a escolha digitada removendo espaços nas pontas
        if opcao == "1":  # Verifica se o usuário escolheu conta corrente
            return "corrente"  # Devolve o texto padrão de conta corrente
        elif opcao == "2":  # Verifica se o usuário escolheu conta poupança
            return "poupanca"  # Devolve o texto padrão de conta poupança
        else:  # Trata qualquer digitação diferente de 1 ou 2
            print("Opção inválida. Digite 1 ou 2.")  # Informa que a escolha é inválida
