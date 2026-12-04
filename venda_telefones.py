import os
import subprocess
import sys
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox
from fpdf import FPDF
import database as db
import tema


FONTE_REGULAR = r"C:\Windows\Fonts\arial.ttf"
FONTE_NEGRITO = r"C:\Windows\Fonts\arialbd.ttf"
FONTE_ITALICO = r"C:\Windows\Fonts\ariali.ttf"


def _caminho_recurso(nome_arquivo):
    """Localiza arquivos tanto no Python normal quanto empacotado no .exe (PyInstaller)."""
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, nome_arquivo)


class NotaTelefonePDF(FPDF):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.usar_utf8 = os.path.exists(FONTE_REGULAR)
        if self.usar_utf8:
            self.add_font("ArialUTF8", style="", fname=FONTE_REGULAR)
            self.add_font("ArialUTF8", style="B", fname=FONTE_NEGRITO if os.path.exists(FONTE_NEGRITO) else FONTE_REGULAR)
            self.add_font("ArialUTF8", style="I", fname=FONTE_ITALICO if os.path.exists(FONTE_ITALICO) else FONTE_REGULAR)
            self.familia_fonte = "ArialUTF8"
        else:
            self.familia_fonte = "Helvetica"

    def texto(self, valor):
        s = str(valor or "")
        if self.usar_utf8:
            return s
        return s.encode("latin-1", "replace").decode("latin-1")

    def header(self):
        caminho_logo = None
        for nome in ("logo.png", "logo.jpg", "logo.jpeg"):
            candidato = _caminho_recurso(nome)
            if os.path.exists(candidato):
                caminho_logo = candidato
                break

        if caminho_logo:
            # Faz o banner ocupar a largura total da folha A4 (210 mm), colado no topo (x=0, y=0)
            largura_banner = 210
            info_img = self.image(caminho_logo, x=0, y=0, w=largura_banner)
            
            # Calcula a altura exata que o banner ocupou na folha e posiciona o cursor logo abaixo
            altura_banner = info_img.rendered_height
            self.set_y(altura_banner + 5)
        else:
            self.set_font(self.familia_fonte, "B", 16)
            self.cell(0, 8, self.texto("OLIZ IMPORTS"), ln=True, align="C")
            self.set_font(self.familia_fonte, "", 9)
            self.cell(0, 5, self.texto("Comprovante de Venda e Termo de Garantia - Smartphones"), ln=True, align="C")
            self.ln(3)
            self.line(10, self.get_y(), 200, self.get_y())
            self.ln(5)

        
    def footer(self):
        self.set_y(-18)
        self.set_font(self.familia_fonte, "I", 8)
        self.set_text_color(100, 100, 100)
        self.cell(
            0,
            5,
            self.texto("Documento gerado eletronicamente. Guarde este comprovante para acionamento de garantia."),
            ln=True,
            align="C",
        )
        self.cell(0, 5, self.texto(f"Página {self.page_no()}"), align="C")


