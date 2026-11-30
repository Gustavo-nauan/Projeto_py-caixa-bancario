import contextlib
import io
import string
import tkinter as tk
from decimal import Decimal, InvalidOperation
from tkinter import messagebox, ttk

from app.clientes import (
    atualizar_cliente,
    buscar_cliente_por_cpf,
    buscar_cliente_por_id,
    criar_cliente,
    excluir_cliente,
)
from app.contas import (
    abrir_conta,
    alterar_tipo_conta,
    buscar_conta_por_id,
    buscar_conta_por_numero,
    encerrar_conta,
    listar_contas_do_cliente,
)
from app.database import criar_tabelas
from app.formatacao import formatar_dinheiro
from app.seguranca import gerar_hash_senha, verificar_senha
from app.transacoes import (
    consultar_saldo,
    depositar,
    listar_extrato,
    sacar,
    transferir,
)


def validar_cpf_texto(texto):
    """Limpa pontuação e valida se o CPF possui 11 dígitos numéricos."""
    cpf = texto.strip().replace(".", "").replace("-", "")
    if len(cpf) == 11 and cpf.isdigit():
        return cpf, None
    return None, "CPF inválido. Digite um CPF válido com 11 dígitos."


def validar_senha_forte(senha):
    """Valida os mesmos critérios de senha forte de app/validacoes.py."""
    faltando = []
    if len(senha) < 8:
        faltando.append("mínimo de 8 caracteres")
    if not any(c.isupper() for c in senha):
        faltando.append("uma letra maiúscula")
    if not any(c.islower() for c in senha):
        faltando.append("uma letra minúscula")
    if not any(c.isdigit() for c in senha):
        faltando.append("um número")
    if not any(c in string.punctuation for c in senha):
        faltando.append("um caractere especial")
    if not faltando:
        return True, None
    return False, "Senha inválida. Faltam: " + ", ".join(faltando) + "."


def converter_valor_centavos(texto):
    """Converte texto monetário (ex: 150 ou 1.234,56) para centavos inteiros."""
    texto = texto.strip()
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    try:
        valor = Decimal(texto)
    except InvalidOperation:
        return None, "Valor inválido. Digite um número válido (ex: 150 ou 1.234,56)."
    if not valor.is_finite():
        return None, "Valor inválido. O valor precisa ser um número finito."
    if valor <= 0:
        return None, "Valor inválido. O valor deve ser maior que zero."
    if valor.as_tuple().exponent < -2:
        return None, "Valor inválido. Informe no máximo duas casas decimais."
    return int(valor * 100), None


def executar_operacao_capturando_erro(funcao, *args):
    """Executa função de transação capturando mensagens impressas por app/validacoes.py."""
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        sucesso, mensagem = funcao(*args)
    detalhe = saida.getvalue().strip()
    if not sucesso and detalhe:
        return False, detalhe
    return sucesso, mensagem


def nome_do_tipo_transacao(tipo):
    """Converte o tipo técnico da transação para exibição amigável."""
    nomes = {
        "deposito": "Depósito",
        "saque": "Saque",
        "transferencia_enviada": "Transferência enviada",
        "transferencia_recebida": "Transferência recebida",
    }
    return nomes.get(tipo, tipo)


