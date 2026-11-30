from app.database import criar_tabelas  # Importa a função que cria as tabelas do banco de dados
from app.seguranca import gerar_hash_senha  # Importa a função que gera o hash da senha
from app.clientes import buscar_cliente_por_cpf, criar_cliente  # Importa funções para buscar ou criar o cliente de teste
from app.contas import (  # Importa as funções de CRUD de contas
    abrir_conta,  # Função para abrir uma nova conta bancária
    alterar_tipo_conta,  # Função para mudar o tipo de uma conta ativa
    encerrar_conta,  # Função para encerrar uma conta com saldo zerado
    listar_contas_do_cliente,  # Função para listar as contas de um cliente
)  # Fecha o bloco de importação das funções de contas

criar_tabelas()  # Garante que as tabelas do banco estejam criadas antes dos testes

cliente = buscar_cliente_por_cpf("12345678901")  # Procura o cliente de CPF 12345678901 no banco
if cliente is None:  # Verifica se o cliente ainda não está cadastrado
    senha_hash = gerar_hash_senha("Senha@123")  # Gera o hash da senha para cadastrar o cliente
    cliente_id = criar_cliente("Maria Silva", "12345678901", senha_hash, "1995-05-10", "11999990000", "maria@email.com")  # Cadastra o cliente no banco
else:  # Caso o cliente já exista no banco de dados
    cliente_id = cliente["id"]  # Aproveita o id do cliente já encontrado

print("ID do cliente usado no teste:", cliente_id)  # Mostra o id do cliente que receberá a conta

resultado_conta = abrir_conta(cliente_id, "corrente")  # Abre uma nova conta do tipo corrente para o cliente
conta_id = resultado_conta[0]  # Guarda o id da conta recém-criada
numero_conta = resultado_conta[1]  # Guarda o número sorteado da conta recém-criada
print("Conta corrente aberta - Número:", numero_conta)  # Mostra o número da conta aberta

resultado_invalido = abrir_conta(cliente_id, "ouro")  # Tenta abrir uma conta com um tipo que não existe
print("Abertura de conta tipo ouro:", resultado_invalido)  # Mostra que tipo inválido devolve None

alterou = alterar_tipo_conta(conta_id, "poupanca")  # Altera o tipo da conta ativa para poupanca
print("Tipo alterado para poupanca?", alterou)  # Mostra se a mudança de tipo deu certo

contas = listar_contas_do_cliente(cliente_id)  # Busca todas as contas do cliente ordenadas por id
print("Contas do cliente:")  # Exibe o cabeçalho da listagem de contas
for conta in contas:  # Percorre cada conta encontrada para o cliente
    print(conta["id"], "-", conta["numero"], "-", conta["tipo"], "-", conta["status"], "-", conta["saldo_centavos"])  # Mostra os dados da conta

primeiro_encerramento = encerrar_conta(conta_id)  # Tenta encerrar a conta pela primeira vez
print("Primeiro encerramento:", primeiro_encerramento)  # Mostra o resultado positivo do primeiro encerramento

segundo_encerramento = encerrar_conta(conta_id)  # Tenta encerrar a mesma conta pela segunda vez
print("Segundo encerramento:", segundo_encerramento)  # Mostra o resultado negativo avisando que já está encerrada
