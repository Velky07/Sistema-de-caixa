import os
import sys
import uuid
import sqlite3

if getattr(sys, "frozen", False):
    PASTA_BASE = os.path.dirname(sys.executable)
else:
    PASTA_BASE = os.path.dirname(os.path.abspath(__file__))

DB_NAME = os.path.join(PASTA_BASE, "caixa_loja.db")

def conectar():
    return sqlite3.connect(DB_NAME)

def inicializar_banco():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            preco_custo REAL NOT NULL,
            preco_venda REAL NOT NULL,
            estoque INTEGER NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT,
            cpf TEXT,
            observacoes TEXT,
            data_cadastro TIMESTAMP DEFAULT (datetime('now', 'localtime'))
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            produto_id INTEGER,
            produto_nome TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            total_venda REAL NOT NULL,
            lucro_total REAL NOT NULL,
            forma_pagamento TEXT NOT NULL,
            data TIMESTAMP DEFAULT (datetime('now', 'localtime')),
            detalhado INTEGER DEFAULT 0,
            grupo_id TEXT,
            cliente_id INTEGER,
            cliente_nome TEXT,
            troca_produto_id INTEGER,
            troca_descricao TEXT,
            troca_valor REAL DEFAULT 0
        )
    """)
    for coluna_sql in (
        "ALTER TABLE vendas ADD COLUMN detalhado INTEGER DEFAULT 0",
        "ALTER TABLE vendas ADD COLUMN grupo_id TEXT",
        "ALTER TABLE vendas ADD COLUMN cliente_id INTEGER",
        "ALTER TABLE vendas ADD COLUMN cliente_nome TEXT",
        "ALTER TABLE vendas ADD COLUMN troca_produto_id INTEGER",
        "ALTER TABLE vendas ADD COLUMN troca_descricao TEXT",
        "ALTER TABLE vendas ADD COLUMN troca_valor REAL DEFAULT 0",
    ):
        try:
            cursor.execute(coluna_sql)
        except sqlite3.OperationalError:
            pass

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS venda_pagamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            forma_pagamento TEXT NOT NULL,
            valor REAL NOT NULL,
            data TIMESTAMP DEFAULT (datetime('now', 'localtime')),
            grupo_id TEXT
        )
    """)
    try:
        cursor.execute("ALTER TABLE venda_pagamentos ADD COLUMN grupo_id TEXT")
    except sqlite3.OperationalError:
        pass

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS caixa_diario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_dia TEXT UNIQUE NOT NULL,
            valor_abertura REAL NOT NULL,
            valor_fechamento REAL,
            status TEXT NOT NULL,
            observacao TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movimentacoes_caixa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT NOT NULL,
            descricao TEXT NOT NULL,
            valor REAL NOT NULL,
            data TIMESTAMP DEFAULT (datetime('now', 'localtime'))
        )
    """)
    conn.commit()
    conn.close()

# --- OPERAÇÕES DE CLIENTES ---
def listar_clientes(filtro=""):
    conn = conectar()
    cursor = conn.cursor()
    if filtro:
        like = f"%{filtro}%"
        cursor.execute(
            """SELECT id, nome, COALESCE(telefone, ''), COALESCE(cpf, ''),
                      COALESCE(observacoes, ''), strftime('%d/%m/%Y', data_cadastro)
               FROM clientes
               WHERE nome LIKE ? OR telefone LIKE ? OR cpf LIKE ?
               ORDER BY nome""",
            (like, like, like),
        )
    else:
        cursor.execute(
            """SELECT id, nome, COALESCE(telefone, ''), COALESCE(cpf, ''),
                      COALESCE(observacoes, ''), strftime('%d/%m/%Y', data_cadastro)
               FROM clientes
               ORDER BY nome"""
        )
    dados = cursor.fetchall()
    conn.close()
    return dados

def obter_cliente(cliente_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, nome, COALESCE(telefone, ''), COALESCE(cpf, ''), COALESCE(observacoes, '') FROM clientes WHERE id = ?",
        (cliente_id,),
    )
    dado = cursor.fetchone()
    conn.close()
    return dado

def inserir_cliente(nome, telefone, cpf, observacoes):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO clientes (nome, telefone, cpf, observacoes) VALUES (?, ?, ?, ?)",
        (nome, telefone, cpf, observacoes),
    )
    novo_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return novo_id

def atualizar_cliente(cliente_id, nome, telefone, cpf, observacoes):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE clientes SET nome = ?, telefone = ?, cpf = ?, observacoes = ? WHERE id = ?",
        (nome, telefone, cpf, observacoes, cliente_id),
    )
    conn.commit()
    conn.close()

def excluir_cliente(cliente_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
    conn.commit()
    conn.close()

def listar_compras_cliente(cliente_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT id, strftime('%d/%m/%Y %H:%M', data), produto_nome, quantidade,
                  total_venda, forma_pagamento, COALESCE(troca_descricao, '')
           FROM vendas
           WHERE cliente_id = ?
           ORDER BY id DESC""",
        (cliente_id,),
    )
    dados = cursor.fetchall()
    conn.close()
    return dados

