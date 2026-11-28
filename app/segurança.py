import hashlib  # biblioteca com algoritmos de hash (embaralhamento irreversível)
import hmac  # biblioteca usada aqui para comparar hashes com segurança
import os  # biblioteca do sistema operacional, usada para gerar bytes aleatórios

ITERACOES = 100_000  # quantas vezes o algoritmo repete o cálculo (quanto mais, mais difícil de quebrar)


def gerar_hash_senha(senha):  # define a função que transforma a senha digitada em hash
    sal = os.urandom(16)  # gera 16 bytes aleatórios, o "sal", único para cada senha
    hash_bytes = hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), sal, ITERACOES)  # calcula o hash da senha misturada com o sal
    return sal.hex() + "$" + hash_bytes.hex()  # devolve "sal$hash" em texto, pronto para guardar no banco


def verificar_senha(senha, senha_hash):  # define a função que confere se a senha digitada bate com a guardada
    sal_hex, hash_guardado = senha_hash.split("$")  # separa o sal e o hash que estavam guardados no banco
    sal = bytes.fromhex(sal_hex)  # converte o sal de texto de volta para bytes
    hash_novo = hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), sal, ITERACOES).hex()  # refaz o cálculo com a senha digitada e o mesmo sal
    return hmac.compare_digest(hash_novo, hash_guardado)  # True se os dois hashes forem iguais, False se não