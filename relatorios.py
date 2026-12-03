import tkinter as tk
from tkinter import ttk, messagebox
import database as db
import tema

class TelaRelatorios(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.montar_interface()
        self.atualizar_dados()

    def montar_interface(self):
        cores = tema.obter_cores()

        # --- BLOCO 1: CONTROLE DE CAIXA DIÁRIO (DINHEIRO) ---
        frame_caixa = ttk.LabelFrame(self, text="Controle de Caixa Diário (Foco em Dinheiro)")
        frame_caixa.pack(fill="x", padx=10, pady=(6, 4))

        self.label_status_caixa = ttk.Label(
            frame_caixa, text="Status: NÃO ABERTO", font=("Arial", 9, "bold"), foreground=cores["vermelho"]
        )
        self.label_status_caixa.grid(row=0, column=0, padx=10, pady=5, sticky="w")

        ttk.Label(frame_caixa, text="Abertura (R$):").grid(row=0, column=1, padx=(8, 4), sticky="w")
        self.entry_abertura = ttk.Entry(frame_caixa, width=11)
        self.entry_abertura.grid(row=0, column=2, padx=4, sticky="w")

        self.btn_abrir_caixa = ttk.Button(frame_caixa, text="Abrir Caixa", command=self.acao_abrir_caixa)
        self.btn_abrir_caixa.grid(row=0, column=3, padx=5, sticky="w")

        self.label_info_anterior = ttk.Label(
            frame_caixa, text="(Anterior: R$ 0.00)", foreground=cores["fg_suave"], font=("Arial", 8)
        )
        self.label_info_anterior.grid(row=0, column=4, padx=5, sticky="w")

        self.btn_fechar_caixa = ttk.Button(
            frame_caixa, text="Fechar Caixa / Resumo", command=self.abrir_modal_fechamento
        )
        self.btn_fechar_caixa.grid(row=0, column=5, padx=10, sticky="e")

        self.label_dinheiro_dia = ttk.Label(
            frame_caixa, text="Vendas Dinheiro: R$ 0.00  |  Sup: R$ 0.00  |  Sang: R$ 0.00", font=("Arial", 8)
        )
        self.label_dinheiro_dia.grid(row=1, column=0, columnspan=3, padx=10, pady=(2, 6), sticky="w")

        self.label_gaveta_esperada = ttk.Label(
            frame_caixa,
            text="Saldo Gaveta: R$ 0.00",
            font=("Arial", 9, "bold"),
            foreground=cores["azul"],
        )
        self.label_gaveta_esperada.grid(row=1, column=3, padx=6, pady=(2, 6), sticky="w")

        frame_btns_mov = ttk.Frame(frame_caixa)
        frame_btns_mov.grid(row=1, column=4, columnspan=2, padx=10, pady=(2, 6), sticky="e")

        ttk.Button(
            frame_btns_mov, text="+ Suprimento", command=lambda: self.abrir_modal_movimentacao("SUPRIMENTO")
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            frame_btns_mov, text="- Sangria", command=lambda: self.abrir_modal_movimentacao("SANGRIA")
        ).pack(side="left")

        # --- BLOCO 2: RESUMO DE ESTOQUE E VENDAS ---
        frame_resumo = ttk.LabelFrame(self, text="Resumo Geral (Estoque Atual e Vendas Acumuladas)")
        frame_resumo.pack(fill="x", padx=10, pady=3)

        self.label_custo_estoque = ttk.Label(
            frame_resumo, text="Custo em Estoque: R$ 0.00 (0 un.)", font=("Arial", 9, "bold"), foreground=cores["vermelho"]
        )
        self.label_custo_estoque.grid(row=0, column=0, padx=10, pady=6, sticky="w")

        self.label_faturamento = ttk.Label(
            frame_resumo, text="Faturamento: R$ 0.00", font=("Arial", 9, "bold")
        )
        self.label_faturamento.grid(row=0, column=1, padx=12, pady=6, sticky="w")

        self.label_lucro = ttk.Label(
            frame_resumo, text="Lucro Líquido: R$ 0.00", font=("Arial", 9, "bold"), foreground=cores["verde"]
        )
        self.label_lucro.grid(row=0, column=2, padx=12, pady=6, sticky="w")

        self.label_digitais_dia = ttk.Label(
            frame_resumo, text="Pix/Cartões (Hoje): R$ 0.00", font=("Arial", 9)
        )
        self.label_digitais_dia.grid(row=0, column=3, padx=10, pady=6, sticky="w")

        # --- BLOCO 3: ABAS DE HISTÓRICO ---
        self.sub_abas = ttk.Notebook(self)
        self.sub_abas.pack(fill="both", expand=True, padx=10, pady=(4, 6))

        aba_hist_vendas = ttk.Frame(self.sub_abas)
        aba_hist_caixa = ttk.Frame(self.sub_abas)

        self.sub_abas.add(aba_hist_vendas, text="Histórico de Vendas (Botão direito para cancelar)")
        self.sub_abas.add(aba_hist_caixa, text="Suprimentos e Sangrias (Botão direito para excluir)")

        # Tabela 1: Vendas
        colunas_vendas = ("id", "data", "cliente", "produto", "qtd", "pagamento", "custo", "total", "lucro")
        self.tree_vendas = ttk.Treeview(aba_hist_vendas, columns=colunas_vendas, show="headings", height=11)
        self.tree_vendas.heading("id", text="ID")
        self.tree_vendas.heading("data", text="Data / Hora")
        self.tree_vendas.heading("cliente", text="Cliente")
        self.tree_vendas.heading("produto", text="Produto")
        self.tree_vendas.heading("qtd", text="Qtd")
        self.tree_vendas.heading("pagamento", text="Pagamento")
        self.tree_vendas.heading("custo", text="Custo")
        self.tree_vendas.heading("total", text="Total Venda")
        self.tree_vendas.heading("lucro", text="Lucro Líquido")

        self.tree_vendas.column("id", width=36)
        self.tree_vendas.column("data", width=110)
        self.tree_vendas.column("cliente", width=125)
        self.tree_vendas.column("produto", width=180)
        self.tree_vendas.column("qtd", width=40)
        self.tree_vendas.column("pagamento", width=125)
        self.tree_vendas.column("custo", width=80)
        self.tree_vendas.column("total", width=85)
        self.tree_vendas.column("lucro", width=85)
        self.tree_vendas.pack(fill="both", expand=True, padx=4, pady=4)

        self.menu_vendas = tk.Menu(self, tearoff=0)
        self.menu_vendas.add_command(label="Cancelar Venda (Estornar Tudo)", command=self.cancelar_venda_selecionada)
        self.tree_vendas.bind("<Button-3>", self.abrir_menu_vendas)

        # Tabela 2: Suprimentos e Sangrias
        colunas_mov = ("id", "data", "tipo", "descricao", "valor")
        self.tree_movs = ttk.Treeview(aba_hist_caixa, columns=colunas_mov, show="headings", height=11)
        self.tree_movs.heading("id", text="ID")
        self.tree_movs.heading("data", text="Data / Hora")
        self.tree_movs.heading("tipo", text="Operação")
        self.tree_movs.heading("descricao", text="Descrição / Motivo")
        self.tree_movs.heading("valor", text="Valor (Dinheiro)")

        self.tree_movs.column("id", width=45)
        self.tree_movs.column("data", width=130)
        self.tree_movs.column("tipo", width=120)
        self.tree_movs.column("descricao", width=380)
        self.tree_movs.column("valor", width=130)
        self.tree_movs.pack(fill="both", expand=True, padx=4, pady=4)

        self.menu_movs = tk.Menu(self, tearoff=0)
        self.menu_movs.add_command(label="Cancelar / Excluir Movimentação", command=self.cancelar_movimentacao_selecionada)
        self.tree_movs.bind("<Button-3>", self.abrir_menu_movs)

    def atualizar_cores_tema(self):
        cores = tema.obter_cores()
        self.label_custo_estoque.config(foreground=cores["vermelho"])
        self.label_lucro.config(foreground=cores["verde"])
        self.label_gaveta_esperada.config(foreground=cores["azul"])
        self.label_info_anterior.config(foreground=cores["fg_suave"])
        self.atualizar_dados()

    # --- MENUS DE BOTÃO DIREITO ---
    def abrir_menu_vendas(self, event):
        linha_id = self.tree_vendas.identify_row(event.y)
        if linha_id:
            self.tree_vendas.selection_set(linha_id)
            cores = tema.obter_cores()
            self.menu_vendas.configure(
                bg=cores["bg_secundario"], fg=cores["fg"], activebackground=cores["destaque"], activeforeground="#ffffff"
            )
            self.menu_vendas.tk_popup(event.x_root, event.y_root)

    def abrir_menu_movs(self, event):
        linha_id = self.tree_movs.identify_row(event.y)
        if linha_id:
            self.tree_movs.selection_set(linha_id)
            cores = tema.obter_cores()
            self.menu_movs.configure(
                bg=cores["bg_secundario"], fg=cores["fg"], activebackground=cores["destaque"], activeforeground="#ffffff"
            )
            self.menu_movs.tk_popup(event.x_root, event.y_root)

    def cancelar_venda_selecionada(self):
        selecionado = self.tree_vendas.selection()
        if not selecionado:
            return

        valores = self.tree_vendas.item(selecionado[0], "values")
        venda_id = int(valores[0])
        detalhes = db.obter_detalhes_cancelamento(venda_id)
        if not detalhes:
            return

        if detalhes["eh_mista"]:
            lista_itens = "\n".join(
                f"• {nome} ({qtd} un.) - R$ {sub:.2f}" for _, _, nome, qtd, sub in detalhes["itens"]
            )
            partes_estorno = []
            if detalhes["troca_descricao"]:
                partes_estorno.append(f"• Remover do estoque (Troca): {detalhes['troca_descricao']}")
            for forma, val in detalhes["pagamentos"]:
                partes_estorno.append(f"• Estornar {forma}: R$ {val:.2f}")

            lista_pgtos = "\n".join(partes_estorno) if partes_estorno else "• Sem valores financeiros adicionais"
            cabecalho_cli = f"Cliente: {detalhes['cliente_nome']}\n" if detalhes["cliente_nome"] else ""

            mensagem = (
                f"Esta venda será cancelada por completo.\n{cabecalho_cli}\n"
                f"Itens que retornarão ao estoque:\n{lista_itens}\n\n"
                f"Movimentações que serão desfeitas:\n{lista_pgtos}\n\n"
                "Deseja confirmar o cancelamento completo?"
            )
        else:
            _, _, prod_nome, qtd, total_venda = detalhes["itens"][0]
            mensagem = (
                "Deseja realmente cancelar esta venda?\n\n"
                f"Produto: {prod_nome}\n"
                f"Quantidade: {qtd} un. (voltarão ao estoque)\n"
                f"Valor: R$ {total_venda:.2f} ({detalhes['forma_pagamento']})"
            )

        if not messagebox.askyesno("Confirmar Cancelamento", mensagem):
            return

        db.cancelar_venda(venda_id)
        self.atualizar_dados()
        messagebox.showinfo("Venda Cancelada", "Venda cancelada, valores estornados e estoque atualizado.")

    def cancelar_movimentacao_selecionada(self):
        selecionado = self.tree_movs.selection()
        if not selecionado:
            return

        valores = self.tree_movs.item(selecionado[0], "values")
        mov_id = int(valores[0])
        tipo = valores[2]
        descricao = valores[3]
        valor_txt = valores[4]

        if not messagebox.askyesno(
            "Confirmar Exclusão",
            f"Deseja cancelar e excluir este registro?\n\n"
            f"Tipo: {tipo}\n"
            f"Descrição: {descricao}\n"
            f"Valor: {valor_txt}",
        ):
            return

        db.excluir_movimentacao_caixa(mov_id)
        self.atualizar_dados()
        messagebox.showinfo("Excluído", "Movimentação cancelada e saldo da gaveta atualizado.")

    def acao_abrir_caixa(self):
        try:
            valor = float(self.entry_abertura.get().replace(",", "."))
            if valor < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Digite um valor de abertura válido.")
            return

        db.abrir_caixa_hoje(round(valor, 2))
        self.atualizar_dados()
        messagebox.showinfo("Caixa Aberto", f"Caixa aberto hoje com R$ {valor:.2f} em dinheiro.")

    def abrir_modal_movimentacao(self, tipo):
        titulo = "Registrar Suprimento (Entrada em Dinheiro)" if tipo == "SUPRIMENTO" else "Registrar Sangria (Retirada em Dinheiro)"
        cores = tema.obter_cores()

        modal = tk.Toplevel(self)
        modal.title(titulo)
        modal.geometry("410x210")
        modal.resizable(False, False)
        modal.configure(bg=cores["bg"])
        modal.grab_set()

        container = ttk.Frame(modal)
        container.pack(fill="both", expand=True, padx=16, pady=12)

        cor_titulo = cores["verde"] if tipo == "SUPRIMENTO" else cores["vermelho"]
        ttk.Label(container, text=titulo, font=("Arial", 10, "bold"), foreground=cor_titulo).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 10)
        )

        ttk.Label(container, text="Descrição / Motivo:").grid(row=1, column=0, sticky="w", pady=6)
        ent_desc = ttk.Entry(container, width=30)
        ent_desc.grid(row=1, column=1, padx=8, sticky="w")
        ent_desc.focus()

        ttk.Label(container, text="Valor em Dinheiro (R$):").grid(row=2, column=0, sticky="w", pady=6)
        ent_valor = ttk.Entry(container, width=15)
        ent_valor.grid(row=2, column=1, padx=8, sticky="w")

        def salvar_mov():
            descricao = ent_desc.get().strip()
            if not descricao:
                messagebox.showwarning("Aviso", "Informe o nome/descrição da movimentação.", parent=modal)
                return
            try:
                valor = float(ent_valor.get().replace(",", "."))
                if valor <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Erro", "Informe um valor numérico maior que zero.", parent=modal)
                return

            db.registrar_movimentacao_caixa(tipo, descricao, valor)
            self.atualizar_dados()
            self.sub_abas.select(1)
            modal.destroy()
            nome_op = "Suprimento" if tipo == "SUPRIMENTO" else "Sangria"
            messagebox.showinfo("Registrado", f"{nome_op} de R$ {valor:.2f} registrado com sucesso!")

        ttk.Button(container, text="Confirmar Registro", command=salvar_mov).grid(
            row=3, column=0, columnspan=2, pady=14
        )

    def atualizar_dados(self):
        cores = tema.obter_cores()

        caixa_hoje = db.obter_caixa_hoje()
        ultimo_valor, ultima_data = db.obter_ultimo_fechamento()
        mov_hoje = db.obter_movimento_hoje()

        if ultima_data:
            self.label_info_anterior.config(text=f"(Ant. {ultima_data}: R$ {ultimo_valor:.2f})")
        else:
            self.label_info_anterior.config(text="(Sem anterior)")

        if not caixa_hoje:
            self.label_status_caixa.config(text="Status: NÃO ABERTO", foreground=cores["vermelho"])
            self.entry_abertura.config(state="normal")
            self.entry_abertura.delete(0, tk.END)
            self.entry_abertura.insert(0, f"{ultimo_valor:.2f}")
            self.btn_abrir_caixa.config(text="Abrir Caixa", state="normal")
            self.btn_fechar_caixa.config(state="disabled")
            abertura_atual = 0.0
        else:
            _, _, abertura_atual, fechamento_atual, status, _ = caixa_hoje
            self.entry_abertura.config(state="normal")
            self.entry_abertura.delete(0, tk.END)
            self.entry_abertura.insert(0, f"{abertura_atual:.2f}")

            if status == "ABERTO":
                self.label_status_caixa.config(text="Status: ABERTO", foreground=cores["verde"])
                self.btn_abrir_caixa.config(text="Atualizar", state="normal")
                self.btn_fechar_caixa.config(text="Fechar Caixa / Resumo", state="normal")
            else:
                self.label_status_caixa.config(
                    text=f"Status: FECHADO (R$ {fechamento_atual:.2f})", foreground=cores["azul"]
                )
                self.entry_abertura.config(state="disabled")
                self.btn_abrir_caixa.config(text="Reabrir", state="normal")
                self.btn_fechar_caixa.config(text="Ver Resumo", state="normal")

        saldo_esperado = (
            abertura_atual
            + mov_hoje["dinheiro"]
            + mov_hoje["suprimentos"]
            - mov_hoje["sangrias"]
        )
        self.label_dinheiro_dia.config(
            text=f"Vendas Din: R$ {mov_hoje['dinheiro']:.2f}  |  Suprimentos: +R$ {mov_hoje['suprimentos']:.2f}  |  Sangrias: -R$ {mov_hoje['sangrias']:.2f}"
        )
        self.label_gaveta_esperada.config(text=f"Saldo Gaveta: R$ {saldo_esperado:.2f}")
        self.label_digitais_dia.config(
            text=f"Pix/Cartões (Hoje): R$ {mov_hoje['outros_digitais']:.2f}"
        )

        custo_estoque, qtd_itens_estoque = db.obter_resumo_estoque()
        faturamento, _, lucro, _ = db.obter_resumo_financeiro()

        self.label_custo_estoque.config(text=f"Custo Estoque: R$ {custo_estoque:.2f} ({qtd_itens_estoque} un.)")
        self.label_faturamento.config(text=f"Faturamento: R$ {faturamento:.2f}")
        self.label_lucro.config(text=f"Lucro Líquido: R$ {lucro:.2f}")

        for item in self.tree_vendas.get_children():
            self.tree_vendas.delete(item)

        for v in db.listar_vendas():
            # v = (id, data, produto_nome, qtd, custo_total, total_venda, lucro_total, forma_pagamento, cliente_nome)
            self.tree_vendas.insert("", tk.END, values=(
                v[0],
                v[1],
                v[8],
                v[2],
                v[3],
                v[7],
                f"R$ {v[4]:.2f}",
                f"R$ {v[5]:.2f}",
                f"R$ {v[6]:.2f}",
            ))

        for item in self.tree_movs.get_children():
            self.tree_movs.delete(item)

        for m in db.listar_movimentacoes_caixa():
            sinal = "+" if m[2] == "SUPRIMENTO" else "-"
            self.tree_movs.insert("", tk.END, values=(
                m[0],
                m[1],
                m[2],
                m[3],
                f"{sinal} R$ {m[4]:.2f}",
            ))

    # --- MODAL DE FECHAMENTO DIÁRIO ---
    def abrir_modal_fechamento(self):
        caixa_hoje = db.obter_caixa_hoje()
        if not caixa_hoje:
            messagebox.showwarning("Aviso", "Abra o caixa do dia primeiro.")
            return

        _, data_fmt, abertura, fechamento_salvo, _, obs_salva = caixa_hoje
        mov = db.obter_movimento_hoje()
        esperado_dinheiro = round(
            abertura + mov["dinheiro"] + mov["suprimentos"] - mov["sangrias"], 2
        )

        cores = tema.obter_cores()
        modal = tk.Toplevel(self)
        modal.title(f"Fechamento de Caixa - {data_fmt}")
        modal.geometry("440x485")
        modal.resizable(False, False)
        modal.configure(bg=cores["bg"])
        modal.grab_set()

        container = ttk.Frame(modal)
        container.pack(fill="both", expand=True, padx=16, pady=12)

        ttk.Label(
            container, text=f"Resumo Financeiro do Dia ({data_fmt})", font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=(0, 8))

        frame_din = ttk.LabelFrame(container, text="Movimentação em Dinheiro (Gaveta)")
        frame_din.pack(fill="x", pady=4)

        ttk.Label(frame_din, text=f"Abertura do Caixa: R$ {abertura:.2f}").pack(anchor="w", padx=10, pady=2)
        ttk.Label(frame_din, text=f"(+) Vendas em Dinheiro: R$ {mov['dinheiro']:.2f}").pack(anchor="w", padx=10, pady=2)
        ttk.Label(frame_din, text=f"(+) Suprimentos: R$ {mov['suprimentos']:.2f}").pack(anchor="w", padx=10, pady=2)
        ttk.Label(frame_din, text=f"(-) Sangrias: R$ {mov['sangrias']:.2f}").pack(anchor="w", padx=10, pady=2)
        ttk.Label(
            frame_din,
            text=f"(=) Saldo Esperado na Gaveta: R$ {esperado_dinheiro:.2f}",
            font=("Arial", 10, "bold"),
            foreground=cores["azul"],
        ).pack(anchor="w", padx=10, pady=(2, 6))

        frame_ger = ttk.LabelFrame(container, text="Resumo Geral de Vendas de Hoje")
        frame_ger.pack(fill="x", pady=4)

        ttk.Label(
            frame_ger,
            text=f"Pix: R$ {mov['pix']:.2f}   |   Débito: R$ {mov['debito']:.2f}   |   Crédito: R$ {mov['credito']:.2f}",
        ).pack(anchor="w", padx=10, pady=3)
        ttk.Label(
            frame_ger,
            text=f"Faturamento Hoje: R$ {mov['faturamento_dia']:.2f}  |  Custo Hoje: R$ {mov['custo_dia']:.2f}",
        ).pack(anchor="w", padx=10, pady=2)
        ttk.Label(
            frame_ger,
            text=f"Lucro Líquido Hoje: R$ {mov['lucro_dia']:.2f}",
            font=("Arial", 9, "bold"),
            foreground=cores["verde"],
        ).pack(anchor="w", padx=10, pady=(2, 6))

        frame_conf = ttk.Frame(container)
        frame_conf.pack(fill="x", pady=8)

        ttk.Label(frame_conf, text="Dinheiro contado no fechamento (R$):").grid(row=0, column=0, sticky="w", pady=4)
        ent_contado = ttk.Entry(frame_conf, width=14)
        valor_inicial_campo = fechamento_salvo if fechamento_salvo is not None else esperado_dinheiro
        ent_contado.insert(0, f"{valor_inicial_campo:.2f}")
        ent_contado.grid(row=0, column=1, padx=8, sticky="w")

        ttk.Label(frame_conf, text="Observação:").grid(row=1, column=0, sticky="w", pady=4)
        ent_obs = ttk.Entry(frame_conf, width=28)
        ent_obs.insert(0, obs_salva)
        ent_obs.grid(row=1, column=1, padx=8, sticky="w")

        def gerar_texto_relatorio(valor_final):
            diferenca = round(valor_final - esperado_dinheiro, 2)
            obs_txt = ent_obs.get().strip()
            linhas = [
                f"*FECHAMENTO DE CAIXA - {data_fmt}*",
                f"Abertura: R$ {abertura:.2f}",
                f"(+) Vendas Dinheiro: R$ {mov['dinheiro']:.2f}",
                f"(+) Suprimentos: R$ {mov['suprimentos']:.2f}",
                f"(-) Sangrias: R$ {mov['sangrias']:.2f}",
                f"Saldo Esperado: R$ {esperado_dinheiro:.2f}",
                f"Dinheiro em Caixa (Fechamento): R$ {valor_final:.2f}",
                f"Diferença: R$ {diferenca:+.2f}",
                "---",
                f"Pix: R$ {mov['pix']:.2f}",
                f"Cartão Débito: R$ {mov['debito']:.2f}",
                f"Cartão Crédito: R$ {mov['credito']:.2f}",
                "---",
                f"Faturamento Dia: R$ {mov['faturamento_dia']:.2f}",
                f"Custo Itens Dia: R$ {mov['custo_dia']:.2f}",
                f"Lucro Líquido Dia: R$ {mov['lucro_dia']:.2f}",
            ]
            if obs_txt:
                linhas.append(f"Obs: {obs_txt}")
            return "\n".join(linhas)

        def copiar_relatorio():
            try:
                val = float(ent_contado.get().replace(",", "."))
            except ValueError:
                val = esperado_dinheiro
            texto = gerar_texto_relatorio(val)
            self.clipboard_clear()
            self.clipboard_append(texto)
            messagebox.showinfo("Copiado", "Resumo do dia copiado! Cole no WhatsApp ou bloco de notas.", parent=modal)

        def confirmar_fechamento():
            try:
                val_final = float(ent_contado.get().replace(",", "."))
                if val_final < 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Erro", "Informe um valor válido para o fechamento.", parent=modal)
                return

            db.fechar_caixa_hoje(round(val_final, 2), ent_obs.get().strip())
            self.atualizar_dados()
            modal.destroy()
            messagebox.showinfo(
                "Caixa Fechado",
                f"Fechamento registrado com R$ {val_final:.2f}.\nEste valor será sugerido automaticamente na abertura de amanhã.",
            )

        frame_botoes = ttk.Frame(container)
        frame_botoes.pack(fill="x", pady=(8, 0))

        ttk.Button(frame_botoes, text="Copiar Resumo", command=copiar_relatorio).pack(side="left")
        ttk.Button(frame_botoes, text="Confirmar Fechamento", command=confirmar_fechamento).pack(side="right")