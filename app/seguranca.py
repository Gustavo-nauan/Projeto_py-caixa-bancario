import hashlib  # Importa funções de resumo criptográfico como PBKDF2 com SHA-256
import hmac  # Importa função de comparação segura contra ataques de tempo
import os  # Importa função para gerar bytes aleatórios seguros

ITERACOES = 100000  # Define a quantidade de repetições usadas no cálculo do hash


def gerar_hash_senha(senha):  # Gera um hash seguro com sal aleatório para guardar a senha
    sal = os.urandom(16)  # Sorteia 16 bytes aleatórios para usar como sal único
    senha_em_bytes = senha.encode("utf-8")  # Converte o texto da senha para bytes em UTF-8
    hash_em_bytes = hashlib.pbkdf2_hmac("sha256", senha_em_bytes, sal, ITERACOES)  # Calcula o hash PBKDF2 com SHA-256
    sal_hex = sal.hex()  # Transforma os bytes do sal em texto hexadecimal
    hash_hex = hash_em_bytes.hex()  # Transforma os bytes do hash em texto hexadecimal
    return sal_hex + "$" + hash_hex  # Junta o sal e o hash separados por cifrão e devolve o resultado


def verificar_senha(senha, senha_hash):  # Verifica se uma senha digitada corresponde ao hash salvo
    if "$" not in senha_hash:  # Confere se o texto guardado contém o separador esperado
        return False  # Devolve falso quando o formato do hash salvo é inválido
    partes = senha_hash.split("$")  # Separa o sal e o hash usando o cifrão
    if len(partes) != 2:  # Confere se existem exatamente duas partes após a separação
        return False  # Devolve falso quando o formato não tem sal e hash
    sal_hex = partes[0]  # Pega a primeira parte correspondente ao sal em hexadecimal
    hash_guardado = partes[1]  # Pega a segunda parte correspondente ao hash salvo
    try:  # Trata erro caso o sal guardado não seja um texto hexadecimal válido
        sal = bytes.fromhex(sal_hex)  # Converte o sal de texto hexadecimal de volta para bytes
    except ValueError:  # Captura erro de conversão hexadecimal inválida
        return False  # Devolve falso se o sal não puder ser convertido
    senha_em_bytes = senha.encode("utf-8")  # Converte a senha digitada para bytes em UTF-8
    hash_calculado = hashlib.pbkdf2_hmac("sha256", senha_em_bytes, sal, ITERACOES)  # Refaz o cálculo do hash com o mesmo sal
    return hmac.compare_digest(hash_calculado.hex(), hash_guardado)  # Compara os hashes de forma segura e devolve verdadeiro ou falso
