import string  # Importa conjuntos prontos de caracteres como pontuação
from decimal import Decimal, InvalidOperation  # Importa Decimal para cálculo exato de dinheiro e o erro de conversão

LIMITE_SAQUE_CENTAVOS = 200000  # Define o limite padrão de saque em R$ 2.000,00 (200000 centavos)


def obter_cpf(mensagem="Digite seu CPF (somente números): "):  # Pede e valida um CPF até ter 11 dígitos numéricos
    while True:  # Repete a leitura até o usuário informar um CPF válido
        entrada = input(mensagem).strip()  # Lê o CPF digitado removendo espaços nas pontas
        cpf = entrada.replace(".", "").replace("-", "")  # Remove pontos e traço caso o usuário digite formatado
        if len(cpf) == 11 and cpf.isdigit():  # Verifica se restaram exatamente 11 dígitos numéricos
            return cpf  # Devolve o CPF limpo contendo apenas números
        print("CPF inválido. Por favor, digite um CPF válido (11 dígitos).")  # Informa que o CPF digitado não é válido


def validar_senha(mensagem="Digite sua senha (OBS: Criar uma senha forte): "):  # Pede e valida uma senha forte com todos os critérios
    while True:  # Repete a leitura até a senha atender todos os requisitos
        senha = input(mensagem)  # Lê a senha digitada pelo usuário
        faltando = []  # Cria uma lista vazia para anotar os requisitos que ainda faltam
        if len(senha) < 8:  # Verifica se a senha tem menos de 8 caracteres
            faltando.append("mínimo de 8 caracteres")  # Adiciona o requisito de tamanho à lista de pendências
        if not any(c.isupper() for c in senha):  # Verifica se falta pelo menos uma letra maiúscula
            faltando.append("uma letra maiúscula")  # Adiciona o requisito de letra maiúscula à lista
        if not any(c.islower() for c in senha):  # Verifica se falta pelo menos uma letra minúscula
            faltando.append("uma letra minúscula")  # Adiciona o requisito de letra minúscula à lista
        if not any(c.isdigit() for c in senha):  # Verifica se falta pelo menos um número
            faltando.append("um número")  # Adiciona o requisito de número à lista
        if not any(c in string.punctuation for c in senha):  # Verifica se falta pelo menos um caractere especial
            faltando.append("um caractere especial")  # Adiciona o requisito de caractere especial à lista
        if len(faltando) == 0:  # Confere se nenhum requisito ficou faltando
            return senha  # Devolve a senha forte validada
        texto_faltando = ", ".join(faltando)  # Junta todos os requisitos que faltam separados por vírgula
        print("Senha inválida. Faltam: " + texto_faltando + ".")  # Mostra todos os requisitos ausentes em uma única mensagem


def obter_valor(mensagem="Digite o valor (ex: 150 ou 1.234,56): "):  # Pede um valor em reais e devolve em centavos inteiros
    while True:  # Repete a leitura até receber um valor financeiro válido
        texto = input(mensagem).strip()  # Lê o valor digitado removendo espaços nas pontas
        if "," in texto:  # Verifica se o usuário usou vírgula no formato brasileiro
            texto = texto.replace(".", "")  # Remove os pontos usados como separador de milhar
            texto = texto.replace(",", ".")  # Troca a vírgula por ponto para o padrão do Decimal
        try:  # Tenta converter o texto digitado em um número decimal exato
            valor = Decimal(texto)  # Converte o texto para o tipo Decimal
        except InvalidOperation:  # Captura o erro quando o texto não representa um número válido
            print("Valor inválido. Digite um número válido.")  # Informa que o texto não é um número
            continue  # Volta ao início do laço para pedir o valor novamente
        if not valor.is_finite():  # Verifica se o valor não é infinito ou indefinido (NaN)
            print("Valor inválido. O valor informado precisa ser um número finito.")  # Informa que o valor precisa ser finito
            continue  # Volta ao início do laço para pedir o valor novamente
        if valor <= 0:  # Verifica se o valor é zero ou negativo
            print("Valor inválido. O valor deve ser maior que zero.")  # Informa que o valor precisa ser positivo
            continue  # Volta ao início do laço para pedir o valor novamente
        casas_decimais = valor.as_tuple().exponent  # Obtém o expoente decimal que indica a quantidade de casas decimais
        if casas_decimais < -2:  # Verifica se o número tem mais de duas casas decimais
            print("Valor inválido. Informe no máximo duas casas decimais.")  # Informa o limite de duas casas decimais
            continue  # Volta ao início do laço para pedir o valor novamente
        valor_centavos = int(valor * 100)  # Multiplica por 100 e transforma o valor em centavos inteiros
        return valor_centavos  # Devolve o valor convertido em centavos


def validar_saldo_suficiente(saldo_centavos, valor_centavos):  # Verifica se o saldo da conta cobre o valor da operação
    if valor_centavos <= saldo_centavos:  # Confere se o valor desejado cabe no saldo atual
        return True  # Devolve verdadeiro quando há saldo suficiente
    print("Saldo insuficiente para essa operação.")  # Avisa que o saldo não é suficiente
    return False  # Devolve falso para impedir a operação


def validar_limite_saque(valor_centavos, limite_centavos=LIMITE_SAQUE_CENTAVOS):  # Verifica se o saque respeita o limite por operação
    if valor_centavos <= limite_centavos:  # Confere se o valor do saque não ultrapassa o limite permitido
        return True  # Devolve verdadeiro quando está dentro do limite
    print("Valor acima do limite de saque por operação.")  # Avisa que o valor passou do limite de saque
    return False  # Devolve falso para impedir o saque


def validar_conta_ativa(status):  # Verifica se o status da conta está ativo
    if status == "ativa":  # Confere se o texto do status é exatamente ativa
        return True  # Devolve verdadeiro quando a conta está ativa
    print("Conta não está ativa. Operação não permitida.")  # Avisa que a conta não pode ser usada
    return False  # Devolve falso para impedir a operação


def validar_transferencia(conta_origem_id, conta_destino_id, status_destino):  # Verifica se uma transferência entre contas é permitida
    if conta_origem_id == conta_destino_id:  # Confere se a conta de origem e a de destino são iguais
        print("A conta de destino deve ser diferente da conta de origem.")  # Avisa que não é possível transferir para a mesma conta
        return False  # Devolve falso quando origem e destino são a mesma conta
    return validar_conta_ativa(status_destino)  # Valida se a conta de destino está ativa e devolve o resultado