# --- OPERAÇÕES DE PRODUTOS ---
def listar_produtos(filtro=""):
    conn = conectar()
    cursor = conn.cursor()
    if filtro:
        cursor.execute(
            "SELECT id, nome, preco_custo, preco_venda, estoque FROM produtos WHERE nome LIKE ? ORDER BY nome",
            (f"%{filtro}%",)
        )
    else:
        cursor.execute("SELECT id, nome, preco_custo, preco_venda, estoque FROM produtos ORDER BY nome")
    dados = cursor.fetchall()
    conn.close()
    return dados

def obter_produto(prod_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, preco_custo, preco_venda, estoque FROM produtos WHERE id = ?", (prod_id,))
    dado = cursor.fetchone()
    conn.close()
    return dado

def inserir_produto(nome, custo, venda, estoque):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO produtos (nome, preco_custo, preco_venda, estoque) VALUES (?, ?, ?, ?)",
        (nome, custo, venda, estoque)
    )
    conn.commit()
    conn.close()

def atualizar_produto(prod_id, nome, custo, venda, estoque):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE produtos 
           SET nome = ?, preco_custo = ?, preco_venda = ?, estoque = ? 
           WHERE id = ?""",
        (nome, custo, venda, estoque, prod_id)
    )
    conn.commit()
    conn.close()

def excluir_produto(prod_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM produtos WHERE id = ?", (prod_id,))
    conn.commit()
    conn.close()

def obter_resumo_estoque():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COALESCE(SUM(preco_custo * estoque), 0),
               COALESCE(SUM(estoque), 0)
        FROM produtos
    """)
    resumo = cursor.fetchone()
    conn.close()
    return resumo

# --- OPERAÇÕES DE VENDAS (GERAL, TELEFONES E CANCELAMENTO) ---
def registrar_venda(itens_carrinho, pagamentos):
    conn = conectar()
    cursor = conn.cursor()

    grupo_id = uuid.uuid4().hex
    formas_usadas = [forma for forma, valor in pagamentos.items() if valor > 0]
    if len(formas_usadas) == 1:
        descricao_pgto = formas_usadas[0]
    else:
        descricao_pgto = "Misto (" + " + ".join(formas_usadas) + ")"

    for item in itens_carrinho:
        cursor.execute(
            "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
            (item["qtd"], item["id"])
        )
        cursor.execute(
            """INSERT INTO vendas 
               (produto_id, produto_nome, quantidade, total_venda, lucro_total, forma_pagamento, detalhado, grupo_id) 
               VALUES (?, ?, ?, ?, ?, ?, 1, ?)""",
            (item["id"], item["nome"], item["qtd"], item["subtotal"], item["lucro"], descricao_pgto, grupo_id)
        )

    for forma, valor in pagamentos.items():
        if valor > 0:
            cursor.execute(
                "INSERT INTO venda_pagamentos (forma_pagamento, valor, grupo_id) VALUES (?, ?, ?)",
                (forma, round(valor, 2), grupo_id)
            )

    conn.commit()
    conn.close()

def registrar_venda_telefone(itens_carrinho, pagamentos, cliente_id, cliente_nome, aparelho_troca=None):
    conn = conectar()
    cursor = conn.cursor()

    grupo_id = uuid.uuid4().hex
    troca_prod_id = None
    troca_desc = ""
    troca_val = 0.0

    if aparelho_troca and aparelho_troca["valor"] > 0:
        troca_val = round(aparelho_troca["valor"], 2)
        venda_sugerida = round(troca_val * 1.10, 2)
        troca_desc = f"{aparelho_troca['nome']} (R$ {troca_val:.2f})"

        cursor.execute(
            "INSERT INTO produtos (nome, preco_custo, preco_venda, estoque) VALUES (?, ?, ?, 1)",
            (aparelho_troca["nome"], troca_val, venda_sugerida),
        )
        troca_prod_id = cursor.lastrowid

    partes_pgto = []
    if troca_val > 0:
        partes_pgto.append(f"Entrada: {aparelho_troca['nome']}")
    for forma, valor in pagamentos.items():
        if valor > 0:
            partes_pgto.append(forma)

    if len(partes_pgto) == 1:
        descricao_pgto = partes_pgto[0]
    else:
        descricao_pgto = "Misto (" + " + ".join(partes_pgto) + ")"

    for item in itens_carrinho:
        cursor.execute(
            "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
            (item["qtd"], item["id"]),
        )
        cursor.execute(
            """INSERT INTO vendas 
               (produto_id, produto_nome, quantidade, total_venda, lucro_total, forma_pagamento,
                detalhado, grupo_id, cliente_id, cliente_nome, troca_produto_id, troca_descricao, troca_valor) 
               VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?)""",
            (
                item["id"],
                item["nome"],
                item["qtd"],
                item["subtotal"],
                item["lucro"],
                descricao_pgto,
                grupo_id,
                cliente_id,
                cliente_nome,
                troca_prod_id,
                troca_desc,
                troca_val,
            ),
        )

    for forma, valor in pagamentos.items():
        if valor > 0:
            cursor.execute(
                "INSERT INTO venda_pagamentos (forma_pagamento, valor, grupo_id) VALUES (?, ?, ?)",
                (forma, round(valor, 2), grupo_id),
            )

    conn.commit()
    conn.close()

