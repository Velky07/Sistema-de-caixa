import tkinter as tk
from tkinter import ttk, messagebox
import database as db
import tema

class TelaClientes(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.cliente_selecionado_id = None
        self.montar_interface()
        self.atualizar_dados()

    def montar_interface(self):
        cores = tema.obter_cores()

        # --- FORMULÁRIO DE CADASTRO / EDIÇÃO ---
        frame_form = ttk.LabelFrame(self, text="Cadastro de Clientes (Garantia e Histórico)")
        frame_form.pack(fill="x", padx=10, pady=(8, 4))

        ttk.Label(frame_form, text="Nome Completo:*").grid(row=0, column=0, padx=6, pady=6, sticky="w")
        self.entry_nome = ttk.Entry(frame_form, width=36)
        self.entry_nome.grid(row=0, column=1, padx=5, sticky="w")

        ttk.Label(frame_form, text="Telefone / WhatsApp:").grid(row=0, column=2, padx=6, sticky="w")
        self.entry_telefone = ttk.Entry(frame_form, width=20)
        self.entry_telefone.grid(row=0, column=3, padx=5, sticky="w")

        ttk.Label(frame_form, text="CPF / Doc:").grid(row=0, column=4, padx=6, sticky="w")
        self.entry_cpf = ttk.Entry(frame_form, width=18)
        self.entry_cpf.grid(row=0, column=5, padx=5, sticky="w")

        ttk.Label(frame_form, text="Observações:").grid(row=1, column=0, padx=6, pady=6, sticky="w")
        self.entry_obs = ttk.Entry(frame_form, width=65)
        self.entry_obs.grid(row=1, column=1, columnspan=3, padx=5, sticky="w")

        frame_btns = ttk.Frame(frame_form)
        frame_btns.grid(row=1, column=4, columnspan=2, padx=6, sticky="e")

        self.btn_salvar = ttk.Button(frame_btns, text="Cadastrar Cliente", command=self.salvar_cliente)
        self.btn_salvar.pack(side="left", padx=(0, 5))

        ttk.Button(frame_btns, text="Limpar", command=self.limpar_formulario).pack(side="left")

        # --- BARRA DE BUSCA ---
        frame_busca = ttk.Frame(self)
        frame_busca.pack(fill="x", padx=10, pady=(6, 2))

        ttk.Label(frame_busca, text="Buscar Cliente (Nome, Telefone ou CPF):").pack(side="left", padx=(0, 6))
        self.entry_busca = ttk.Entry(frame_busca, width=38)
        self.entry_busca.pack(side="left", padx=4)
        self.entry_busca.bind("<KeyRelease>", lambda e: self.atualizar_lista_clientes())

        ttk.Label(
            frame_busca,
            text="Clique para ver compras | Duplo clique para editar | Botão direito para excluir",
            foreground=cores["fg_suave"],
            font=("Arial", 8),
        ).pack(side="right")

        # --- TABELA DE CLIENTES ---
        colunas_cli = ("id", "nome", "telefone", "cpf", "obs", "cadastro")
        self.tree_clientes = ttk.Treeview(self, columns=colunas_cli, show="headings", height=7)
        self.tree_clientes.heading("id", text="ID")
        self.tree_clientes.heading("nome", text="Nome")
        self.tree_clientes.heading("telefone", text="Telefone / WhatsApp")
        self.tree_clientes.heading("cpf", text="CPF / Doc")
        self.tree_clientes.heading("obs", text="Observações")
        self.tree_clientes.heading("cadastro", text="Cadastrado em")

        self.tree_clientes.column("id", width=40)
        self.tree_clientes.column("nome", width=230)
        self.tree_clientes.column("telefone", width=135)
        self.tree_clientes.column("cpf", width=115)
        self.tree_clientes.column("obs", width=220)
        self.tree_clientes.column("cadastro", width=105)
        self.tree_clientes.pack(fill="both", expand=True, padx=10, pady=4)

        self.tree_clientes.bind("<<TreeviewSelect>>", self.ao_selecionar_cliente)
        self.tree_clientes.bind("<Double-1>", self.carregar_para_edicao)

        # Menu de botão direito para excluir cliente
        self.menu_clientes = tk.Menu(self, tearoff=0)
        self.menu_clientes.add_command(label="Excluir Cliente", command=self.excluir_cliente_selecionado)
        self.tree_clientes.bind("<Button-3>", self.abrir_menu_clientes)

        # --- HISTÓRICO DE COMPRAS DO CLIENTE SELECIONADO ---
        frame_hist = ttk.LabelFrame(self, text="Histórico de Compras / Aparelhos do Cliente Selecionado")
        frame_hist.pack(fill="both", expand=True, padx=10, pady=(4, 8))

        colunas_hist = ("id", "data", "produto", "qtd", "valor", "pagamento", "troca")
        self.tree_historico = ttk.Treeview(frame_hist, columns=colunas_hist, show="headings", height=6)
        self.tree_historico.heading("id", text="Venda #")
        self.tree_historico.heading("data", text="Data / Hora")
        self.tree_historico.heading("produto", text="Aparelho / Produto")
        self.tree_historico.heading("qtd", text="Qtd")
        self.tree_historico.heading("valor", text="Valor Total")
        self.tree_historico.heading("pagamento", text="Pagamento")
        self.tree_historico.heading("troca", text="Aparelho de Entrada")

        self.tree_historico.column("id", width=55)
        self.tree_historico.column("data", width=115)
        self.tree_historico.column("produto", width=220)
        self.tree_historico.column("qtd", width=45)
        self.tree_historico.column("valor", width=95)
        self.tree_historico.column("pagamento", width=155)
        self.tree_historico.column("troca", width=165)
        self.tree_historico.pack(fill="both", expand=True, padx=6, pady=6)

    def atualizar_cores_tema(self):
        pass

    def atualizar_dados(self):
        self.atualizar_lista_clientes()

    def abrir_menu_clientes(self, event):
        linha_id = self.tree_clientes.identify_row(event.y)
        if linha_id:
            self.tree_clientes.selection_set(linha_id)
            self.ao_selecionar_cliente()
            cores = tema.obter_cores()
            self.menu_clientes.configure(
                bg=cores["bg_secundario"], fg=cores["fg"], activebackground=cores["destaque"], activeforeground="#ffffff"
            )
            self.menu_clientes.tk_popup(event.x_root, event.y_root)

    def excluir_cliente_selecionado(self):
        sel = self.tree_clientes.selection()
        if not sel:
            return

        vals = self.tree_clientes.item(sel[0], "values")
        cliente_id = int(vals[0])
        nome_cli = vals[1]

        if not messagebox.askyesno(
            "Confirmar Exclusão",
            f"Deseja realmente excluir este cliente?\n\n"
            f"ID: {cliente_id} - {nome_cli}\n\n"
            "(O registro das vendas já realizadas será mantido no histórico geral.)",
        ):
            return

        if self.cliente_selecionado_id == cliente_id:
            self.limpar_formulario()

        db.excluir_cliente(cliente_id)
        self.atualizar_lista_clientes()
        for item in self.tree_historico.get_children():
            self.tree_historico.delete(item)
        messagebox.showinfo("Excluído", "Cliente removido do cadastro.")

    def limpar_formulario(self):
        self.cliente_selecionado_id = None
        self.entry_nome.delete(0, tk.END)
        self.entry_telefone.delete(0, tk.END)
        self.entry_cpf.delete(0, tk.END)
        self.entry_obs.delete(0, tk.END)
        self.btn_salvar.config(text="Cadastrar Cliente")

    def salvar_cliente(self):
        nome = self.entry_nome.get().strip()
        telefone = self.entry_telefone.get().strip()
        cpf = self.entry_cpf.get().strip()
        obs = self.entry_obs.get().strip()

        if not nome:
            messagebox.showwarning("Aviso", "Informe o nome do cliente.")
            return

        if self.cliente_selecionado_id is None:
            db.inserir_cliente(nome, telefone, cpf, obs)
            messagebox.showinfo("Sucesso", "Cliente cadastrado com sucesso!")
        else:
            db.atualizar_cliente(self.cliente_selecionado_id, nome, telefone, cpf, obs)
            messagebox.showinfo("Atualizado", "Dados do cliente atualizados!")

        self.limpar_formulario()
        self.atualizar_lista_clientes()

    def atualizar_lista_clientes(self):
        for item in self.tree_clientes.get_children():
            self.tree_clientes.delete(item)

        filtro = self.entry_busca.get().strip() if hasattr(self, "entry_busca") else ""
        for c in db.listar_clientes(filtro):
            self.tree_clientes.insert("", tk.END, values=(c[0], c[1], c[2], c[3], c[4], c[5]))

    def carregar_para_edicao(self, event=None):
        sel = self.tree_clientes.selection()
        if not sel:
            return
        vals = self.tree_clientes.item(sel[0], "values")
        self.cliente_selecionado_id = int(vals[0])

        self.entry_nome.delete(0, tk.END)
        self.entry_nome.insert(0, vals[1])

        self.entry_telefone.delete(0, tk.END)
        self.entry_telefone.insert(0, vals[2])

        self.entry_cpf.delete(0, tk.END)
        self.entry_cpf.insert(0, vals[3])

        self.entry_obs.delete(0, tk.END)
        self.entry_obs.insert(0, vals[4])

        self.btn_salvar.config(text="Salvar Edição")

    def ao_selecionar_cliente(self, event=None):
        sel = self.tree_clientes.selection()
        if not sel:
            return
        cliente_id = int(self.tree_clientes.item(sel[0], "values")[0])

        for item in self.tree_historico.get_children():
            self.tree_historico.delete(item)

        compras = db.listar_compras_cliente(cliente_id)
        for v in compras:
            troca_txt = v[6] if v[6] else "-"
            self.tree_historico.insert("", tk.END, values=(
                v[0], v[1], v[2], v[3], f"R$ {v[4]:.2f}", v[5], troca_txt
            ))