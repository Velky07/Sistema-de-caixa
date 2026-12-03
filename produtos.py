import tkinter as tk
from tkinter import ttk, messagebox
import database as db
import tema

class TelaProdutos(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.montar_interface()
        self.atualizar_dados()

    def montar_interface(self):
        frame_form = ttk.LabelFrame(self, text="Cadastrar Novo Produto")
        frame_form.pack(fill="x", padx=10, pady=8)

        ttk.Label(frame_form, text="Nome do Produto:").grid(row=0, column=0, padx=5, pady=6, sticky="w")
        self.entry_nome = ttk.Entry(frame_form, width=40)
        self.entry_nome.grid(row=0, column=1, columnspan=3, padx=5, sticky="w")

        ttk.Label(frame_form, text="Estoque Inicial:").grid(row=0, column=4, padx=5, sticky="w")
        self.entry_estoque = ttk.Entry(frame_form, width=10)
        self.entry_estoque.grid(row=0, column=5, padx=5, sticky="w")

        ttk.Label(frame_form, text="Preço Custo (R$):").grid(row=1, column=0, padx=5, pady=6, sticky="w")
        self.entry_custo = ttk.Entry(frame_form, width=12)
        self.entry_custo.grid(row=1, column=1, padx=5, sticky="w")
        self.entry_custo.bind("<KeyRelease>", self.calcular_por_venda)

        ttk.Label(frame_form, text="Margem (%):").grid(row=1, column=2, padx=5, sticky="w")
        self.entry_margem = ttk.Entry(frame_form, width=10)
        self.entry_margem.grid(row=1, column=3, padx=5, sticky="w")
        self.entry_margem.bind("<KeyRelease>", self.calcular_por_margem)

        ttk.Label(frame_form, text="Preço Venda (R$):").grid(row=1, column=4, padx=5, sticky="w")
        self.entry_venda = ttk.Entry(frame_form, width=12)
        self.entry_venda.grid(row=1, column=5, padx=5, sticky="w")
        self.entry_venda.bind("<KeyRelease>", self.calcular_por_venda)

        ttk.Button(frame_form, text="Salvar Produto", command=self.cadastrar_produto).grid(row=1, column=6, padx=12)

        cores = tema.obter_cores()
        self.label_lucro_preview = ttk.Label(
            frame_form, text="Lucro estimado: R$ 0.00 / un.", foreground=cores["verde"], font=("Arial", 9, "bold")
        )
        self.label_lucro_preview.grid(row=2, column=0, columnspan=4, padx=5, pady=(0, 6), sticky="w")

        frame_busca = ttk.Frame(self)
        frame_busca.pack(fill="x", padx=10, pady=(4, 2))

        ttk.Label(frame_busca, text="Buscar Produto:").pack(side="left", padx=(0, 5))
        self.entry_busca = ttk.Entry(frame_busca, width=32)
        self.entry_busca.pack(side="left", padx=5)
        self.entry_busca.bind("<KeyRelease>", lambda e: self.atualizar_dados())

        ttk.Label(
            frame_busca,
            text="Duplo clique para editar | Botão direito para excluir",
            foreground=cores["fg_suave"],
            font=("Arial", 8),
        ).pack(side="left", padx=10)

        ttk.Button(frame_busca, text="Editar / Repor Estoque", command=self.abrir_edicao).pack(side="right")

        colunas = ("id", "nome", "custo", "venda", "margem", "lucro_un", "estoque")
        self.tree_estoque = ttk.Treeview(self, columns=colunas, show="headings", height=12)
        self.tree_estoque.heading("id", text="ID")
        self.tree_estoque.heading("nome", text="Produto")
        self.tree_estoque.heading("custo", text="Custo")
        self.tree_estoque.heading("venda", text="Venda")
        self.tree_estoque.heading("margem", text="Margem")
        self.tree_estoque.heading("lucro_un", text="Lucro/Un.")
        self.tree_estoque.heading("estoque", text="Estoque")

        self.tree_estoque.column("id", width=40)
        self.tree_estoque.column("nome", width=270)
        self.tree_estoque.column("custo", width=90)
        self.tree_estoque.column("venda", width=90)
        self.tree_estoque.column("margem", width=80)
        self.tree_estoque.column("lucro_un", width=90)
        self.tree_estoque.column("estoque", width=70)
        self.tree_estoque.pack(fill="both", expand=True, padx=10, pady=5)

        self.tree_estoque.tag_configure("zerado", foreground=cores["vermelho"])
        self.tree_estoque.bind("<Double-1>", lambda e: self.abrir_edicao())

        # Menu de botão direito para excluir produto
        self.menu_produtos = tk.Menu(self, tearoff=0)
        self.menu_produtos.add_command(label="Excluir Produto", command=self.excluir_produto_selecionado)
        self.tree_estoque.bind("<Button-3>", self.abrir_menu_produtos)

    def atualizar_cores_tema(self):
        cores = tema.obter_cores()
        self.label_lucro_preview.config(foreground=cores["verde"])
        self.tree_estoque.tag_configure("zerado", foreground=cores["vermelho"])

    def abrir_menu_produtos(self, event):
        linha_id = self.tree_estoque.identify_row(event.y)
        if linha_id:
            self.tree_estoque.selection_set(linha_id)
            cores = tema.obter_cores()
            self.menu_produtos.configure(
                bg=cores["bg_secundario"], fg=cores["fg"], activebackground=cores["destaque"], activeforeground="#ffffff"
            )
            self.menu_produtos.tk_popup(event.x_root, event.y_root)

    def excluir_produto_selecionado(self):
        selecionado = self.tree_estoque.selection()
        if not selecionado:
            return

        valores = self.tree_estoque.item(selecionado[0], "values")
        prod_id = int(valores[0])
        nome_prod = valores[1]
        estoque_atual = int(valores[6])

        aviso_estoque = f"\nAinda restam {estoque_atual} un. no estoque." if estoque_atual > 0 else ""

        if not messagebox.askyesno(
            "Confirmar Exclusão",
            f"Deseja realmente excluir este produto do cadastro?\n\n"
            f"ID: {prod_id} - {nome_prod}{aviso_estoque}\n\n"
            "(O histórico de vendas já realizadas será preservado.)",
        ):
            return

        db.excluir_produto(prod_id)
        self.atualizar_dados()
        messagebox.showinfo("Excluído", "Produto removido do cadastro.")

    def calcular_por_margem(self, event=None):
        try:
            custo = float(self.entry_custo.get().replace(",", "."))
            margem = float(self.entry_margem.get().replace(",", "."))
            venda = custo * (1 + (margem / 100))
            lucro = venda - custo
            self.entry_venda.delete(0, tk.END)
            self.entry_venda.insert(0, f"{venda:.2f}")
            self.label_lucro_preview.config(text=f"Lucro estimado: R$ {lucro:.2f} / un.")
        except ValueError:
            pass

    def calcular_por_venda(self, event=None):
        try:
            custo = float(self.entry_custo.get().replace(",", "."))
            venda = float(self.entry_venda.get().replace(",", "."))
            lucro = venda - custo
            margem = ((venda - custo) / custo) * 100 if custo > 0 else 0
            self.entry_margem.delete(0, tk.END)
            self.entry_margem.insert(0, f"{margem:.1f}")
            self.label_lucro_preview.config(text=f"Lucro estimado: R$ {lucro:.2f} / un.")
        except ValueError:
            pass

    def cadastrar_produto(self):
        nome = self.entry_nome.get().strip()
        try:
            custo = float(self.entry_custo.get().replace(",", "."))
            venda = float(self.entry_venda.get().replace(",", "."))
            estoque = int(self.entry_estoque.get())
        except ValueError:
            messagebox.showerror("Erro", "Custo, Venda e Estoque devem ser números válidos.")
            return

        if not nome:
            messagebox.showwarning("Aviso", "Digite o nome do produto.")
            return

        if venda < custo:
            if not messagebox.askyesno("Atenção", "O preço de venda está menor que o custo. Salvar mesmo assim?"):
                return

        db.inserir_produto(nome, custo, venda, estoque)
        for campo in (self.entry_nome, self.entry_custo, self.entry_margem, self.entry_venda, self.entry_estoque):
            campo.delete(0, tk.END)
        self.label_lucro_preview.config(text="Lucro estimado: R$ 0.00 / un.")
        self.atualizar_dados()
        messagebox.showinfo("Sucesso", "Produto cadastrado!")

    def atualizar_dados(self):
        for item in self.tree_estoque.get_children():
            self.tree_estoque.delete(item)

        filtro = self.entry_busca.get().strip() if hasattr(self, "entry_busca") else ""
        produtos = db.listar_produtos(filtro)

        produtos.sort(key=lambda p: (p[4] <= 0, p[1].lower()))

        for p in produtos:
            prod_id, nome, custo, venda, estoque = p
            lucro_un = venda - custo
            margem = ((venda - custo) / custo) * 100 if custo > 0 else 0
            tags_linha = ("zerado",) if estoque <= 0 else ()

            self.tree_estoque.insert(
                "",
                tk.END,
                values=(prod_id, nome, f"R$ {custo:.2f}", f"R$ {venda:.2f}", f"{margem:.1f}%", f"R$ {lucro_un:.2f}", estoque),
                tags=tags_linha,
            )

    def abrir_edicao(self):
        selecionado = self.tree_estoque.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um produto na tabela para editar.")
            return

        valores = self.tree_estoque.item(selecionado[0], "values")
        prod_id = int(valores[0])
        prod = db.obter_produto(prod_id)
        if not prod:
            return

        cores = tema.obter_cores()
        modal = tk.Toplevel(self)
        modal.title(f"Editar Produto #{prod[0]}")
        modal.geometry("390x280")
        modal.resizable(False, False)
        modal.configure(bg=cores["bg"])
        modal.grab_set()

        container = ttk.Frame(modal)
        container.pack(fill="both", expand=True, padx=12, pady=10)

        ttk.Label(container, text="Nome:").grid(row=0, column=0, pady=8, sticky="w")
        ent_nome = ttk.Entry(container, width=30)
        ent_nome.insert(0, prod[1])
        ent_nome.grid(row=0, column=1, padx=8)

        ttk.Label(container, text="Preço Custo (R$):").grid(row=1, column=0, pady=8, sticky="w")
        ent_custo = ttk.Entry(container, width=15)
        ent_custo.insert(0, f"{prod[2]:.2f}")
        ent_custo.grid(row=1, column=1, padx=8, sticky="w")

        ttk.Label(container, text="Preço Venda (R$):").grid(row=2, column=0, pady=8, sticky="w")
        ent_venda = ttk.Entry(container, width=15)
        ent_venda.insert(0, f"{prod[3]:.2f}")
        ent_venda.grid(row=2, column=1, padx=8, sticky="w")

        ttk.Label(container, text="Estoque Atual:").grid(row=3, column=0, pady=8, sticky="w")
        ent_estoque = ttk.Entry(container, width=15)
        ent_estoque.insert(0, str(prod[4]))
        ent_estoque.grid(row=3, column=1, padx=8, sticky="w")

        ttk.Label(container, text="Adicionar ao Estoque (+):").grid(row=4, column=0, pady=8, sticky="w")
        ent_repor = ttk.Entry(container, width=15)
        ent_repor.insert(0, "0")
        ent_repor.grid(row=4, column=1, padx=8, sticky="w")

        def salvar_alteracoes():
            try:
                novo_nome = ent_nome.get().strip()
                novo_custo = float(ent_custo.get().replace(",", "."))
                nova_venda = float(ent_venda.get().replace(",", "."))
                estoque_base = int(ent_estoque.get())
                adicional = int(ent_repor.get())
                if not novo_nome:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Erro", "Verifique os valores digitados.", parent=modal)
                return

            db.atualizar_produto(prod_id, novo_nome, novo_custo, nova_venda, estoque_base + adicional)
            self.atualizar_dados()
            modal.destroy()
            messagebox.showinfo("Atualizado", "Produto atualizado com sucesso!")

        ttk.Button(container, text="Salvar Alterações", command=salvar_alteracoes).grid(
            row=5, column=0, columnspan=2, pady=14
        )