def obter_detalhes_cancelamento(venda_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, produto_id, produto_nome, quantidade, total_venda, forma_pagamento, data,
               COALESCE(detalhado, 0), grupo_id, COALESCE(cliente_nome, ''),
               troca_produto_id, COALESCE(troca_descricao, ''), COALESCE(troca_valor, 0)
        FROM vendas
        WHERE id = ?
    """, (venda_id,))
    venda = cursor.fetchone()
    if not venda:
        conn.close()
        return None

    (
        _,
        prod_id,
        prod_nome,
        qtd,
        total_venda,
        forma_pgto,
        data_venda,
        detalhado,
        grupo_id,
        cliente_nome,
        troca_prod_id,
        troca_desc,
        troca_val,
    ) = venda

    eh_mista = forma_pgto.startswith("Misto") or (troca_prod_id is not None)

    if eh_mista:
        if grupo_id:
            cursor.execute(
                "SELECT id, produto_id, produto_nome, quantidade, total_venda FROM vendas WHERE grupo_id = ?",
                (grupo_id,),
            )
            itens = cursor.fetchall()
            cursor.execute(
                "SELECT forma_pagamento, valor FROM venda_pagamentos WHERE grupo_id = ?",
                (grupo_id,),
            )
            pagamentos = cursor.fetchall()
        else:
            cursor.execute(
                "SELECT id, produto_id, produto_nome, quantidade, total_venda FROM vendas WHERE data = ? AND forma_pagamento = ?",
                (data_venda, forma_pgto),
            )
            itens = cursor.fetchall()
            cursor.execute(
                "SELECT forma_pagamento, valor FROM venda_pagamentos WHERE data = ?",
                (data_venda,),
            )
            pagamentos = cursor.fetchall()
    else:
        itens = [(venda_id, prod_id, prod_nome, qtd, total_venda)]
        pagamentos = [(forma_pgto, total_venda)]

    conn.close()
    return {
        "eh_mista": eh_mista,
        "grupo_id": grupo_id,
        "data": data_venda,
        "forma_pagamento": forma_pgto,
        "detalhado": detalhado,
        "cliente_nome": cliente_nome,
        "troca_produto_id": troca_prod_id,
        "troca_descricao": troca_desc,
        "troca_valor": troca_val,
        "itens": itens,
        "pagamentos": pagamentos,
    }

def cancelar_venda(venda_id):
    detalhes = obter_detalhes_cancelamento(venda_id)
    if not detalhes:
        return False

    conn = conectar()
    cursor = conn.cursor()

    for item_id, prod_id, _, qtd, _ in detalhes["itens"]:
        if prod_id is not None:
            cursor.execute("UPDATE produtos SET estoque = estoque + ? WHERE id = ?", (qtd, prod_id))
        cursor.execute("DELETE FROM vendas WHERE id = ?", (item_id,))

    if detalhes["troca_produto_id"] is not None:
        cursor.execute("DELETE FROM produtos WHERE id = ?", (detalhes["troca_produto_id"],))

    if detalhes["eh_mista"]:
        if detalhes["grupo_id"]:
            cursor.execute("DELETE FROM venda_pagamentos WHERE grupo_id = ?", (detalhes["grupo_id"],))
        else:
            cursor.execute("DELETE FROM venda_pagamentos WHERE data = ?", (detalhes["data"],))
    elif detalhes["detalhado"] == 1 and detalhes["pagamentos"]:
        forma_pgto, total_venda = detalhes["pagamentos"][0]
        cursor.execute(
            "INSERT INTO venda_pagamentos (forma_pagamento, valor, data) VALUES (?, ?, ?)",
            (forma_pgto, round(-total_venda, 2), detalhes["data"]),
        )

    conn.commit()
    conn.close()
    return True

def listar_vendas():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, strftime('%d/%m/%Y %H:%M', data), produto_nome, quantidade,
               (total_venda - lucro_total) AS custo_total,
               total_venda, lucro_total, forma_pagamento, COALESCE(cliente_nome, '-')
        FROM vendas
        ORDER BY id DESC
    """)
    dados = cursor.fetchall()
    conn.close()
    return dados

