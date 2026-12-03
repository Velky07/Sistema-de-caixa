import tkinter as tk
from tkinter import ttk, messagebox
import database as db
import tema

class TelaPDV(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.carrinho = []
        self.total_atual = 0.0
        self.pagamentos_mistos = None
        self.todas_opcoes_produtos = []
        self.popup_lista = None
        self.listbox_sugestoes = None
        self.montar_interface()
        self.atualizar_dados()

    def montar_interface(self):
        frame_topo = ttk.LabelFrame(self, text="Adicionar Item à Venda (Digite Nome ou ID para filtrar)")
        frame_topo.pack(fill="x", padx=10, pady=8)

        ttk.Label(frame_topo, text="Produto:").grid(row=0, column=0, padx=5, pady=8)
        self.combo_produtos = ttk.Combobox(frame_topo, width=45)
        self.combo_produtos.grid(row=0, column=1, padx=5)
        self.combo_produtos.bind("<KeyRelease>", self.ao_digitar_produto)
        self.combo_produtos.bind("<Down>", self.mover_selecao_popup)
        self.combo_produtos.bind("<Up>", self.mover_selecao_popup)
        self.combo_produtos.bind("<Return>", self.ao_pressionar_enter_produto)
        self.combo_produtos.bind("<Escape>", lambda e: self.fechar_popup())
        self.combo_produtos.bind("<FocusOut>", lambda e: self.after(150, self.fechar_popup))
        self.combo_produtos.bind("<Button-1>", self.ao_clicar_combobox)

        ttk.Label(frame_topo, text="Qtd:").grid(row=0, column=2, padx=5)
        self.entry_qtd = ttk.Entry(frame_topo, width=8)
        self.entry_qtd.insert(0, "1")
        self.entry_qtd.grid(row=0, column=3, padx=5)
        self.entry_qtd.bind("<Return>", lambda e: self.adicionar_carrinho())

        ttk.Button(frame_topo, text="Adicionar", command=self.adicionar_carrinho).grid(row=0, column=4, padx=10)

        # Tabela do carrinho
        colunas = ("id", "produto", "qtd", "unit", "subtotal")
        self.tree_carrinho = ttk.Treeview(self, columns=colunas, show="headings", height=10)
        self.tree_carrinho.heading("id", text="ID")
        self.tree_carrinho.heading("produto", text="Produto")
        self.tree_carrinho.heading("qtd", text="Qtd")
        self.tree_carrinho.heading("unit", text="Preço Unit.")
        self.tree_carrinho.heading("subtotal", text="Subtotal")

        self.tree_carrinho.column("id", width=45)
        self.tree_carrinho.column("produto", width=340)
        self.tree_carrinho.column("qtd", width=65)
        self.tree_carrinho.column("unit", width=110)
        self.tree_carrinho.column("subtotal", width=110)
        self.tree_carrinho.pack(fill="both", expand=True, padx=10, pady=5)

        self.tree_carrinho.bind("<Double-1>", lambda e: self.abrir_ajuste_item())

        # Barra de ações do carrinho
        frame_acoes_carrinho = ttk.Frame(self)
        frame_acoes_carrinho.pack(fill="x", padx=10, pady=(2, 6))

        ttk.Button(
            frame_acoes_carrinho, text="Ajustar Item (Preço / Desc.)", command=self.abrir_ajuste_item
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            frame_acoes_carrinho, text="Desc. / Acrésc. no Total", command=self.abrir_ajuste_total
        ).pack(side="left", padx=6)

        ttk.Button(
            frame_acoes_carrinho, text="Remover Item", command=self.remover_item
        ).pack(side="right", padx=(6, 0))

        ttk.Button(
            frame_acoes_carrinho, text="Limpar Carrinho", command=self.limpar_carrinho
        ).pack(side="right", padx=6)

        # Painel de Pagamento e Fechamento
        frame_pagamento = ttk.LabelFrame(self, text="Pagamento e Fechamento")
        frame_pagamento.pack(fill="x", padx=10, pady=6)

        ttk.Label(frame_pagamento, text="Forma de Pagamento:").grid(row=0, column=0, padx=6, pady=8, sticky="w")
        self.combo_pagamento = ttk.Combobox(
            frame_pagamento,
            values=["Pix", "Dinheiro", "Cartão de Débito", "Cartão de Crédito", "Pagamento Misto"],
            state="readonly",
            width=20,
        )
        self.combo_pagamento.set("Pix")
        self.combo_pagamento.grid(row=0, column=1, padx=5, sticky="w")
        self.combo_pagamento.bind("<<ComboboxSelected>>", self.ao_mudar_pagamento)

        self.btn_dividir = ttk.Button(
            frame_pagamento, text="Dividir Pagamento", command=self.abrir_modal_pagamento_misto
        )
        self.btn_dividir.grid(row=0, column=2, padx=6, sticky="w")

        ttk.Label(frame_pagamento, text="Recebido em Dinheiro (R$):").grid(row=0, column=3, padx=(10, 4), sticky="w")
        self.entry_recebido = ttk.Entry(frame_pagamento, width=11, state="disabled")
        self.entry_recebido.grid(row=0, column=4, padx=4, sticky="w")
        self.entry_recebido.bind("<KeyRelease>", self.calcular_troco)

        cores = tema.obter_cores()
        self.label_status_pgto = ttk.Label(
            frame_pagamento, text="Troco: R$ 0.00", font=("Arial", 9, "bold"), foreground=cores["azul"]
        )
        self.label_status_pgto.grid(row=1, column=0, columnspan=5, padx=6, pady=(0, 6), sticky="w")

        # Rodapé Total e Finalizar
        frame_rodape = ttk.Frame(self)
        frame_rodape.pack(fill="x", padx=10, pady=8)

        self.label_total = ttk.Label(frame_rodape, text="Total: R$ 0.00", font=("Arial", 15, "bold"))
        self.label_total.pack(side="left")

        ttk.Button(frame_rodape, text="Finalizar Venda", command=self.finalizar_venda).pack(side="right", padx=5)

    def atualizar_cores_tema(self):
        self.atualizar_status_pagamento()

    def atualizar_dados(self):
        produtos = db.listar_produtos()
        # Oculta itens com estoque zerado da busca e da lista
        self.todas_opcoes_produtos = [
            f"{p[0]} - {p[1]} (R$ {p[3]:.2f} | Est: {p[4]})" for p in produtos if p[4] > 0
        ]
        self.combo_produtos["values"] = self.todas_opcoes_produtos

    # --- BUSCA DINÂMICA SEM ROUBAR FOCO ---
    def ao_clicar_combobox(self, event=None):
        self.fechar_popup()
        if not self.combo_produtos.get().strip():
            self.combo_produtos["values"] = self.todas_opcoes_produtos

    def ao_digitar_produto(self, event=None):
        if event and event.keysym in ("Up", "Down", "Left", "Right", "Return", "Tab", "Escape", "Shift_L", "Shift_R", "Control_L", "Control_R"):
            return

        termo = self.combo_produtos.get().strip().lower()
        if not termo:
            self.combo_produtos["values"] = self.todas_opcoes_produtos
            self.fechar_popup()
            return

        filtradas = []
        for op in self.todas_opcoes_produtos:
            parte_principal = op.split(" (R$")[0].lower()
            if termo in parte_principal:
                filtradas.append(op)

        self.combo_produtos["values"] = filtradas

        if filtradas:
            self.exibir_popup_sugestoes(filtradas)
        else:
            self.fechar_popup()

    def exibir_popup_sugestoes(self, itens):
        cores = tema.obter_cores()

        if self.popup_lista is None or not self.popup_lista.winfo_exists():
            self.popup_lista = tk.Toplevel(self)
            self.popup_lista.wm_overrideredirect(True)
            self.popup_lista.attributes("-topmost", True)

            frame_borda = tk.Frame(self.popup_lista, bg=cores["borda"], bd=1)
            frame_borda.pack(fill="both", expand=True)

            self.listbox_sugestoes = tk.Listbox(
                frame_borda,
                bg=cores["bg_input"],
                fg=cores["fg"],
                selectbackground=cores["selecao"],
                selectforeground="#ffffff" if tema.tema_atual == "escuro" else cores["fg"],
                activestyle="none",
                relief="flat",
                borderwidth=0,
                font=("Arial", 9),
                takefocus=0,
            )
            self.listbox_sugestoes.pack(fill="both", expand=True)
            self.listbox_sugestoes.bind("<ButtonRelease-1>", self.confirmar_clique_popup)

        self.listbox_sugestoes.configure(
            bg=cores["bg_input"],
            fg=cores["fg"],
            selectbackground=cores["selecao"],
            selectforeground="#ffffff" if tema.tema_atual == "escuro" else cores["fg"],
        )

        self.listbox_sugestoes.delete(0, tk.END)
        for item in itens:
            self.listbox_sugestoes.insert(tk.END, item)

        self.combo_produtos.update_idletasks()
        x = self.combo_produtos.winfo_rootx()
        y = self.combo_produtos.winfo_rooty() + self.combo_produtos.winfo_height()
        largura = self.combo_produtos.winfo_width()
        altura_linhas = min(len(itens), 8)
        altura_px = max(altura_linhas * 22 + 4, 26)

        self.popup_lista.geometry(f"{largura}x{altura_px}+{x}+{y}")

    def fechar_popup(self):
        if self.popup_lista is not None and self.popup_lista.winfo_exists():
            self.popup_lista.destroy()
        self.popup_lista = None
        self.listbox_sugestoes = None

    def mover_selecao_popup(self, event):
        if self.popup_lista is None or not self.popup_lista.winfo_exists() or self.listbox_sugestoes is None:
            return

        total = self.listbox_sugestoes.size()
        if total == 0:
            return

        atual = self.listbox_sugestoes.curselection()
        if not atual:
            novo_idx = 0 if event.keysym == "Down" else total - 1
        else:
            idx = atual[0]
            novo_idx = (idx + 1) % total if event.keysym == "Down" else (idx - 1) % total

        self.listbox_sugestoes.selection_clear(0, tk.END)
        self.listbox_sugestoes.selection_set(novo_idx)
        self.listbox_sugestoes.see(novo_idx)
        return "break"

    def confirmar_clique_popup(self, event=None):
        if self.listbox_sugestoes is None:
            return
        sel = self.listbox_sugestoes.curselection()
        if sel:
            valor = self.listbox_sugestoes.get(sel[0])
            self.combo_produtos.set(valor)
            self.fechar_popup()
            self.combo_produtos.icursor(tk.END)

    def ao_pressionar_enter_produto(self, event=None):
        if self.popup_lista is not None and self.popup_lista.winfo_exists() and self.listbox_sugestoes is not None:
            sel = self.listbox_sugestoes.curselection()
            if sel:
                self.combo_produtos.set(self.listbox_sugestoes.get(sel[0]))
                self.fechar_popup()
                self.adicionar_carrinho()
                return

        self.fechar_popup()
        self.adicionar_carrinho()

    def ao_mudar_pagamento(self, event=None):
        forma = self.combo_pagamento.get()
        if forma == "Dinheiro":
            self.pagamentos_mistos = None
            self.entry_recebido.config(state="normal")
            self.calcular_troco()
        elif forma == "Pagamento Misto":
            self.entry_recebido.delete(0, tk.END)
            self.entry_recebido.config(state="disabled")
            self.abrir_modal_pagamento_misto()
        else:
            self.pagamentos_mistos = None
            self.entry_recebido.delete(0, tk.END)
            self.entry_recebido.config(state="disabled")
            self.atualizar_status_pagamento()

    def atualizar_status_pagamento(self):
        cores = tema.obter_cores()
        forma = self.combo_pagamento.get()

        if forma == "Dinheiro":
            self.calcular_troco()
        elif forma == "Pagamento Misto":
            if self.pagamentos_mistos:
                partes = [f"{k}: R$ {v:.2f}" for k, v in self.pagamentos_mistos.items() if v > 0]
                resumo = "  |  ".join(partes)
                self.label_status_pgto.config(text=f"Divisão definida -> {resumo}", foreground=cores["verde"])
            else:
                self.label_status_pgto.config(
                    text="Clique em 'Dividir Pagamento' para informar os valores de cada forma.",
                    foreground=cores["vermelho"],
                )
        else:
            self.label_status_pgto.config(text="Troco: R$ 0.00", foreground=cores["azul"])

    def calcular_troco(self, event=None):
        cores = tema.obter_cores()
        if self.combo_pagamento.get() != "Dinheiro":
            self.atualizar_status_pagamento()
            return
        try:
            recebido = float(self.entry_recebido.get().replace(",", "."))
            troco = recebido - self.total_atual
            if troco >= 0:
                self.label_status_pgto.config(text=f"Troco: R$ {troco:.2f}", foreground=cores["verde"])
            else:
                self.label_status_pgto.config(text=f"Falta: R$ {abs(troco):.2f}", foreground=cores["vermelho"])
        except ValueError:
            self.label_status_pgto.config(text="Troco: R$ 0.00", foreground=cores["azul"])

    # --- MODAL DE PAGAMENTO MISTO ---
    def abrir_modal_pagamento_misto(self):
        if not self.carrinho or self.total_atual <= 0:
            messagebox.showwarning("Aviso", "Adicione itens ao carrinho antes de dividir o pagamento.")
            if self.combo_pagamento.get() == "Pagamento Misto":
                self.combo_pagamento.set("Pix")
                self.atualizar_status_pagamento()
            return

        self.combo_pagamento.set("Pagamento Misto")
        self.entry_recebido.delete(0, tk.END)
        self.entry_recebido.config(state="disabled")

        cores = tema.obter_cores()
        modal = tk.Toplevel(self)
        modal.title("Dividir Pagamento (Pagamento Misto)")
        modal.geometry("410x340")
        modal.resizable(False, False)
        modal.configure(bg=cores["bg"])
        modal.grab_set()

        container = ttk.Frame(modal)
        container.pack(fill="both", expand=True, padx=16, pady=12)

        ttk.Label(
            container, text=f"Total da Venda: R$ {self.total_atual:.2f}", font=("Arial", 11, "bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        formas = ["Dinheiro", "Pix", "Cartão de Débito", "Cartão de Crédito"]
        entradas = {}
        valores_iniciais = self.pagamentos_mistos or {}

        for idx, forma in enumerate(formas, start=1):
            ttk.Label(container, text=f"{forma} (R$):").grid(row=idx, column=0, sticky="w", pady=6)
            ent = ttk.Entry(container, width=16)
            val_ini = valores_iniciais.get(forma, 0.0)
            ent.insert(0, f"{val_ini:.2f}" if val_ini > 0 else "0.00")
            ent.grid(row=idx, column=1, padx=10, sticky="w")
            entradas[forma] = ent

        label_resumo_modal = ttk.Label(
            container, text=f"Falta informar: R$ {self.total_atual:.2f}", font=("Arial", 10, "bold"), foreground=cores["vermelho"]
        )
        label_resumo_modal.grid(row=5, column=0, columnspan=2, sticky="w", pady=(12, 6))

        def ler_valores():
            dados = {}
            for forma, ent in entradas.items():
                txt = ent.get().strip().replace(",", ".")
                val = float(txt) if txt else 0.0
                if val < 0:
                    raise ValueError
                dados[forma] = round(val, 2)
            return dados

        def recalcular_modal(event=None):
            try:
                dados = ler_valores()
            except ValueError:
                label_resumo_modal.config(text="Digite apenas valores numéricos válidos.", foreground=cores["vermelho"])
                return

            soma = round(sum(dados.values()), 2)
            diferenca = round(soma - self.total_atual, 2)

            if diferenca < 0:
                label_resumo_modal.config(
                    text=f"Soma: R$ {soma:.2f}  |  Falta: R$ {abs(diferenca):.2f}", foreground=cores["vermelho"]
                )
            elif diferenca == 0:
                label_resumo_modal.config(
                    text=f"Soma: R$ {soma:.2f}  |  Valor exato fechado!", foreground=cores["verde"]
                )
            else:
                if dados["Dinheiro"] >= diferenca:
                    label_resumo_modal.config(
                        text=f"Soma: R$ {soma:.2f}  |  Troco (Dinheiro): R$ {diferenca:.2f}", foreground=cores["azul"]
                    )
                else:
                    label_resumo_modal.config(
                        text=f"Excesso de R$ {diferenca:.2f} sem dinheiro suficiente para troco.",
                        foreground=cores["vermelho"],
                    )

        for ent in entradas.values():
            ent.bind("<KeyRelease>", recalcular_modal)

        recalcular_modal()

        def confirmar_divisao():
            try:
                dados = ler_valores()
            except ValueError:
                messagebox.showerror("Erro", "Verifique os valores digitados.", parent=modal)
                return

            soma = round(sum(dados.values()), 2)
            diferenca = round(soma - self.total_atual, 2)

            if diferenca < 0:
                messagebox.showwarning(
                    "Valor Incompleto", f"Ainda faltam R$ {abs(diferenca):.2f} para fechar o total.", parent=modal
                )
                return

            if diferenca > 0:
                if dados["Dinheiro"] >= diferenca:
                    dados["Dinheiro"] = round(dados["Dinheiro"] - diferenca, 2)
                else:
                    messagebox.showwarning(
                        "Valor Excedente",
                        "A soma ultrapassa o total da venda e não há valor em Dinheiro suficiente para dar troco.",
                        parent=modal,
                    )
                    return

            formas_ativas = {k: v for k, v in dados.items() if v > 0}
            if len(formas_ativas) == 0:
                messagebox.showwarning("Aviso", "Informe pelo menos um valor.", parent=modal)
                return

            self.pagamentos_mistos = formas_ativas
            self.atualizar_status_pagamento()
            modal.destroy()

        ttk.Button(container, text="Confirmar Divisão", command=confirmar_divisao).grid(
            row=6, column=0, columnspan=2, pady=12
        )

    def adicionar_carrinho(self):
        self.fechar_popup()
        selecao = self.combo_produtos.get().strip()
        if not selecao:
            return

        prod_id = None
        if " - " in selecao and selecao.split(" - ")[0].isdigit():
            prod_id = int(selecao.split(" - ")[0])
        elif selecao.isdigit():
            prod_id = int(selecao)
        else:
            opcoes_atuais = self.combo_produtos["values"]
            if len(opcoes_atuais) == 1 and " - " in opcoes_atuais[0]:
                prod_id = int(opcoes_atuais[0].split(" - ")[0])
            else:
                messagebox.showwarning("Seleção Necessária", "Selecione um item na lista ou digite o ID exato do produto.")
                return

        try:
            qtd = int(self.entry_qtd.get())
            if qtd <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Informe uma quantidade válida.")
            return

        prod = db.obter_produto(prod_id)
        if not prod:
            messagebox.showwarning("Não Encontrado", f"Produto com ID {prod_id} não encontrado.")
            return

        qtd_no_carrinho = sum(item["qtd"] for item in self.carrinho if item["id"] == prod_id)
        if (qtd + qtd_no_carrinho) > prod[4]:
            messagebox.showwarning("Estoque Insuficiente", f"Disponível em estoque: {prod[4]} un.")
            return

        custo_unit = prod[2]
        preco_unit = prod[3]
        subtotal = round(preco_unit * qtd, 2)
        lucro = round(subtotal - (custo_unit * qtd), 2)

        self.carrinho.append({
            "id": prod_id,
            "nome": prod[1],
            "qtd": qtd,
            "custo": custo_unit,
            "unit": preco_unit,
            "subtotal": subtotal,
            "lucro": lucro,
        })
        self.combo_produtos.set("")
        self.combo_produtos["values"] = self.todas_opcoes_produtos
        self.entry_qtd.delete(0, tk.END)
        self.entry_qtd.insert(0, "1")
        self.pagamentos_mistos = None
        self.atualizar_carrinho()

    # --- AJUSTE DE ITEM INDIVIDUAL ---
    def abrir_ajuste_item(self):
        selecionado = self.tree_carrinho.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um item no carrinho para ajustar o valor.")
            return

        indice = self.tree_carrinho.index(selecionado[0])
        item = self.carrinho[indice]

        cores = tema.obter_cores()
        modal = tk.Toplevel(self)
        modal.title("Ajustar Preço do Item")
        modal.geometry("390x270")
        modal.resizable(False, False)
        modal.configure(bg=cores["bg"])
        modal.grab_set()

        container = ttk.Frame(modal)
        container.pack(fill="both", expand=True, padx=14, pady=12)

        ttk.Label(container, text=f"Item: {item['nome']}", font=("Arial", 9, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 4)
        )
        ttk.Label(
            container,
            text=f"Qtd: {item['qtd']}  |  Unitário atual: R$ {item['unit']:.2f}  |  Subtotal: R$ {item['subtotal']:.2f}",
            foreground=cores["fg_suave"],
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 12))

        ttk.Label(container, text="Operação:").grid(row=2, column=0, sticky="w", pady=6)
        combo_op = ttk.Combobox(
            container,
            values=["Novo Preço Unitário (R$)", "Desconto (%)", "Desconto (R$)", "Acréscimo (%)", "Acréscimo (R$)"],
            state="readonly",
            width=24,
        )
        combo_op.set("Novo Preço Unitário (R$)")
        combo_op.grid(row=2, column=1, sticky="w", padx=8)

        ttk.Label(container, text="Valor:").grid(row=3, column=0, sticky="w", pady=6)
        ent_valor = ttk.Entry(container, width=16)
        ent_valor.insert(0, f"{item['unit']:.2f}")
        ent_valor.grid(row=3, column=1, sticky="w", padx=8)
        ent_valor.focus()
        ent_valor.select_range(0, tk.END)

        def aplicar_item():
            try:
                val = float(ent_valor.get().replace(",", "."))
                if val < 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Erro", "Digite um valor numérico válido.", parent=modal)
                return

            op = combo_op.get()
            qtd = item["qtd"]
            subtotal_atual = item["subtotal"]

            if op == "Novo Preço Unitário (R$)":
                novo_unit = val
                novo_subtotal = round(novo_unit * qtd, 2)
            elif op == "Desconto (%)":
                novo_subtotal = round(subtotal_atual * (1 - val / 100), 2)
                novo_unit = round(novo_subtotal / qtd, 2)
            elif op == "Desconto (R$)":
                novo_subtotal = round(subtotal_atual - val, 2)
                novo_unit = round(novo_subtotal / qtd, 2)
            elif op == "Acréscimo (%)":
                novo_subtotal = round(subtotal_atual * (1 + val / 100), 2)
                novo_unit = round(novo_subtotal / qtd, 2)
            elif op == "Acréscimo (R$)":
                novo_subtotal = round(subtotal_atual + val, 2)
                novo_unit = round(novo_subtotal / qtd, 2)

            if novo_subtotal < 0:
                messagebox.showerror("Erro", "O valor final do item não pode ser negativo.", parent=modal)
                return

            item["unit"] = novo_unit
            item["subtotal"] = novo_subtotal
            item["lucro"] = round(novo_subtotal - (item["custo"] * qtd), 2)

            self.pagamentos_mistos = None
            self.atualizar_carrinho()
            modal.destroy()

        ttk.Button(container, text="Aplicar Alteração", command=aplicar_item).grid(
            row=4, column=0, columnspan=2, pady=16
        )

    # --- AJUSTE NO TOTAL DO CARRINHO ---
    def abrir_ajuste_total(self):
        if not self.carrinho or self.total_atual <= 0:
            messagebox.showwarning("Aviso", "Adicione itens ao carrinho antes de aplicar desconto ou acréscimo.")
            return

        cores = tema.obter_cores()
        modal = tk.Toplevel(self)
        modal.title("Desconto ou Acréscimo no Total")
        modal.geometry("390x260")
        modal.resizable(False, False)
        modal.configure(bg=cores["bg"])
        modal.grab_set()

        container = ttk.Frame(modal)
        container.pack(fill="both", expand=True, padx=14, pady=12)

        ttk.Label(
            container, text=f"Total Atual do Carrinho: R$ {self.total_atual:.2f}", font=("Arial", 10, "bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        ttk.Label(container, text="Tipo de Ajuste:").grid(row=1, column=0, sticky="w", pady=6)
        combo_tipo = ttk.Combobox(
            container,
            values=[
                "Valor Final Fechado (R$)",
                "Desconto (%)",
                "Desconto (R$)",
                "Acréscimo (%)",
                "Acréscimo (R$)",
            ],
            state="readonly",
            width=24,
        )
        combo_tipo.set("Valor Final Fechado (R$)")
        combo_tipo.grid(row=1, column=1, sticky="w", padx=8)

        ttk.Label(container, text="Valor:").grid(row=2, column=0, sticky="w", pady=6)
        ent_valor = ttk.Entry(container, width=16)
        ent_valor.insert(0, f"{self.total_atual:.2f}")
        ent_valor.grid(row=2, column=1, sticky="w", padx=8)
        ent_valor.focus()
        ent_valor.select_range(0, tk.END)

        def aplicar_total():
            try:
                val = float(ent_valor.get().replace(",", "."))
                if val < 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Erro", "Digite um valor numérico válido.", parent=modal)
                return

            tipo = combo_tipo.get()
            total_antigo = self.total_atual

            if tipo == "Valor Final Fechado (R$)":
                novo_total = round(val, 2)
            elif tipo == "Desconto (%)":
                novo_total = round(total_antigo * (1 - val / 100), 2)
            elif tipo == "Desconto (R$)":
                novo_total = round(total_antigo - val, 2)
            elif tipo == "Acréscimo (%)":
                novo_total = round(total_antigo * (1 + val / 100), 2)
            elif tipo == "Acréscimo (R$)":
                novo_total = round(total_antigo + val, 2)

            if novo_total < 0:
                messagebox.showerror("Erro", "O total da venda não pode ficar negativo.", parent=modal)
                return

            fator = novo_total / total_antigo
            acumulado = 0.0

            for i, item in enumerate(self.carrinho):
                if i < len(self.carrinho) - 1:
                    novo_sub = round(item["subtotal"] * fator, 2)
                    acumulado = round(acumulado + novo_sub, 2)
                else:
                    novo_sub = round(novo_total - acumulado, 2)

                item["subtotal"] = novo_sub
                item["unit"] = round(novo_sub / item["qtd"], 2)
                item["lucro"] = round(novo_sub - (item["custo"] * item["qtd"]), 2)

            self.pagamentos_mistos = None
            self.atualizar_carrinho()
            modal.destroy()

        ttk.Button(container, text="Aplicar no Total", command=aplicar_total).grid(
            row=3, column=0, columnspan=2, pady=16
        )

    def remover_item(self):
        selecionado = self.tree_carrinho.selection()
        if not selecionado:
            return
        indice = self.tree_carrinho.index(selecionado[0])
        self.carrinho.pop(indice)
        self.pagamentos_mistos = None
        self.atualizar_carrinho()

    def atualizar_carrinho(self):
        for item in self.tree_carrinho.get_children():
            self.tree_carrinho.delete(item)

        self.total_atual = 0.0
        for item in self.carrinho:
            self.tree_carrinho.insert("", tk.END, values=(
                item["id"], item["nome"], item["qtd"], f"R$ {item['unit']:.2f}", f"R$ {item['subtotal']:.2f}"
            ))
            self.total_atual = round(self.total_atual + item["subtotal"], 2)

        self.label_total.config(text=f"Total: R$ {self.total_atual:.2f}")
        self.atualizar_status_pagamento()

    def limpar_carrinho(self):
        self.carrinho = []
        self.pagamentos_mistos = None
        self.entry_recebido.delete(0, tk.END)
        self.atualizar_carrinho()

    def finalizar_venda(self):
        if not self.carrinho:
            messagebox.showwarning("Aviso", "O carrinho está vazio.")
            return

        forma_pgto = self.combo_pagamento.get()

        if forma_pgto == "Pagamento Misto":
            if not self.pagamentos_mistos:
                messagebox.showwarning("Aviso", "Clique em 'Dividir Pagamento' e confirme os valores antes de finalizar.")
                return
            soma_mista = round(sum(self.pagamentos_mistos.values()), 2)
            if soma_mista != self.total_atual:
                messagebox.showwarning(
                    "Valor Divergente",
                    "O total do carrinho foi alterado após dividir o pagamento. Clique em 'Dividir Pagamento' novamente.",
                )
                return
            pagamentos_para_salvar = self.pagamentos_mistos
            resumo_msg = "Misto (" + " + ".join(f"{k}: R$ {v:.2f}" for k, v in pagamentos_para_salvar.items()) + ")"

        elif forma_pgto == "Dinheiro":
            try:
                recebido = float(self.entry_recebido.get().replace(",", "."))
                if recebido < self.total_atual:
                    messagebox.showwarning("Valor Insuficiente", "O valor recebido é menor que o total da venda.")
                    return
            except ValueError:
                messagebox.showwarning("Aviso", "Digite o valor recebido em dinheiro para calcular o troco.")
                return
            pagamentos_para_salvar = {"Dinheiro": self.total_atual}
            resumo_msg = "Dinheiro"

        else:
            pagamentos_para_salvar = {forma_pgto: self.total_atual}
            resumo_msg = forma_pgto

        db.registrar_venda(self.carrinho, pagamentos_para_salvar)
        self.limpar_carrinho()
        self.atualizar_dados()
        messagebox.showinfo("Sucesso", f"Venda finalizada ({resumo_msg})!")