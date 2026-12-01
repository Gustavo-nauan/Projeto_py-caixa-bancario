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

    # ------------------------------------------------------------------
    # Menu do Cliente
    # ------------------------------------------------------------------
    def mostrar_menu_cliente(self):
        self.limpar_tela()
        self.cliente_atual = buscar_cliente_por_id(self.cliente_atual["id"])

        topo = ttk.Frame(self.container)
        topo.pack(fill="x", pady=(0, 10))
        ttk.Label(
            topo,
            text=f"Bem-vindo(a), {self.cliente_atual['nome']}!",
            font=("Segoe UI", 14, "bold"),
        ).pack(side="left")
        ttk.Button(topo, text="Sair da conta", command=self.mostrar_login).pack(side="right")

        ttk.Label(self.container, text="Minhas Contas", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(4, 4))

        colunas = ("numero", "agencia", "tipo", "status", "saldo")
        tabela = ttk.Treeview(self.container, columns=colunas, show="headings", height=8)
        tabela.heading("numero", text="Número")
        tabela.heading("agencia", text="Agência")
        tabela.heading("tipo", text="Tipo")
        tabela.heading("status", text="Status")
        tabela.heading("saldo", text="Saldo")

        tabela.column("numero", width=110, anchor="center")
        tabela.column("agencia", width=90, anchor="center")
        tabela.column("tipo", width=110, anchor="center")
        tabela.column("status", width=110, anchor="center")
        tabela.column("saldo", width=150, anchor="e")
        tabela.pack(fill="both", expand=True, pady=(0, 10))

        contas_por_item = {}

        def carregar_contas():
            for item in tabela.get_children():
                tabela.delete(item)
            contas_por_item.clear()
            for conta in listar_contas_do_cliente(self.cliente_atual["id"]):
                iid = tabela.insert(
                    "",
                    "end",
                    values=(
                        conta["numero"],
                        conta["agencia"],
                        conta["tipo"],
                        conta["status"],
                        formatar_dinheiro(conta["saldo_centavos"]),
                    ),
                )
                contas_por_item[iid] = conta["id"]

        carregar_contas()

        def acessar_selecionada(_event=None):
            selecao = tabela.selection()
            if not selecao:
                messagebox.showwarning("Atenção", "Selecione uma conta na tabela.")
                return
            self.conta_atual_id = contas_por_item[selecao[0]]
            self.mostrar_menu_conta()

        tabela.bind("<Double-1>", acessar_selecionada)

        def abrir_nova_conta_dialog():
            janela = tk.Toplevel(self)
            janela.title("Abrir Nova Conta")
            janela.resizable(False, False)
            janela.grab_set()

            quadro = ttk.Frame(janela, padding=16)
            quadro.pack()
            ttk.Label(quadro, text="Escolha o tipo da nova conta:").pack(anchor="w", pady=(0, 8))
            tipo_var = tk.StringVar(value="corrente")
            ttk.Radiobutton(quadro, text="Corrente", variable=tipo_var, value="corrente").pack(anchor="w")
            ttk.Radiobutton(quadro, text="Poupança", variable=tipo_var, value="poupanca").pack(anchor="w")

            def confirmar_abertura():
                resultado = abrir_conta(self.cliente_atual["id"], tipo_var.get())
                janela.destroy()
                if resultado is None:
                    messagebox.showerror("Erro", "Não foi possível abrir a conta.")
                    return
                messagebox.showinfo("Sucesso", f"Nova conta aberta! Número: {resultado[1]}")
                carregar_contas()

            ttk.Button(quadro, text="Abrir conta", command=confirmar_abertura).pack(pady=(12, 0))

        def atualizar_dados_dialog():
            janela = tk.Toplevel(self)
            janela.title("Atualizar Meus Dados")
            janela.resizable(False, False)
            janela.grab_set()

            quadro = ttk.Frame(janela, padding=16)
            quadro.pack()

            ttk.Label(quadro, text="Nome:").grid(row=0, column=0, sticky="w", pady=4)
            e_nome = ttk.Entry(quadro, width=32)
            e_nome.insert(0, self.cliente_atual["nome"] or "")
            e_nome.grid(row=0, column=1, pady=4, padx=(8, 0))

            ttk.Label(quadro, text="Telefone:").grid(row=1, column=0, sticky="w", pady=4)
            e_tel = ttk.Entry(quadro, width=32)
            e_tel.insert(0, self.cliente_atual["telefone"] or "")
            e_tel.grid(row=1, column=1, pady=4, padx=(8, 0))

            ttk.Label(quadro, text="E-mail:").grid(row=2, column=0, sticky="w", pady=4)
            e_email = ttk.Entry(quadro, width=32)
            e_email.insert(0, self.cliente_atual["email"] or "")
            e_email.grid(row=2, column=1, pady=4, padx=(8, 0))

            def salvar():
                novo_nome = e_nome.get().strip()
                if not novo_nome:
                    messagebox.showerror("Erro", "O nome não pode ficar vazio.")
                    return
                novo_tel = e_tel.get().strip() or None
                novo_email = e_email.get().strip() or None
                if atualizar_cliente(self.cliente_atual["id"], novo_nome, novo_tel, novo_email):
                    messagebox.showinfo("Sucesso", "Dados atualizados com sucesso.")
                    janela.destroy()
                    self.mostrar_menu_cliente()
                else:
                    messagebox.showerror("Erro", "Não foi possível atualizar os dados.")

            ttk.Button(quadro, text="Salvar", command=salvar).grid(row=3, column=0, columnspan=2, pady=(12, 0))

        def excluir_cadastro():
            if not messagebox.askyesno("Confirmar", "Tem certeza que deseja excluir seu cadastro?"):
                return
            if excluir_cliente(self.cliente_atual["id"]):
                messagebox.showinfo("Sucesso", "Cadastro excluído com sucesso.")
                self.mostrar_login()
            else:
                messagebox.showerror("Erro", "Não é possível excluir o cadastro: o cliente possui contas.")

        acoes = ttk.Frame(self.container)
        acoes.pack(fill="x", pady=4)
        ttk.Button(acoes, text="Acessar conta selecionada", command=acessar_selecionada).pack(side="left", padx=(0, 6))
        ttk.Button(acoes, text="Abrir nova conta", command=abrir_nova_conta_dialog).pack(side="left", padx=6)
        ttk.Button(acoes, text="Atualizar meus dados", command=atualizar_dados_dialog).pack(side="left", padx=6)
        ttk.Button(acoes, text="Excluir meu cadastro", command=excluir_cadastro).pack(side="right")

    # ------------------------------------------------------------------
    # Menu da Conta
    # ------------------------------------------------------------------
    def mostrar_menu_conta(self):
        self.limpar_tela()
        conta = buscar_conta_por_id(self.conta_atual_id)
        if conta is None:
            messagebox.showerror("Erro", "Conta não encontrada.")
            self.mostrar_menu_cliente()
            return

        topo = ttk.Frame(self.container)
        topo.pack(fill="x", pady=(0, 8))

        lbl_info = ttk.Label(topo, font=("Segoe UI", 13, "bold"))
        lbl_info.pack(side="left")

        ttk.Button(topo, text="Voltar", command=self.mostrar_menu_cliente).pack(side="right")

        lbl_saldo = ttk.Label(self.container, font=("Segoe UI", 15, "bold"))
        lbl_saldo.pack(anchor="w", pady=(0, 10))

        # Área de operações (Depósito, Saque, Transferência)
        ops = ttk.LabelFrame(self.container, text="Operações", padding=10)
        ops.pack(fill="x", pady=(0, 10))

        ttk.Label(ops, text="Valor (R$):").grid(row=0, column=0, sticky="w", pady=4)
        entry_valor = ttk.Entry(ops, width=20)
        entry_valor.grid(row=0, column=1, padx=8, pady=4, sticky="w")

        ttk.Label(ops, text="Conta destino (só p/ transferência):").grid(row=1, column=0, sticky="w", pady=4)
        entry_destino = ttk.Entry(ops, width=20)
        entry_destino.grid(row=1, column=1, padx=8, pady=4, sticky="w")

        # Extrato
        ttk.Label(self.container, text="Extrato", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        colunas = ("data", "tipo", "valor", "saldo_apos")
        extrato_tv = ttk.Treeview(self.container, columns=colunas, show="headings", height=8)
        extrato_tv.heading("data", text="Data")
        extrato_tv.heading("tipo", text="Tipo")
        extrato_tv.heading("valor", text="Valor")
        extrato_tv.heading("saldo_apos", text="Saldo após")

        extrato_tv.column("data", width=160, anchor="center")
        extrato_tv.column("tipo", width=190, anchor="w")
        extrato_tv.column("valor", width=130, anchor="e")
        extrato_tv.column("saldo_apos", width=130, anchor="e")
        extrato_tv.pack(fill="both", expand=True, pady=(4, 10))

        def atualizar_tela_conta():
            c = buscar_conta_por_id(self.conta_atual_id)
            lbl_info.config(text=f"Conta {c['numero']} | Agência {c['agencia']} | {c['tipo']} | {c['status']}")
            saldo = consultar_saldo(self.conta_atual_id)
            lbl_saldo.config(text=f"Saldo atual: {formatar_dinheiro(saldo)}")

            for item in extrato_tv.get_children():
                extrato_tv.delete(item)
            for tx in listar_extrato(self.conta_atual_id):
                extrato_tv.insert(
                    "",
                    "end",
                    values=(
                        tx["criado_em"],
                        nome_do_tipo_transacao(tx["tipo"]),
                        formatar_dinheiro(tx["valor_centavos"]),
                        formatar_dinheiro(tx["saldo_apos_centavos"]),
                    ),
                )

        def acao_depositar():
            valor, erro = converter_valor_centavos(entry_valor.get())
            if erro:
                messagebox.showerror("Erro", erro)
                return
            ok, msg = executar_operacao_capturando_erro(depositar, self.conta_atual_id, valor)
            if ok:
                messagebox.showinfo("Sucesso", msg)
                entry_valor.delete(0, "end")
                atualizar_tela_conta()
            else:
                messagebox.showerror("Erro", msg)

        def acao_sacar():
            valor, erro = converter_valor_centavos(entry_valor.get())
            if erro:
                messagebox.showerror("Erro", erro)
                return
            ok, msg = executar_operacao_capturando_erro(sacar, self.conta_atual_id, valor)
            if ok:
                messagebox.showinfo("Sucesso", msg)
                entry_valor.delete(0, "end")
                atualizar_tela_conta()
            else:
                messagebox.showerror("Erro", msg)

        def acao_transferir():
            numero_dest = entry_destino.get().strip()
            if not numero_dest:
                messagebox.showerror("Erro", "Informe o número da conta de destino.")
                return
            conta_dest = buscar_conta_por_numero(numero_dest)
            if conta_dest is None:
                messagebox.showerror("Erro", "Conta de destino não encontrada.")
                return
            valor, erro = converter_valor_centavos(entry_valor.get())
            if erro:
                messagebox.showerror("Erro", erro)
                return
            titular = buscar_cliente_por_id(conta_dest["cliente_id"])
            if not messagebox.askyesno(
                "Confirmar transferência",
                f"Transferir {formatar_dinheiro(valor)} para {titular['nome']} (conta {conta_dest['numero']})?",
            ):
                return
            ok, msg = executar_operacao_capturando_erro(transferir, self.conta_atual_id, conta_dest["id"], valor)
            if ok:
                messagebox.showinfo("Sucesso", msg)
                entry_valor.delete(0, "end")
                entry_destino.delete(0, "end")
                atualizar_tela_conta()
            else:
                messagebox.showerror("Erro", msg)

        botoes_ops = ttk.Frame(ops)
        botoes_ops.grid(row=0, column=2, rowspan=2, padx=(16, 0))
        ttk.Button(botoes_ops, text="Depositar", command=acao_depositar).pack(side="left", padx=4)
        ttk.Button(botoes_ops, text="Sacar", command=acao_sacar).pack(side="left", padx=4)
        ttk.Button(botoes_ops, text="Transferir", command=acao_transferir).pack(side="left", padx=4)

        def acao_alterar_tipo():
            c = buscar_conta_por_id(self.conta_atual_id)
            novo_tipo = "poupanca" if c["tipo"] == "corrente" else "corrente"
            if not messagebox.askyesno("Alterar tipo", f"Alterar o tipo da conta para '{novo_tipo}'?"):
                return
            if alterar_tipo_conta(self.conta_atual_id, novo_tipo):
                messagebox.showinfo("Sucesso", "Tipo da conta alterado com sucesso.")
                atualizar_tela_conta()
            else:
                messagebox.showerror("Erro", "Não foi possível alterar o tipo (a conta pode estar encerrada).")

        def acao_encerrar():
            if not messagebox.askyesno("Confirmar", "Tem certeza que deseja encerrar esta conta?"):
                return
            ok, msg = encerrar_conta(self.conta_atual_id)
            if ok:
                messagebox.showinfo("Sucesso", msg)
                self.mostrar_menu_cliente()
            else:
                messagebox.showerror("Erro", msg)

        rodape = ttk.Frame(self.container)
        rodape.pack(fill="x")
        ttk.Button(rodape, text="Alterar tipo da conta", command=acao_alterar_tipo).pack(side="left")
        ttk.Button(rodape, text="Encerrar conta", command=acao_encerrar).pack(side="right")

        atualizar_tela_conta()


if __name__ == "__main__":
    app = CaixaBancarioApp()
    app.mainloop()
