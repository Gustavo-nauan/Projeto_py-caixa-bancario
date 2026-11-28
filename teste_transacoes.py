from app.database import criar_tabelas  # Importa a função que cria as tabelas do banco de dados
from app.seguranca import gerar_hash_senha  # Importa a função que gera o hash seguro da senha
from app.clientes import buscar_cliente_por_cpf, criar_cliente  # Importa funções para buscar e cadastrar cliente
from app.contas import abrir_conta, encerrar_conta  # Importa funções para abrir e encerrar contas
from app.formatacao import formatar_dinheiro  # Importa a função que formata centavos em reais
from app.transacoes import (  # Importa todas as operações financeiras da etapa 5
    consultar_saldo,  # Função para consultar o saldo em centavos
    depositar,  # Função para realizar depósitos
    listar_extrato,  # Função para listar o histórico de transações da conta
    sacar,  # Função para realizar saques
    transferir,  # Função para transferir valores entre contas
)  # Fecha o bloco de importação das funções de transações

criar_tabelas()  # Garante que todas as tabelas estejam criadas no banco de dados

cliente = buscar_cliente_por_cpf("98765432100")  # Procura o cliente de teste pelo CPF
if cliente is None:  # Verifica se o cliente ainda não foi cadastrado
    senha_hash = gerar_hash_senha("Senha@123")  # Gera o hash da senha padrão de teste
    cliente_id = criar_cliente("Cliente Transações", "98765432100", senha_hash)  # Cadastra o cliente no banco de dados
else:  # Caso o cliente já esteja cadastrado em uma execução anterior
    cliente_id = cliente["id"]  # Aproveita o id do cliente já existente

conta_a = abrir_conta(cliente_id, "corrente")  # Abre uma nova conta corrente A com saldo zero
conta_b = abrir_conta(cliente_id, "corrente")  # Abre uma nova conta corrente B com saldo zero
conta_c = abrir_conta(cliente_id, "corrente")  # Abre uma nova conta corrente C com saldo zero
conta_a_id = conta_a[0]  # Guarda o id da conta A
conta_b_id = conta_b[0]  # Guarda o id da conta B
conta_c_id = conta_c[0]  # Guarda o id da conta C
print("Contas abertas - A:", conta_a[1], "| B:", conta_b[1], "| C:", conta_c[1])  # Mostra os números das três contas criadas

resultado_a = depositar(conta_a_id, 100000)  # Passo a: deposita R$ 1.000,00 na conta A
print("a) Depositar R$ 1.000,00 em A:", resultado_a, "| Saldo A:", formatar_dinheiro(consultar_saldo(conta_a_id)))  # Mostra o resultado e o saldo de A

resultado_b = depositar(conta_a_id, 50000)  # Passo b: deposita R$ 500,00 na conta A
print("b) Depositar R$ 500,00 em A:", resultado_b, "| Saldo A:", formatar_dinheiro(consultar_saldo(conta_a_id)))  # Mostra o resultado e o saldo de A

resultado_c = sacar(conta_a_id, 20000)  # Passo c: saca R$ 200,00 da conta A
print("c) Sacar R$ 200,00 de A:", resultado_c, "| Saldo A:", formatar_dinheiro(consultar_saldo(conta_a_id)))  # Mostra o resultado e o saldo de A

resultado_d = sacar(conta_a_id, 150000)  # Passo d: tenta sacar R$ 1.500,00 de A (deve falhar por saldo insuficiente)
print("d) Sacar R$ 1.500,00 de A (esperado falhar):", resultado_d, "| Saldo A:", formatar_dinheiro(consultar_saldo(conta_a_id)))  # Mostra a falha e o saldo inalterado de A

resultado_e = depositar(conta_a_id, 300000)  # Passo e: deposita R$ 3.000,00 na conta A
print("e) Depositar R$ 3.000,00 em A:", resultado_e, "| Saldo A:", formatar_dinheiro(consultar_saldo(conta_a_id)))  # Mostra o resultado e o saldo de A

resultado_f = sacar(conta_a_id, 250000)  # Passo f: tenta sacar R$ 2.500,00 de A (deve falhar por limite de saque)
print("f) Sacar R$ 2.500,00 de A (esperado falhar):", resultado_f, "| Saldo A:", formatar_dinheiro(consultar_saldo(conta_a_id)))  # Mostra a falha e o saldo inalterado de A