def obter_resumo_financeiro():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COALESCE(SUM(total_venda), 0),
               COALESCE(SUM(total_venda - lucro_total), 0),
               COALESCE(SUM(lucro_total), 0),
               COUNT(id)
        FROM vendas
    """)
    resumo = cursor.fetchone()
    conn.close()
    return resumo

# --- SUPRIMENTO E SANGRIA (DINHEIRO) ---
def registrar_movimentacao_caixa(tipo, descricao, valor):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO movimentacoes_caixa (tipo, descricao, valor) VALUES (?, ?, ?)",
        (tipo, descricao, round(valor, 2))
    )
    conn.commit()
    conn.close()

def excluir_movimentacao_caixa(mov_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM movimentacoes_caixa WHERE id = ?", (mov_id,))
    conn.commit()
    conn.close()

def listar_movimentacoes_caixa():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, strftime('%d/%m/%Y %H:%M', data), tipo, descricao, valor
        FROM movimentacoes_caixa
        ORDER BY id DESC
    """)
    dados = cursor.fetchall()
    conn.close()
    return dados

# --- OPERAÇÕES DE ABERTURA E FECHAMENTO DE CAIXA ---
def obter_ultimo_fechamento():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT valor_fechamento, strftime('%d/%m/%Y', data_dia)
        FROM caixa_diario
        WHERE status = 'FECHADO' AND data_dia < date('now', 'localtime')
        ORDER BY data_dia DESC
        LIMIT 1
    """)
    dado = cursor.fetchone()
    conn.close()
    return dado if dado else (0.0, None)

def obter_caixa_hoje():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, strftime('%d/%m/%Y', data_dia), valor_abertura, valor_fechamento, status, COALESCE(observacao, '')
        FROM caixa_diario
        WHERE data_dia = date('now', 'localtime')
    """)
    dado = cursor.fetchone()
    conn.close()
    return dado

def abrir_caixa_hoje(valor_abertura):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO caixa_diario (data_dia, valor_abertura, valor_fechamento, status)
        VALUES (date('now', 'localtime'), ?, NULL, 'ABERTO')
        ON CONFLICT(data_dia) DO UPDATE SET
            valor_abertura = excluded.valor_abertura,
            status = 'ABERTO'
    """, (valor_abertura,))
    conn.commit()
    conn.close()

def fechar_caixa_hoje(valor_fechamento, observacao=""):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE caixa_diario
        SET valor_fechamento = ?, status = 'FECHADO', observacao = ?
        WHERE data_dia = date('now', 'localtime')
    """, (valor_fechamento, observacao))
    conn.commit()
    conn.close()

def obter_movimento_hoje():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT forma_pagamento, COALESCE(SUM(valor), 0)
        FROM venda_pagamentos
        WHERE date(data) = date('now', 'localtime')
        GROUP BY forma_pagamento
    """)
    por_pgto = dict(cursor.fetchall())

    cursor.execute("""
        SELECT forma_pagamento, COALESCE(SUM(total_venda), 0)
        FROM vendas
        WHERE date(data) = date('now', 'localtime') AND COALESCE(detalhado, 0) = 0
        GROUP BY forma_pagamento
    """)
    for forma, soma in cursor.fetchall():
        por_pgto[forma] = por_pgto.get(forma, 0.0) + soma

    cursor.execute("""
        SELECT COALESCE(SUM(total_venda), 0),
               COALESCE(SUM(total_venda - lucro_total), 0),
               COALESCE(SUM(lucro_total), 0)
        FROM vendas
        WHERE date(data) = date('now', 'localtime')
    """)
    totais = cursor.fetchone()

    cursor.execute("""
        SELECT tipo, COALESCE(SUM(valor), 0)
        FROM movimentacoes_caixa
        WHERE date(data) = date('now', 'localtime')
        GROUP BY tipo
    """)
    movs_caixa = dict(cursor.fetchall())

    conn.close()

    dinheiro = por_pgto.get("Dinheiro", 0.0)
    pix = por_pgto.get("Pix", 0.0)
    debito = por_pgto.get("Cartão de Débito", 0.0)
    credito = por_pgto.get("Cartão de Crédito", 0.0)
    suprimentos = movs_caixa.get("SUPRIMENTO", 0.0)
    sangrias = movs_caixa.get("SANGRIA", 0.0)

    return {
        "dinheiro": dinheiro,
        "pix": pix,
        "debito": debito,
        "credito": credito,
        "outros_digitais": pix + debito + credito,
        "suprimentos": suprimentos,
        "sangrias": sangrias,
        "faturamento_dia": totais[0],
        "custo_dia": totais[1],
        "lucro_dia": totais[2],
    }