def gerar_pdf_nota_telefone(dados, pasta_saida="notas_fiscais"):
    os.makedirs(pasta_saida, exist_ok=True)

    pdf = NotaTelefonePDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()
    fonte = pdf.familia_fonte

    # BLOCO 1: INFORMAÇÕES DA VENDA
    pdf.set_fill_color(235, 238, 245)
    pdf.set_font(fonte, "B", 11)
    pdf.cell(0, 8, pdf.texto(f"  COMPROVANTE DE VENDA Nº {dados['numero_venda']}"), ln=True, fill=True)
    pdf.ln(2)

    pdf.set_font(fonte, "", 10)
    pdf.cell(95, 6, pdf.texto(f"Data da Compra: {dados['data_compra']}"), ln=False)
    pdf.cell(95, 6, pdf.texto(f"Pagamento: {dados['forma_pagamento']}"), ln=True)
    pdf.ln(4)

    # BLOCO 2: DADOS DO CLIENTE
    pdf.set_font(fonte, "B", 11)
    pdf.cell(0, 8, pdf.texto("  DADOS DO CLIENTE"), ln=True, fill=True)
    pdf.ln(2)

    pdf.set_font(fonte, "", 10)
    pdf.cell(0, 6, pdf.texto(f"Nome Completo: {dados['cliente_nome']}"), ln=True)
    pdf.cell(95, 6, pdf.texto(f"CPF / Documento: {dados['cliente_cpf']}"), ln=False)
    pdf.cell(95, 6, pdf.texto(f"Telefone / WhatsApp: {dados['cliente_telefone']}"), ln=True)
    pdf.ln(4)

    # BLOCO 3: PRODUTO(S) ADQUIRIDO(S)
    pdf.set_font(fonte, "B", 11)
    pdf.cell(0, 8, pdf.texto("  APARELHO(S) ADQUIRIDO(S)"), ln=True, fill=True)
    pdf.ln(2)

    pdf.set_font(fonte, "", 10)
    for item in dados["itens"]:
        sub_txt = f"R$ {item['subtotal']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        pdf.cell(140, 6, pdf.texto(f"• {item['produto']} (Qtd: {item['qtd']})"), ln=False)
        pdf.cell(50, 6, pdf.texto(sub_txt), ln=True, align="R")

    pdf.ln(2)
    total_txt = f"R$ {dados['valor_total']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    pdf.set_font(fonte, "B", 11)
    pdf.cell(0, 8, pdf.texto(f"Valor Total da Venda: {total_txt}"), ln=True)
    pdf.ln(3)

    # BLOCO 4: DETALHES DA TROCA (SE HOUVER)
    troca_desc = (dados.get("troca_descricao") or "").strip()
    if troca_desc:
        pdf.set_font(fonte, "B", 11)
        pdf.cell(0, 8, pdf.texto("  APARELHO RECEBIDO NA TROCA (ENTRADA)"), ln=True, fill=True)
        pdf.ln(2)

        pdf.set_font(fonte, "", 10)
        pdf.multi_cell(0, 6, pdf.texto(troca_desc))
        pdf.ln(3)

    # BLOCO 5: OBSERVAÇÕES (IMEI, GARANTIA, DATA E CONDIÇÕES)
    obs_nota = (dados.get("observacao_nota") or "").strip()
    obs_cli = (dados.get("cliente_obs") or "").strip()
    texto_obs = obs_nota if obs_nota else obs_cli

    if texto_obs:
        pdf.set_font(fonte, "B", 11)
        pdf.cell(0, 8, pdf.texto("  OBSERVAÇÕES, IMEI E TERMO DE GARANTIA"), ln=True, fill=True)
        pdf.ln(2)

        pdf.set_font(fonte, "", 10)
        pdf.multi_cell(0, 6, pdf.texto(texto_obs))
        pdf.ln(4)

    # BLOCO 6: DECLARAÇÃO E ASSINATURAS
    pdf.ln(4)
    pdf.set_font(fonte, "", 9)
    pdf.multi_cell(
        0,
        5,
        pdf.texto(
            "Declaro ter recebido o aparelho descrito acima em perfeito estado de funcionamento, "
            "conferido o número de IMEI e tomado ciência dos prazos e condições de garantia."
        ),
    )

    pdf.ln(14)
    y_ass = pdf.get_y()
    pdf.line(15, y_ass, 95, y_ass)
    pdf.line(115, y_ass, 195, y_ass)

    pdf.set_font(fonte, "", 9)
    pdf.cell(95, 6, pdf.texto("Assinatura da Loja"), align="C", ln=False)
    pdf.cell(95, 6, pdf.texto(f"Assinatura: {dados['cliente_nome'][:32]}"), align="C", ln=True)

    nome_limpo = "".join(c for c in dados["cliente_nome"] if c.isalnum() or c in (" ", "_")).strip()
    nome_limpo = nome_limpo.replace(" ", "_") or "cliente"
    caminho = os.path.join(pasta_saida, f"Nota_{dados['numero_venda']}_{nome_limpo}.pdf")
    pdf.output(caminho)
    return caminho


def abrir_arquivo_pdf(caminho_pdf):
    if sys.platform == "win32":
        os.startfile(caminho_pdf)
    elif sys.platform == "darwin":
        subprocess.run(["open", caminho_pdf], check=False)
    else:
        subprocess.run(["xdg-open", caminho_pdf], check=False)