class CaixaBancarioApp(tk.Tk):
    """Janela principal do simulador de Caixa Bancário baseada nos módulos de app/."""

    def __init__(self):
        super().__init__()
        self.title("Caixa Bancário")
        self.geometry("760x560")
        self.minsize(700, 500)

        criar_tabelas()

        self.cliente_atual = None
        self.conta_atual_id = None
        self.tentativas_login = {}

        self.container = ttk.Frame(self, padding=16)
        self.container.pack(fill="both", expand=True)

        self.mostrar_login()

    def limpar_tela(self):
        """Remove os widgets da tela atual antes de desenhar a próxima."""
        for widget in self.container.winfo_children():
            widget.destroy()

    # ------------------------------------------------------------------
    # Tela de Login
    # ------------------------------------------------------------------
    def mostrar_login(self):
        self.limpar_tela()
        self.cliente_atual = None
        self.conta_atual_id = None

        frame = ttk.Frame(self.container)
        frame.place(relx=0.5, rely=0.45, anchor="center")

        ttk.Label(frame, text="Caixa Bancário", font=("Segoe UI", 18, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 16)
        )

        ttk.Label(frame, text="CPF (somente números):").grid(row=1, column=0, sticky="w", pady=4)
        entry_cpf = ttk.Entry(frame, width=30)
        entry_cpf.grid(row=1, column=1, pady=4, padx=(8, 0))
        entry_cpf.focus()

        ttk.Label(frame, text="Senha:").grid(row=2, column=0, sticky="w", pady=4)
        entry_senha = ttk.Entry(frame, width=30, show="*")
        entry_senha.grid(row=2, column=1, pady=4, padx=(8, 0))

        def tentar_login(_event=None):
            cpf, erro = validar_cpf_texto(entry_cpf.get())
            if erro:
                messagebox.showerror("Erro", erro)
                return

            cliente = buscar_cliente_por_cpf(cpf)
            if cliente is None:
                messagebox.showerror("Erro", "CPF não cadastrado. Faça o cadastro primeiro.")
                return

            usadas = self.tentativas_login.get(cpf, 0)
            if usadas >= 3:
                messagebox.showerror("Bloqueado", "Número máximo de 3 tentativas atingido.")
                return

            senha = entry_senha.get()
            if verificar_senha(senha, cliente["senha_hash"]):
                self.tentativas_login[cpf] = 0
                self.cliente_atual = cliente
                self.mostrar_menu_cliente()
                return

            usadas += 1
            self.tentativas_login[cpf] = usadas
            restantes = 3 - usadas
            if restantes == 0:
                messagebox.showerror("Erro", "Senha incorreta. Número máximo de tentativas atingido.")
            else:
                messagebox.showerror("Erro", f"Senha incorreta. Tentativas restantes: {restantes}")

        entry_senha.bind("<Return>", tentar_login)

        botoes = ttk.Frame(frame)
        botoes.grid(row=3, column=0, columnspan=2, pady=(14, 0))
        ttk.Button(botoes, text="Entrar", command=tentar_login).pack(side="left", padx=4)
        ttk.Button(
            botoes,
            text="Cadastrar cliente / abrir conta",
            command=self.mostrar_cadastro,
        ).pack(side="left", padx=4)

    # ------------------------------------------------------------------
    # Tela de Cadastro
    # ------------------------------------------------------------------
    def mostrar_cadastro(self):
        self.limpar_tela()

        ttk.Label(self.container, text="Cadastro de Cliente e Abertura de Conta", font=("Segoe UI", 14, "bold")).pack(
            pady=(0, 12)
        )

        form = ttk.Frame(self.container)
        form.pack(pady=4)

        campos = [
            ("Nome completo *:", False),
            ("CPF (11 dígitos) *:", False),
            ("Data de nascimento (opcional):", False),
            ("Telefone (opcional):", False),
            ("E-mail (opcional):", False),
            ("Senha forte *:", True),
            ("Confirmar senha *:", True),
        ]
        entradas = {}
        for idx, (rotulo, oculto) in enumerate(campos):
            ttk.Label(form, text=rotulo).grid(row=idx, column=0, sticky="w", pady=4, padx=(0, 8))
            entry = ttk.Entry(form, width=36, show="*" if oculto else "")
            entry.grid(row=idx, column=1, pady=4)
            entradas[rotulo] = entry

        ttk.Label(form, text="Tipo da primeira conta *:").grid(row=len(campos), column=0, sticky="w", pady=6)
        tipo_var = tk.StringVar(value="corrente")
        tipo_frame = ttk.Frame(form)
        tipo_frame.grid(row=len(campos), column=1, sticky="w", pady=6)
        ttk.Radiobutton(tipo_frame, text="Corrente", variable=tipo_var, value="corrente").pack(side="left", padx=(0, 12))
        ttk.Radiobutton(tipo_frame, text="Poupança", variable=tipo_var, value="poupanca").pack(side="left")

        def salvar_cadastro():
            nome = entradas["Nome completo *:"].get().strip()
            if not nome:
                messagebox.showerror("Erro", "O nome completo é obrigatório.")
                return

            cpf, erro_cpf = validar_cpf_texto(entradas["CPF (11 dígitos) *:"].get())
            if erro_cpf:
                messagebox.showerror("Erro", erro_cpf)
                return

            if buscar_cliente_por_cpf(cpf) is not None:
                messagebox.showerror("Erro", "Já existe um cliente cadastrado com esse CPF.")
                return

            senha = entradas["Senha forte *:"].get()
            valida, erro_senha = validar_senha_forte(senha)
            if not valida:
                messagebox.showerror("Erro", erro_senha)
                return

            if senha != entradas["Confirmar senha *:"].get():
                messagebox.showerror("Erro", "As senhas não conferem.")
                return

            data_nasc = entradas["Data de nascimento (opcional):"].get().strip() or None
            telefone = entradas["Telefone (opcional):"].get().strip() or None
            email = entradas["E-mail (opcional):"].get().strip() or None

            senha_hash = gerar_hash_senha(senha)
            cliente_id = criar_cliente(nome, cpf, senha_hash, data_nasc, telefone, email)
            if cliente_id is None:
                messagebox.showerror("Erro", "Não foi possível cadastrar o cliente.")
                return

            resultado = abrir_conta(cliente_id, tipo_var.get())
            if resultado is None:
                messagebox.showwarning("Aviso", "Cliente cadastrado, mas não foi possível abrir a conta.")
                self.mostrar_login()
                return

            conta = buscar_conta_por_id(resultado[0])
            messagebox.showinfo(
                "Sucesso",
                f"Cliente cadastrado com sucesso!\n"
                f"Agência: {conta['agencia']} | Número: {resultado[1]} | Tipo: {conta['tipo']}",
            )
            self.mostrar_login()

        botoes = ttk.Frame(self.container)
        botoes.pack(pady=14)
        ttk.Button(botoes, text="Cadastrar", command=salvar_cadastro).pack(side="left", padx=6)
        ttk.Button(botoes, text="Voltar", command=self.mostrar_login).pack(side="left", padx=6)

    def mostrar_menu_cliente(self):
        messagebox.showinfo("Em breve", "Menu do cliente em desenvolvimento.")


if __name__ == "__main__":
    app = CaixaBancarioApp()
    app.mainloop()
