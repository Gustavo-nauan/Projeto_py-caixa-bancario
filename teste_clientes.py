from app.database import criar_tabelas  # Importa a função que cria as tabelas do banco de dados
from app.seguranca import gerar_hash_senha, verificar_senha  # Importa as funções de proteção e verificação de senha
from app.clientes import (  # Importa as funções de CRUD de clientes
    atualizar_cliente,  # Função para alterar os dados de um cliente
    criar_cliente,  # Função para cadastrar um novo cliente
    excluir_cliente,  # Função para excluir um cliente sem contas
    listar_clientes,  # Função para listar todos os clientes cadastrados
)  # Fecha o bloco de importação das funções de clientes

criar_tabelas()  # Garante que as tabelas do banco estejam criadas antes dos testes

hash_1 = gerar_hash_senha("Senha@123")  # Gera o primeiro hash da senha de teste
hash_2 = gerar_hash_senha("Senha@123")  # Gera um segundo hash para a mesma senha
print("Hash 1:", hash_1)  # Mostra o primeiro hash gerado
print("Hash 2:", hash_2)  # Mostra o segundo hash gerado
print("Hashes são diferentes?", hash_1 != hash_2)  # Confirma que os dois hashes gerados são diferentes por causa do sal
print("Senha correta aceita?", verificar_senha("Senha@123", hash_1))  # Confirma que a senha correta devolve verdadeiro
print("Senha errada aceita?", verificar_senha("Errada@123", hash_1))  # Confirma que uma senha incorreta devolve falso

cliente_id = criar_cliente("Maria Silva", "12345678901", hash_1, "1995-05-10", "11999990000", "maria@email.com")  # Cadastra a cliente Maria Silva no banco
print("ID do cliente criado:", cliente_id)  # Mostra o id devolvido no cadastro da cliente

resultado_repetido = criar_cliente("Maria Silva", "12345678901", hash_2)  # Tenta cadastrar outro cliente com o mesmo CPF
print("Cadastro com CPF repetido:", resultado_repetido)  # Mostra que CPF duplicado devolve None

clientes = listar_clientes()  # Busca todos os clientes cadastrados ordenados por nome
print("Lista de clientes:")  # Exibe o cabeçalho da listagem de clientes
for cliente in clientes:  # Percorre cada cliente devolvido pelo banco
    print(cliente["id"], "-", cliente["nome"], "-", cliente["cpf"], "-", cliente["telefone"])  # Mostra os principais dados do cliente

atualizou = atualizar_cliente(cliente_id, "Maria Silva", "11988887777", "maria@email.com")  # Atualiza o telefone da cliente cadastrada
print("Telefone atualizado?", atualizou)  # Mostra se a atualização de telefone deu certo

excluiu = excluir_cliente(cliente_id)  # Tenta excluir a cliente cadastrada no teste
print("Cliente excluído?", excluiu)  # Mostra se a exclusão da cliente foi realizada