class TelaVendaTelefones(ttk.Frame):
    MODELO_OBS_NOTA = (
        "IMEI 1: \n"
        "IMEI 2: \n"
        "Garantia: 90 dias (não cobre mau uso, queda, tela quebrada ou contato com líquido)\n"
        "Condições / Acessórios: "
    )

    def __init__(self, parent):
        super().__init__(parent)
        self.carrinho = []
        self.total_atual = 0.0
        self.pagamentos_definidos = None
        self.aparelho_troca = None
        self.todas_opcoes_produtos = []
        self.todas_opcoes_clientes = []
        self.popup_lista = None
        self.listbox_sugestoes = None
        self.montar_interface()
        self.atualizar_dados()

    def montar_interface(self):
        cores = tema.obter_cores()

        # --- BLOCO 1: IDENTIFICAÇÃO DO CLIENTE + CONSULTA DE NOTAS ---
        frame_cliente = ttk.LabelFrame(self, text="1. Cliente Comprador (Obrigatório para Venda de Telefones)")
        frame_cliente.pack(fill="x", padx=10, pady=(8, 4))

        ttk.Label(frame_cliente, text="Cliente:").grid(row=0, column=0, padx=6, pady=8, sticky="w")
        self.combo_clientes = ttk.Combobox(frame_cliente, width=44)
        self.combo_clientes.grid(row=0, column=1, padx=5, sticky="w")
        self.combo_clientes.bind("<KeyRelease>", self.filtrar_clientes_inline)
        self.combo_clientes.bind("<<ComboboxSelected>>", self.ao_selecionar_cliente)

        ttk.Button(
            frame_cliente, text="+ Novo Cliente Rápido", command=self.abrir_cadastro_rapido_cliente
        ).grid(row=0, column=2, padx=6, sticky="w")

        ttk.Button(
            frame_cliente, text="Consultar / Gerar Nota PDF", command=self.abrir_consulta_notas
        ).grid(row=0, column=3, padx=6, sticky="e")

        # --- BLOCO 2: SELEÇÃO DO APARELHO ---
        frame_topo = ttk.LabelFrame(self, text="2. Aparelho Vendido (Digite Nome ou ID)")
        frame_topo.pack(fill="x", padx=10, pady=4)

        ttk.Label(frame_topo, text="Aparelho:").grid(row=0, column=0, padx=6, pady=8)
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
        self.entry_qtd = ttk.Entry(frame_topo, width=7)
        self.entry_qtd.insert(0, "1")
        self.entry_qtd.grid(row=0, column=3, padx=5)
        self.entry_qtd.bind("<Return>", lambda e: self.adicionar_carrinho())

        ttk.Button(frame_topo, text="Adicionar", command=self.adicionar_carrinho).grid(row=0, column=4, padx=10)

        # Tabela do carrinho
        colunas = ("id", "produto", "qtd", "unit", "subtotal")
        self.tree_carrinho = ttk.Treeview(self, columns=colunas, show="headings", height=5)
        self.tree_carrinho.heading("id", text="ID")
        self.tree_carrinho.heading("produto", text="Aparelho")
        self.tree_carrinho.heading("qtd", text="Qtd")
        self.tree_carrinho.heading("unit", text="Preço Unit.")
        self.tree_carrinho.heading("subtotal", text="Subtotal")

        self.tree_carrinho.column("id", width=45)
        self.tree_carrinho.column("produto", width=340)
        self.tree_carrinho.column("qtd", width=65)
        self.tree_carrinho.column("unit", width=110)
        self.tree_carrinho.column("subtotal", width=110)
        self.tree_carrinho.pack(fill="both", expand=True, padx=10, pady=4)

        self.tree_carrinho.bind("<Double-1>", lambda e: self.abrir_ajuste_item())

        # Ações do carrinho
        frame_acoes = ttk.Frame(self)
        frame_acoes.pack(fill="x", padx=10, pady=(2, 4))

        ttk.Button(
            frame_acoes, text="Ajustar Preço / Desconto", command=self.abrir_ajuste_item
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            frame_acoes, text="Remover Item", command=self.remover_item
        ).pack(side="right", padx=(6, 0))

        ttk.Button(
            frame_acoes, text="Limpar Tudo", command=self.limpar_venda
        ).pack(side="right", padx=6)

        # --- BLOCO 3: OBSERVAÇÃO DA NOTA (IMEI / GARANTIA) ---
        frame_obs_nota = ttk.LabelFrame(self, text="3. Observações da Nota (IMEI, Garantia e Condições do Aparelho)")
        frame_obs_nota.pack(fill="x", padx=10, pady=4)

        self.txt_obs_nota = tk.Text(
            frame_obs_nota,
            height=4,
            bg=cores["bg_input"],
            fg=cores["fg"],
            insertbackground=cores["fg"],
            relief="flat",
            font=("Arial", 9),
        )
        self.txt_obs_nota.pack(fill="x", padx=6, pady=6)
        self.txt_obs_nota.insert("1.0", self.MODELO_OBS_NOTA)

        # --- BLOCO 4: PAGAMENTO E APARELHO DE ENTRADA ---
        frame_pgto = ttk.LabelFrame(self, text="4. Pagamento e Aparelho de Entrada (Troca)")
        frame_pgto.pack(fill="x", padx=10, pady=4)

        ttk.Label(frame_pgto, text="Forma Principal:").grid(row=0, column=0, padx=6, pady=8, sticky="w")
        self.combo_pagamento = ttk.Combobox(
            frame_pgto,
            values=[
                "Pix",
                "Dinheiro",
                "Cartão de Débito",
                "Cartão de Crédito",
                "Aparelho de Entrada",
                "Pagamento Misto",
            ],
            state="readonly",
            width=20,
        )
        self.combo_pagamento.set("Pix")
        self.combo_pagamento.grid(row=0, column=1, padx=5, sticky="w")
        self.combo_pagamento.bind("<<ComboboxSelected>>", self.ao_mudar_pagamento)

        ttk.Button(
            frame_pgto,
            text="Aparelho de Entrada / Dividir Conta",
            command=self.abrir_modal_troca_e_divisao,
        ).grid(row=0, column=2, padx=6, sticky="w")

        ttk.Label(frame_pgto, text="Recebido Dinheiro (R$):").grid(row=0, column=3, padx=(8, 4), sticky="w")
        self.entry_recebido = ttk.Entry(frame_pgto, width=11, state="disabled")
        self.entry_recebido.grid(row=0, column=4, padx=4, sticky="w")
        self.entry_recebido.bind("<KeyRelease>", self.calcular_troco)

        self.label_status_pgto = ttk.Label(
            frame_pgto, text="Troco: R$ 0.00", font=("Arial", 9, "bold"), foreground=cores["azul"]
        )
        self.label_status_pgto.grid(row=1, column=0, columnspan=5, padx=6, pady=(0, 6), sticky="w")

        # Rodapé
        frame_rodape = ttk.Frame(self)
        frame_rodape.pack(fill="x", padx=10, pady=6)

        self.label_total = ttk.Label(frame_rodape, text="Total: R$ 0.00", font=("Arial", 15, "bold"))
        self.label_total.pack(side="left")

        ttk.Button(
            frame_rodape, text="Finalizar Venda de Telefone", command=self.finalizar_venda
        ).pack(side="right", padx=5)

    def atualizar_cores_tema(self):
        cores = tema.obter_cores()
        self.txt_obs_nota.configure(
            bg=cores["bg_input"],
            fg=cores["fg"],
            insertbackground=cores["fg"],
        )
        self.atualizar_status_pagamento()

    def atualizar_dados(self):
        produtos = db.listar_produtos()
        self.todas_opcoes_produtos = [
            f"{p[0]} - {p[1]} (R$ {p[3]:.2f} | Est: {p[4]})" for p in produtos if p[4] > 0
        ]
        self.combo_produtos["values"] = self.todas_opcoes_produtos

        clientes = db.listar_clientes()
        self.todas_opcoes_clientes = [
            f"{c[0]} - {c[1]}" + (f" ({c[2]})" if c[2] else "") for c in clientes
        ]
        self.combo_clientes["values"] = self.todas_opcoes_clientes

    def filtrar_clientes_inline(self, event=None):
        termo = self.combo_clientes.get().strip().lower()
        if not termo:
            self.combo_clientes["values"] = self.todas_opcoes_clientes
        else:
            self.combo_clientes["values"] = [
                c for c in self.todas_opcoes_clientes if termo in c.lower()
            ]

    def ao_selecionar_cliente(self, event=None):
        cli_txt = self.combo_clientes.get().strip()
        if " - " in cli_txt and cli_txt.split(" - ")[0].isdigit():
            cli_id = int(cli_txt.split(" - ")[0])
            cli = db.obter_cliente(cli_id)
            if cli and cli[4]:
                obs_atual = self.txt_obs_nota.get("1.0", tk.END).strip()
                if obs_atual == self.MODELO_OBS_NOTA.strip():
                    self.txt_obs_nota.delete("1.0", tk.END)
                    self.txt_obs_nota.insert("1.0", f"{self.MODELO_OBS_NOTA}\nObs. Cliente: {cli[4]}")

    # --- CADASTRO RÁPIDO DE CLIENTE NA HORA DA VENDA ---
    def abrir_cadastro_rapido_cliente(self):
        cores = tema.obter_cores()
        modal = tk.Toplevel(self)
        modal.title("Cadastro Rápido de Cliente")
        modal.geometry("400x240")
        modal.resizable(False, False)
        modal.configure(bg=cores["bg"])
        modal.grab_set()

        container = ttk.Frame(modal)
        container.pack(fill="both", expand=True, padx=16, pady=12)

        ttk.Label(container, text="Nome Completo:*").grid(row=0, column=0, sticky="w", pady=6)
        ent_nome = ttk.Entry(container, width=30)
        ent_nome.grid(row=0, column=1, padx=8)
        ent_nome.focus()

        ttk.Label(container, text="Telefone / WhatsApp:").grid(row=1, column=0, sticky="w", pady=6)
        ent_tel = ttk.Entry(container, width=22)
        ent_tel.grid(row=1, column=1, padx=8, sticky="w")

        ttk.Label(container, text="CPF / Doc:").grid(row=2, column=0, sticky="w", pady=6)
        ent_cpf = ttk.Entry(container, width=22)
        ent_cpf.grid(row=2, column=1, padx=8, sticky="w")

        ttk.Label(container, text="Observações:").grid(row=3, column=0, sticky="w", pady=6)
        ent_obs = ttk.Entry(container, width=30)
        ent_obs.grid(row=3, column=1, padx=8)

        def salvar():
            nome = ent_nome.get().strip()
            if not nome:
                messagebox.showwarning("Aviso", "Informe o nome do cliente.", parent=modal)
                return
            tel = ent_tel.get().strip()
            obs = ent_obs.get().strip()
            novo_id = db.inserir_cliente(nome, tel, ent_cpf.get().strip(), obs)
            self.atualizar_dados()
            texto_selecao = f"{novo_id} - {nome}" + (f" ({tel})" if tel else "")
            self.combo_clientes.set(texto_selecao)
            if obs:
                self.txt_obs_nota.delete("1.0", tk.END)
                self.txt_obs_nota.insert("1.0", f"{self.MODELO_OBS_NOTA}\nObs. Cliente: {obs}")
            modal.destroy()

        ttk.Button(container, text="Salvar e Selecionar", command=salvar).grid(
            row=4, column=0, columnspan=2, pady=14
        )

    # --- CONSULTA E GERAÇÃO DE NOTAS PDF ---
    def gerar_e_abrir_nota(self, venda_id):
        dados = db.obter_dados_nota_telefone(venda_id)
        if not dados:
            messagebox.showerror("Erro", "Não foi possível localizar os dados desta venda.")
            return
        caminho_pdf = gerar_pdf_nota_telefone(dados)
        abrir_arquivo_pdf(caminho_pdf)

    def abrir_consulta_notas(self):
        cores = tema.obter_cores()
        modal = tk.Toplevel(self)
        modal.title("Consultar Vendas de Telefones e Notas PDF")
        modal.geometry("920x480")
        modal.configure(bg=cores["bg"])
        modal.grab_set()

        container = ttk.Frame(modal)
        container.pack(fill="both", expand=True, padx=12, pady=10)

        frame_busca = ttk.Frame(container)
        frame_busca.pack(fill="x", pady=(0, 8))

        ttk.Label(frame_busca, text="Buscar (Cliente, CPF, Telefone, Aparelho, IMEI ou Nº):").pack(side="left", padx=(0, 6))
        ent_busca = ttk.Entry(frame_busca, width=38)
        ent_busca.pack(side="left", padx=4)
        ent_busca.focus()

        colunas = ("id", "data", "cliente", "cpf", "telefone", "produto", "total", "pagamento")
        tree = ttk.Treeview(container, columns=colunas, show="headings", height=13)
        tree.heading("id", text="Nº")
        tree.heading("data", text="Data / Hora")
        tree.heading("cliente", text="Cliente")
        tree.heading("cpf", text="CPF")
        tree.heading("telefone", text="Telefone")
        tree.heading("produto", text="Aparelho")
        tree.heading("total", text="Total")
        tree.heading("pagamento", text="Pagamento")

        tree.column("id", width=45)
        tree.column("data", width=110)
        tree.column("cliente", width=170)
        tree.column("cpf", width=105)
        tree.column("telefone", width=105)
        tree.column("produto", width=170)
        tree.column("total", width=85)
        tree.column("pagamento", width=110)
        tree.pack(fill="both", expand=True, pady=4)

        def carregar_lista(event=None):
            for item in tree.get_children():
                tree.delete(item)
            vendas = db.listar_vendas_telefone(ent_busca.get())
            for v in vendas:
                tree.insert(
                    "",
                    tk.END,
                    values=(v[0], v[1], v[2], v[3], v[4], v[5], f"R$ {v[7]:.2f}", v[8]),
                )

        ent_busca.bind("<KeyRelease>", carregar_lista)
        carregar_lista()

        def abrir_selecionada(event=None):
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Aviso", "Selecione uma venda na lista para gerar/abrir a nota.", parent=modal)
                return
            venda_id = int(tree.item(sel[0], "values")[0])
            self.gerar_e_abrir_nota(venda_id)

        def ver_detalhes():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Aviso", "Selecione uma venda na lista.", parent=modal)
                return
            venda_id = int(tree.item(sel[0], "values")[0])
            dados = db.obter_dados_nota_telefone(venda_id)
            if not dados:
                return
            itens_txt = "\n".join(f"• {i['produto']} ({i['qtd']}x) - R$ {i['subtotal']:.2f}" for i in dados["itens"])
            troca_txt = dados["troca_descricao"] if dados["troca_descricao"] else "Não houve"
            obs_txt = dados["observacao_nota"] or dados["cliente_obs"] or "-"
            msg = (
                f"Venda Nº: {dados['numero_venda']}  |  Data: {dados['data_compra']}\n"
                f"Cliente: {dados['cliente_nome']}\n"
                f"CPF: {dados['cliente_cpf']}  |  Tel: {dados['cliente_telefone']}\n\n"
                f"Itens:\n{itens_txt}\n\n"
                f"Total: R$ {dados['valor_total']:.2f} ({dados['forma_pagamento']})\n"
                f"Troca: {troca_txt}\n\n"
                f"Observação / IMEI / Garantia:\n{obs_txt}"
            )
            messagebox.showinfo(f"Detalhes da Venda #{venda_id}", msg, parent=modal)

        tree.bind("<Double-1>", abrir_selecionada)

        frame_rodape_modal = ttk.Frame(container)
        frame_rodape_modal.pack(fill="x", pady=(8, 0))

        ttk.Button(frame_rodape_modal, text="Ver Detalhes", command=ver_detalhes).pack(side="left")
        ttk.Button(
            frame_rodape_modal, text="Gerar / Abrir Nota PDF", command=abrir_selecionada
        ).pack(side="right")

    # --- BUSCA DE APARELHOS SEM TRAVAR DIGITAÇÃO ---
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

        filtradas = [
            op for op in self.todas_opcoes_produtos if termo in op.split(" (R$")[0].lower()
        ]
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
        altura_px = max(min(len(itens), 8) * 22 + 4, 26)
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
            self.combo_produtos.set(self.listbox_sugestoes.get(sel[0]))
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

    # --- PAGAMENTO E APARELHO DE ENTRADA ---
    def ao_mudar_pagamento(self, event=None):
        forma = self.combo_pagamento.get()
        if forma == "Dinheiro":
            self.pagamentos_definidos = None
            self.aparelho_troca = None
            self.entry_recebido.config(state="normal")
            self.calcular_troco()
        elif forma in ("Aparelho de Entrada", "Pagamento Misto"):
            self.entry_recebido.delete(0, tk.END)
            self.entry_recebido.config(state="disabled")
            self.abrir_modal_troca_e_divisao()
        else:
            self.pagamentos_definidos = None
            self.aparelho_troca = None
            self.entry_recebido.delete(0, tk.END)
            self.entry_recebido.config(state="disabled")
            self.atualizar_status_pagamento()

    def atualizar_status_pagamento(self):
        cores = tema.obter_cores()
        forma = self.combo_pagamento.get()

        if forma == "Dinheiro":
            self.calcular_troco()
        elif forma in ("Aparelho de Entrada", "Pagamento Misto"):
            if self.pagamentos_definidos or self.aparelho_troca:
                partes = []
                if self.aparelho_troca:
                    venda_est = round(self.aparelho_troca["valor"] * 1.10, 2)
                    partes.append(
                        f"Entrada ({self.aparelho_troca['nome']}): R$ {self.aparelho_troca['valor']:.2f} [Estoque venda: R$ {venda_est:.2f}]"
                    )
                if self.pagamentos_definidos:
                    for k, v in self.pagamentos_definidos.items():
                        if v > 0:
                            partes.append(f"{k}: R$ {v:.2f}")
                self.label_status_pgto.config(text=" -> ".join(partes), foreground=cores["verde"])
            else:
                self.label_status_pgto.config(
                    text="Clique em 'Aparelho de Entrada / Dividir Conta' para configurar a troca e o restante.",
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

    def abrir_modal_troca_e_divisao(self):
        if not self.carrinho or self.total_atual <= 0:
            messagebox.showwarning("Aviso", "Adicione o aparelho vendido antes de configurar o pagamento.")
            return

        self.entry_recebido.delete(0, tk.END)
        self.entry_recebido.config(state="disabled")

        cores = tema.obter_cores()
        modal = tk.Toplevel(self)
        modal.title("Aparelho de Entrada e Divisão de Pagamento")
        modal.geometry("450x460")
        modal.resizable(False, False)
        modal.configure(bg=cores["bg"])
        modal.grab_set()

        container = ttk.Frame(modal)
        container.pack(fill="both", expand=True, padx=16, pady=12)

        ttk.Label(
            container, text=f"Total do Aparelho Vendido: R$ {self.total_atual:.2f}", font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=(0, 8))

        frame_troca = ttk.LabelFrame(container, text="Aparelho de Entrada (Entra no Estoque com +10% de Margem)")
        frame_troca.pack(fill="x", pady=4)

        ttk.Label(frame_troca, text="Nome do Aparelho:").grid(row=0, column=0, padx=8, pady=6, sticky="w")
        ent_nome_troca = ttk.Entry(frame_troca, width=28)
        if self.aparelho_troca:
            ent_nome_troca.insert(0, self.aparelho_troca["nome"])
        ent_nome_troca.grid(row=0, column=1, padx=6, sticky="w")
        ent_nome_troca.focus()

        ttk.Label(frame_troca, text="Valor Pago / Entrada (R$):").grid(row=1, column=0, padx=8, pady=6, sticky="w")
        ent_valor_troca = ttk.Entry(frame_troca, width=15)
        ent_valor_troca.insert(0, f"{self.aparelho_troca['valor']:.2f}" if self.aparelho_troca else "0.00")
        ent_valor_troca.grid(row=1, column=1, padx=6, sticky="w")

        label_preview_estoque = ttk.Label(
            frame_troca,
            text="Estoque: Custo R$ 0.00 | Preço Venda (+10%): R$ 0.00",
            foreground=cores["fg_suave"],
            font=("Arial", 8),
        )
        label_preview_estoque.grid(row=2, column=0, columnspan=2, padx=8, pady=(0, 6), sticky="w")

        frame_restante = ttk.LabelFrame(container, text="Complemento do Pagamento (Restante)")
        frame_restante.pack(fill="x", pady=6)

        formas = ["Dinheiro", "Pix", "Cartão de Débito", "Cartão de Crédito"]
        entradas_pgto = {}
        vals_ini = self.pagamentos_definidos or {}

        for idx, forma in enumerate(formas):
            ttk.Label(frame_restante, text=f"{forma} (R$):").grid(row=idx, column=0, padx=8, pady=5, sticky="w")
            ent = ttk.Entry(frame_restante, width=15)
            v = vals_ini.get(forma, 0.0)
            ent.insert(0, f"{v:.2f}" if v > 0 else "0.00")
            ent.grid(row=idx, column=1, padx=6, sticky="w")
            entradas_pgto[forma] = ent

        label_status_modal = ttk.Label(
            container, text=f"Falta informar: R$ {self.total_atual:.2f}", font=("Arial", 10, "bold"), foreground=cores["vermelho"]
        )
        label_status_modal.pack(anchor="w", pady=(8, 4))

        def ler_campos():
            val_troca_txt = ent_valor_troca.get().strip().replace(",", ".")
            val_troca = float(val_troca_txt) if val_troca_txt else 0.0
            if val_troca < 0:
                raise ValueError

            pgtos = {}
            for forma, ent in entradas_pgto.items():
                txt = ent.get().strip().replace(",", ".")
                v = float(txt) if txt else 0.0
                if v < 0:
                    raise ValueError
                pgtos[forma] = round(v, 2)
            return round(val_troca, 2), pgtos

        def recalcular(event=None):
            try:
                val_troca, pgtos = ler_campos()
            except ValueError:
                label_status_modal.config(text="Digite apenas valores numéricos válidos.", foreground=cores["vermelho"])
                return

            venda_futura = round(val_troca * 1.10, 2)
            label_preview_estoque.config(
                text=f"Estoque: Custo R$ {val_troca:.2f} | Preço Venda (+10%): R$ {venda_futura:.2f}"
            )

            soma_total = round(val_troca + sum(pgtos.values()), 2)
            diferenca = round(soma_total - self.total_atual, 2)

            if diferenca < 0:
                label_status_modal.config(
                    text=f"Soma: R$ {soma_total:.2f}  |  Falta: R$ {abs(diferenca):.2f}", foreground=cores["vermelho"]
                )
            elif diferenca == 0:
                label_status_modal.config(
                    text=f"Soma: R$ {soma_total:.2f}  |  Valor exato fechado!", foreground=cores["verde"]
                )
            else:
                if pgtos["Dinheiro"] >= diferenca:
                    label_status_modal.config(
                        text=f"Soma: R$ {soma_total:.2f}  |  Troco (Dinheiro): R$ {diferenca:.2f}", foreground=cores["azul"]
                    )
                else:
                    label_status_modal.config(
                        text=f"Excesso de R$ {diferenca:.2f} sem dinheiro suficiente para troco.",
                        foreground=cores["vermelho"],
                    )

        ent_valor_troca.bind("<KeyRelease>", recalcular)
        for ent in entradas_pgto.values():
            ent.bind("<KeyRelease>", recalcular)

        recalcular()

        def confirmar():
            try:
                val_troca, pgtos = ler_campos()
            except ValueError:
                messagebox.showerror("Erro", "Verifique os valores digitados.", parent=modal)
                return

            nome_troca = ent_nome_troca.get().strip()
            if val_troca > 0 and not nome_troca:
                messagebox.showwarning(
                    "Nome Obrigatório", "Informe o nome do aparelho que está entrando na troca.", parent=modal
                )
                return

            soma_total = round(val_troca + sum(pgtos.values()), 2)
            diferenca = round(soma_total - self.total_atual, 2)

            if diferenca < 0:
                messagebox.showwarning(
                    "Valor Incompleto", f"Ainda faltam R$ {abs(diferenca):.2f} para fechar o total.", parent=modal
                )
                return

            if diferenca > 0:
                if pgtos["Dinheiro"] >= diferenca:
                    pgtos["Dinheiro"] = round(pgtos["Dinheiro"] - diferenca, 2)
                else:
                    messagebox.showwarning(
                        "Valor Excedente",
                        "A soma ultrapassa o valor da venda e não há dinheiro suficiente para troco.",
                        parent=modal,
                    )
                    return

            self.aparelho_troca = {"nome": nome_troca, "valor": val_troca} if val_troca > 0 else None
            self.pagamentos_definidos = {k: v for k, v in pgtos.items() if v > 0}

            if self.aparelho_troca and not self.pagamentos_definidos:
                self.combo_pagamento.set("Aparelho de Entrada")
            else:
                self.combo_pagamento.set("Pagamento Misto")

            self.atualizar_status_pagamento()
            modal.destroy()

        ttk.Button(container, text="Confirmar Pagamento / Troca", command=confirmar).pack(pady=10)

    # --- CARRINHO ---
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
                messagebox.showwarning("Seleção Necessária", "Selecione um aparelho na lista ou digite o ID exato.")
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
        self.pagamentos_definidos = None
        self.aparelho_troca = None
        self.atualizar_carrinho()

    def abrir_ajuste_item(self):
        selecionado = self.tree_carrinho.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um item no carrinho para ajustar o valor.")
            return

        indice = self.tree_carrinho.index(selecionado[0])
        item = self.carrinho[indice]

        cores = tema.obter_cores()
        modal = tk.Toplevel(self)
        modal.title("Ajustar Preço do Aparelho")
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
            text=f"Qtd: {item['qtd']}  |  Unitário atual: R$ {item['unit']:.2f}",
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
                messagebox.showerror("Erro", "O valor final não pode ser negativo.", parent=modal)
                return

            item["unit"] = novo_unit
            item["subtotal"] = novo_subtotal
            item["lucro"] = round(novo_subtotal - (item["custo"] * qtd), 2)

            self.pagamentos_definidos = None
            self.aparelho_troca = None
            self.atualizar_carrinho()
            modal.destroy()

        ttk.Button(container, text="Aplicar Alteração", command=aplicar_item).grid(
            row=4, column=0, columnspan=2, pady=16
        )

    def remover_item(self):
        selecionado = self.tree_carrinho.selection()
        if not selecionado:
            return
        indice = self.tree_carrinho.index(selecionado[0])
        self.carrinho.pop(indice)
        self.pagamentos_definidos = None
        self.aparelho_troca = None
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

    def limpar_venda(self):
        self.carrinho = []
        self.pagamentos_definidos = None
        self.aparelho_troca = None
        self.entry_recebido.delete(0, tk.END)
        self.txt_obs_nota.delete("1.0", tk.END)
        self.txt_obs_nota.insert("1.0", self.MODELO_OBS_NOTA)
        self.atualizar_carrinho()

    def finalizar_venda(self):
        if not self.carrinho:
            messagebox.showwarning("Aviso", "Adicione o aparelho ao carrinho antes de finalizar.")
            return

        cli_txt = self.combo_clientes.get().strip()
        if not cli_txt or " - " not in cli_txt or not cli_txt.split(" - ")[0].isdigit():
            messagebox.showwarning("Cliente Obrigatório", "Selecione ou cadastre o cliente comprador antes de finalizar.")
            return

        cliente_id = int(cli_txt.split(" - ")[0])
        cliente_reg = db.obter_cliente(cliente_id)
        if not cliente_reg:
            messagebox.showwarning("Cliente Inválido", "Cliente não encontrado. Selecione novamente.")
            return
        cliente_nome = cliente_reg[1]

        forma_pgto = self.combo_pagamento.get()

        if forma_pgto in ("Aparelho de Entrada", "Pagamento Misto"):
            val_troca = self.aparelho_troca["valor"] if self.aparelho_troca else 0.0
            soma_pgtos = sum(self.pagamentos_definidos.values()) if self.pagamentos_definidos else 0.0
            if round(val_troca + soma_pgtos, 2) != self.total_atual:
                messagebox.showwarning(
                    "Pagamento Pendente",
                    "Configure o Aparelho de Entrada / Divisão de Conta para fechar o valor exato da venda.",
                )
                return
            pagamentos_para_salvar = self.pagamentos_definidos or {}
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
        else:
            pagamentos_para_salvar = {forma_pgto: self.total_atual}

        observacao_nota = self.txt_obs_nota.get("1.0", tk.END).strip()

        venda_id = db.registrar_venda_telefone(
            itens_carrinho=self.carrinho,
            pagamentos=pagamentos_para_salvar,
            cliente_id=cliente_id,
            cliente_nome=cliente_nome,
            aparelho_troca=self.aparelho_troca,
            observacao_nota=observacao_nota,
        )

        msg_extra = ""
        if self.aparelho_troca:
            venda_est = round(self.aparelho_troca["valor"] * 1.10, 2)
            msg_extra = (
                f"\n\nAparelho de entrada adicionado ao estoque:\n"
                f"• {self.aparelho_troca['nome']} (Custo: R$ {self.aparelho_troca['valor']:.2f} | Venda: R$ {venda_est:.2f})"
            )

        self.limpar_venda()
        self.combo_clientes.set("")
        self.atualizar_dados()

        gerar_agora = messagebox.askyesno(
            "Venda Concluída",
            f"Venda Nº {venda_id} registrada para {cliente_nome}!{msg_extra}\n\n"
            "Deseja gerar e abrir a Nota / Termo de Garantia em PDF agora?",
        )
        if gerar_agora and venda_id:
            self.gerar_e_abrir_nota(venda_id)