resultado_g = sacar(conta_a_id, 200000)  # Passo g: saca R$ 2.000,00 de A (exatamente o limite permitido)
print("g) Sacar R$ 2.000,00 de A (no limite):", resultado_g, "| Saldo A:", formatar_dinheiro(consultar_saldo(conta_a_id)))  # Mostra o sucesso e o novo saldo de A

soma_antes = consultar_saldo(conta_a_id) + consultar_saldo(conta_b_id)  # Calcula a soma dos saldos de A e B antes da transferência
resultado_h = transferir(conta_a_id, conta_b_id, 30000)  # Passo h: transfere R$ 300,00 da conta A para a conta B
soma_depois = consultar_saldo(conta_a_id) + consultar_saldo(conta_b_id)  # Calcula a soma dos saldos de A e B depois da transferência
print("h) Transferir R$ 300,00 de A para B:", resultado_h, "| Saldo A:", formatar_dinheiro(consultar_saldo(conta_a_id)))  # Mostra o resultado e o saldo de A
print("   Soma A + B antes:", formatar_dinheiro(soma_antes), "| Soma A + B depois:", formatar_dinheiro(soma_depois))  # Confirma que a soma total dos saldos não mudou

resultado_i = transferir(conta_a_id, conta_a_id, 10000)  # Passo i: tenta transferir de A para a própria conta A (deve falhar)
print("i) Transferir de A para A (esperado falhar):", resultado_i, "| Saldo A:", formatar_dinheiro(consultar_saldo(conta_a_id)))  # Mostra a falha e o saldo inalterado de A

resultado_j = transferir(conta_a_id, conta_b_id, 9999900)  # Passo j: tenta transferir R$ 99.999,00 de A para B (deve falhar por saldo insuficiente)
print("j) Transferir R$ 99.999,00 de A para B (esperado falhar):", resultado_j, "| Saldo A:", formatar_dinheiro(consultar_saldo(conta_a_id)), "| Saldo B:", formatar_dinheiro(consultar_saldo(conta_b_id)))  # Confirma que os saldos de A e B não mudaram

resultado_encerrar_c = encerrar_conta(conta_c_id)  # Passo k: encerra a conta C que está com saldo zerado
print("k) Encerrar conta C:", resultado_encerrar_c)  # Mostra o resultado do encerramento da conta C
resultado_dep_c = depositar(conta_c_id, 10000)  # Tenta depositar R$ 100,00 na conta C encerrada (deve falhar)
print("   Depositar em C encerrada (esperado falhar):", resultado_dep_c, "| Saldo C:", formatar_dinheiro(consultar_saldo(conta_c_id)))  # Mostra a falha e o saldo zerado de C
resultado_transf_c = transferir(conta_a_id, conta_c_id, 10000)  # Tenta transferir R$ 100,00 de A para C encerrada (deve falhar)
print("   Transferir de A para C encerrada (esperado falhar):", resultado_transf_c, "| Saldo A:", formatar_dinheiro(consultar_saldo(conta_a_id)))  # Mostra a falha e o saldo inalterado de A

print("Saldos finais - A:", formatar_dinheiro(consultar_saldo(conta_a_id)), "| B:", formatar_dinheiro(consultar_saldo(conta_b_id)), "| C:", formatar_dinheiro(consultar_saldo(conta_c_id)))  # Mostra o resumo dos saldos finais das três contas

print("=== Extrato da Conta A ===")  # Exibe o título do extrato da conta A
extrato_a = listar_extrato(conta_a_id)  # Busca todas as transações registradas da conta A
for item in extrato_a:  # Percorre cada transação do extrato da conta A
    print(item["id"], "-", item["tipo"], "-", formatar_dinheiro(item["valor_centavos"]), "-", formatar_dinheiro(item["saldo_apos_centavos"]))  # Imprime a linha formatada da transação

print("=== Extrato da Conta B ===")  # Exibe o título do extrato da conta B
extrato_b = listar_extrato(conta_b_id)  # Busca todas as transações registradas da conta B
for item in extrato_b:  # Percorre cada transação do extrato da conta B
    print(item["id"], "-", item["tipo"], "-", formatar_dinheiro(item["valor_centavos"]), "-", formatar_dinheiro(item["saldo_apos_centavos"]))  # Imprime a linha formatada da transação
