def formatar_dinheiro(valor_centavos):  # Converte um valor inteiro em centavos para texto no padrão brasileiro
    sinal = ""  # Começa sem sinal negativo para valores positivos ou zero
    if valor_centavos < 0:  # Verifica se o valor recebido é negativo
        sinal = "-"  # Guarda o sinal de menos para mostrar antes do valor
        valor_centavos = abs(valor_centavos)  # Usa o número positivo para separar reais e centavos
    reais = valor_centavos // 100  # Calcula a parte inteira em reais usando divisão inteira por 100
    centavos = valor_centavos % 100  # Calcula o resto da divisão por 100 para obter os centavos
    reais_formatados = f"{reais:,}".replace(",", ".")  # Formata os reais com separador de milhar usando ponto
    centavos_formatados = f"{centavos:02d}"  # Formata os centavos garantindo sempre dois dígitos
    return sinal + "R$ " + reais_formatados + "," + centavos_formatados  # Monta e devolve o valor formatado em reais
