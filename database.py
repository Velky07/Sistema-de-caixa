import sqlite3
import uuid
from datetime import datetime

DB_NAME = "caixa_loja.db"


def conectar():
    conn = sqlite3.connect(DB_NAME)
    return conn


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
            troca_valor REAL DEFAULT 0,
            observacao_nota TEXT DEFAULT ''
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS venda_pagamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            forma_pagamento TEXT NOT NULL,
            valor REAL NOT NULL,
            data TIMESTAMP DEFAULT (datetime('now', 'localtime')),
            grupo_id TEXT
        )
    """)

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

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS despesas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            categoria TEXT NOT NULL,
            descricao TEXT NOT NULL,
            valor REAL NOT NULL,
            data TIMESTAMP DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # Migração segura para bancos já existentes
    cursor.execute("PRAGMA table_info(vendas)")
    colunas_vendas = {row[1] for row in cursor.fetchall()}
    colunas_extras = {
        "detalhado": "INTEGER DEFAULT 0",
        "grupo_id": "TEXT",
        "cliente_id": "INTEGER",
        "cliente_nome": "TEXT",
        "troca_produto_id": "INTEGER",
        "troca_descricao": "TEXT",
        "troca_valor": "REAL DEFAULT 0",
        "observacao_nota": "TEXT DEFAULT ''",
    }
    for col, tipo_sql in colunas_extras.items():
        if col not in colunas_vendas:
            cursor.execute(f"ALTER TABLE vendas ADD COLUMN {col} {tipo_sql}")

    cursor.execute("PRAGMA table_info(venda_pagamentos)")
    colunas_pgto = {row[1] for row in cursor.fetchall()}
    if "grupo_id" not in colunas_pgto:
        cursor.execute("ALTER TABLE venda_pagamentos ADD COLUMN grupo_id TEXT")

    conn.commit()
    conn.close()


# ==============================================================================
# PRODUTOS
# ==============================================================================
def listar_produtos(filtro=""):
    conn = conectar()
    cursor = conn.cursor()
    if filtro:
        termo = f"%{filtro}%"
        cursor.execute(
            "SELECT id, nome, preco_custo, preco_venda, estoque FROM produtos WHERE nome LIKE ? OR CAST(id AS TEXT) LIKE ?",
            (termo, termo),
        )
    else:
        cursor.execute("SELECT id, nome, preco_custo, preco_venda, estoque FROM produtos")
    dados = cursor.fetchall()
    conn.close()
    return dados


def obter_produto(prod_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, nome, preco_custo, preco_venda, estoque FROM produtos WHERE id = ?",
        (prod_id,),
    )
    dado = cursor.fetchone()
    conn.close()
    return dado


def inserir_produto(nome, preco_custo, preco_venda, estoque):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO produtos (nome, preco_custo, preco_venda, estoque) VALUES (?, ?, ?, ?)",
        (nome, preco_custo, preco_venda, estoque),
    )
    novo_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return novo_id


def atualizar_produto(prod_id, nome, preco_custo, preco_venda, estoque):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE produtos SET nome = ?, preco_custo = ?, preco_venda = ?, estoque = ? WHERE id = ?",
        (nome, preco_custo, preco_venda, estoque, prod_id),
    )
    conn.commit()
    conn.close()


def excluir_produto(prod_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM produtos WHERE id = ?", (prod_id,))
    conn.commit()
    conn.close()


# ==============================================================================
# CLIENTES
# ==============================================================================
def listar_clientes(filtro=""):
    conn = conectar()
    cursor = conn.cursor()
    if filtro:
        termo = f"%{filtro}%"
        cursor.execute(
            """
            SELECT id, nome, COALESCE(telefone, ''), COALESCE(cpf, ''), COALESCE(observacoes, ''),
                   strftime('%d/%m/%Y %H:%M', data_cadastro)
            FROM clientes
            WHERE nome LIKE ? OR COALESCE(telefone, '') LIKE ? OR COALESCE(cpf, '') LIKE ?
            ORDER BY nome ASC
            """,
            (termo, termo, termo),
        )
    else:
        cursor.execute(
            """
            SELECT id, nome, COALESCE(telefone, ''), COALESCE(cpf, ''), COALESCE(observacoes, ''),
                   strftime('%d/%m/%Y %H:%M', data_cadastro)
            FROM clientes
            ORDER BY nome ASC
            """
        )
    dados = cursor.fetchall()
    conn.close()
    return dados


def obter_cliente(cliente_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, nome, COALESCE(telefone, ''), COALESCE(cpf, ''), COALESCE(observacoes, ''),
               strftime('%d/%m/%Y %H:%M', data_cadastro)
        FROM clientes
        WHERE id = ?
        """,
        (cliente_id,),
    )
    dado = cursor.fetchone()
    conn.close()
    return dado


def inserir_cliente(nome, telefone="", cpf="", observacoes=""):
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


def atualizar_cliente(cliente_id, nome, telefone="", cpf="", observacoes=""):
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
        """
        SELECT id, strftime('%d/%m/%Y %H:%M', data), produto_nome, quantidade,
               total_venda, forma_pagamento, COALESCE(troca_descricao, '')
        FROM vendas
        WHERE cliente_id = ?
        ORDER BY id DESC
        """,
        (cliente_id,),
    )
    dados = cursor.fetchall()
    conn.close()
    return dados


# ==============================================================================
# VENDAS (PDV GERAL E VENDA DE TELEFONES)
# ==============================================================================
def registrar_venda(itens_carrinho, pagamentos):
    conn = conectar()
    cursor = conn.cursor()
    grupo_id = str(uuid.uuid4())
    eh_mista = len(pagamentos) > 1

    if eh_mista:
        forma_resumo = "Misto (" + " + ".join(f"{k}: R$ {v:.2f}" for k, v in pagamentos.items()) + ")"
    else:
        forma_resumo = next(iter(pagamentos.keys()))

    for item in itens_carrinho:
        cursor.execute(
            """
            INSERT INTO vendas (
                produto_id, produto_nome, quantidade, total_venda, lucro_total,
                forma_pagamento, detalhado, grupo_id
            )
            VALUES (?, ?, ?, ?, ?, ?, 1, ?)
            """,
            (
                item["id"],
                item["nome"],
                item["qtd"],
                item["subtotal"],
                item["lucro"],
                forma_resumo,
                grupo_id,
            ),
        )
        cursor.execute(
            "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
            (item["qtd"], item["id"]),
        )

    for forma, valor in pagamentos.items():
        if valor > 0:
            cursor.execute(
                "INSERT INTO venda_pagamentos (forma_pagamento, valor, grupo_id) VALUES (?, ?, ?)",
                (forma, valor, grupo_id),
            )

    conn.commit()
    conn.close()
    return grupo_id


def registrar_venda_telefone(
    itens_carrinho,
    pagamentos,
    cliente_id,
    cliente_nome,
    aparelho_troca=None,
    observacao_nota="",
):
    conn = conectar()
    cursor = conn.cursor()
    grupo_id = str(uuid.uuid4())

    troca_prod_id = None
    troca_desc = ""
    troca_val = 0.0

    if aparelho_troca and aparelho_troca.get("valor", 0) > 0:
        troca_nome = aparelho_troca["nome"].strip()
        troca_val = round(float(aparelho_troca["valor"]), 2)
        preco_revenda = round(troca_val * 1.10, 2)

        cursor.execute(
            "INSERT INTO produtos (nome, preco_custo, preco_venda, estoque) VALUES (?, ?, ?, 1)",
            (troca_nome, troca_val, preco_revenda),
        )
        troca_prod_id = cursor.lastrowid
        troca_desc = f"{troca_nome} (Entrada: R$ {troca_val:.2f})"

    partes_pgto = []
    if troca_val > 0:
        partes_pgto.append(f"Entrada: R$ {troca_val:.2f}")
    for k, v in pagamentos.items():
        if v > 0:
            partes_pgto.append(f"{k}: R$ {v:.2f}")

    if len(partes_pgto) == 1 and troca_val == 0:
        forma_resumo = next(iter(pagamentos.keys()))
    else:
        forma_resumo = " | ".join(partes_pgto)

    primeiro_venda_id = None
    for idx, item in enumerate(itens_carrinho):
        cursor.execute(
            """
            INSERT INTO vendas (
                produto_id, produto_nome, quantidade, total_venda, lucro_total,
                forma_pagamento, detalhado, grupo_id, cliente_id, cliente_nome,
                troca_produto_id, troca_descricao, troca_valor, observacao_nota
            )
            VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item["id"],
                item["nome"],
                item["qtd"],
                item["subtotal"],
                item["lucro"],
                forma_resumo,
                grupo_id,
                cliente_id,
                cliente_nome,
                troca_prod_id if idx == 0 else None,
                troca_desc if idx == 0 else "",
                troca_val if idx == 0 else 0.0,
                observacao_nota.strip(),
            ),
        )
        if primeiro_venda_id is None:
            primeiro_venda_id = cursor.lastrowid

        cursor.execute(
            "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
            (item["qtd"], item["id"]),
        )

    for forma, valor in pagamentos.items():
        if valor > 0:
            cursor.execute(
                "INSERT INTO venda_pagamentos (forma_pagamento, valor, grupo_id) VALUES (?, ?, ?)",
                (forma, valor, grupo_id),
            )

    conn.commit()
    conn.close()
    return primeiro_venda_id


def listar_vendas_telefone(filtro=""):
    conn = conectar()
    cursor = conn.cursor()
    termo = f"%{filtro.strip()}%"
    cursor.execute(
        """
        SELECT
            v.id,
            strftime('%d/%m/%Y %H:%M', v.data),
            COALESCE(c.nome, v.cliente_nome, 'Cliente não identificado'),
            COALESCE(c.cpf, ''),
            COALESCE(c.telefone, ''),
            v.produto_nome,
            v.quantidade,
            v.total_venda,
            v.forma_pagamento,
            COALESCE(v.troca_descricao, ''),
            COALESCE(v.observacao_nota, '')
        FROM vendas v
        LEFT JOIN clientes c ON v.cliente_id = c.id
        WHERE v.cliente_id IS NOT NULL
          AND (
              COALESCE(c.nome, v.cliente_nome, '') LIKE ?
              OR COALESCE(c.cpf, '') LIKE ?
              OR COALESCE(c.telefone, '') LIKE ?
              OR v.produto_nome LIKE ?
              OR COALESCE(v.observacao_nota, '') LIKE ?
              OR CAST(v.id AS TEXT) LIKE ?
          )
        ORDER BY v.id DESC
        """,
        (termo, termo, termo, termo, termo, termo),
    )
    dados = cursor.fetchall()
    conn.close()
    return dados


def obter_dados_nota_telefone(venda_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT
            v.id,
            strftime('%d/%m/%Y %H:%M', v.data) AS data_compra,
            v.grupo_id,
            v.produto_nome,
            v.quantidade,
            v.total_venda,
            v.forma_pagamento,
            COALESCE(v.troca_descricao, '') AS troca_descricao,
            COALESCE(v.troca_valor, 0) AS troca_valor,
            COALESCE(v.observacao_nota, '') AS observacao_nota,
            COALESCE(c.nome, v.cliente_nome, 'Não informado') AS cliente_nome,
            COALESCE(c.cpf, 'Não informado') AS cliente_cpf,
            COALESCE(c.telefone, 'Não informado') AS cliente_telefone,
            COALESCE(c.observacoes, '') AS cliente_obs
        FROM vendas v
        LEFT JOIN clientes c ON v.cliente_id = c.id
        WHERE v.id = ?
        """,
        (venda_id,),
    )
    row = cursor.fetchone()
    if not row:
        conn.close()
        return None

    grupo_id = row[2]
    itens = []
    total_geral = 0.0

    if grupo_id:
        cursor.execute(
            """
            SELECT produto_nome, quantidade, total_venda
            FROM vendas
            WHERE grupo_id = ?
            ORDER BY id ASC
            """,
            (grupo_id,),
        )
        for item_row in cursor.fetchall():
            itens.append({
                "produto": item_row[0],
                "qtd": item_row[1],
                "subtotal": float(item_row[2]),
            })
            total_geral += float(item_row[2])
    else:
        itens.append({
            "produto": row[3],
            "qtd": row[4],
            "subtotal": float(row[5]),
        })
        total_geral = float(row[5])

    conn.close()

    return {
        "numero_venda": row[0],
        "data_compra": row[1],
        "itens": itens,
        "produto_principal": row[3],
        "valor_total": round(total_geral, 2),
        "forma_pagamento": row[6],
        "troca_descricao": row[7],
        "troca_valor": float(row[8] or 0.0),
        "observacao_nota": row[9],
        "cliente_nome": row[10],
        "cliente_cpf": row[11],
        "cliente_telefone": row[12],
        "cliente_obs": row[13],
    }


def listar_vendas(mes_ano=None):
    """mes_ano: formato 'MM/YYYY', None ou 'Todos' para listar tudo."""
    conn = conectar()
    cursor = conn.cursor()
    if mes_ano and mes_ano != "Todos":
        cursor.execute(
            """
            SELECT
                id,
                strftime('%d/%m/%Y %H:%M', data),
                produto_nome,
                quantidade,
                ROUND(total_venda - lucro_total, 2) AS custo_total,
                total_venda,
                lucro_total,
                forma_pagamento,
                COALESCE(cliente_nome, '-')
            FROM vendas
            WHERE strftime('%m/%Y', data) = ?
            ORDER BY id DESC
            """,
            (mes_ano,),
        )
    else:
        cursor.execute(
            """
            SELECT
                id,
                strftime('%d/%m/%Y %H:%M', data),
                produto_nome,
                quantidade,
                ROUND(total_venda - lucro_total, 2) AS custo_total,
                total_venda,
                lucro_total,
                forma_pagamento,
                COALESCE(cliente_nome, '-')
            FROM vendas
            ORDER BY id DESC
            """
        )
    dados = cursor.fetchall()
    conn.close()
    return dados


def obter_detalhes_cancelamento(venda_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, produto_id, produto_nome, quantidade, total_venda, forma_pagamento,
               grupo_id, cliente_nome, troca_produto_id, troca_descricao
        FROM vendas
        WHERE id = ?
        """,
        (venda_id,),
    )
    alvo = cursor.fetchone()
    if not alvo:
        conn.close()
        return None

    grupo_id = alvo[6]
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
        itens = [(alvo[0], alvo[1], alvo[2], alvo[3], alvo[4])]
        pagamentos = [(alvo[5], alvo[4])]

    conn.close()
    eh_mista = len(itens) > 1 or len(pagamentos) > 1 or bool(alvo[9])
    return {
        "eh_mista": eh_mista,
        "itens": itens,
        "pagamentos": pagamentos,
        "forma_pagamento": alvo[5],
        "cliente_nome": alvo[7],
        "troca_produto_id": alvo[8],
        "troca_descricao": alvo[9],
    }


def cancelar_venda(venda_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT grupo_id, produto_id, quantidade, troca_produto_id FROM vendas WHERE id = ?",
        (venda_id,),
    )
    alvo = cursor.fetchone()
    if not alvo:
        conn.close()
        return

    grupo_id, prod_id, qtd, troca_prod_id = alvo

    if grupo_id:
        cursor.execute("SELECT produto_id, quantidade, troca_produto_id FROM vendas WHERE grupo_id = ?", (grupo_id,))
        linhas = cursor.fetchall()
        for p_id, q, t_id in linhas:
            if p_id:
                cursor.execute("UPDATE produtos SET estoque = estoque + ? WHERE id = ?", (q, p_id))
            if t_id:
                cursor.execute("DELETE FROM produtos WHERE id = ?", (t_id,))
        cursor.execute("DELETE FROM venda_pagamentos WHERE grupo_id = ?", (grupo_id,))
        cursor.execute("DELETE FROM vendas WHERE grupo_id = ?", (grupo_id,))
    else:
        if prod_id:
            cursor.execute("UPDATE produtos SET estoque = estoque + ? WHERE id = ?", (qtd, prod_id))
        if troca_prod_id:
            cursor.execute("DELETE FROM produtos WHERE id = ?", (troca_prod_id,))
        cursor.execute("DELETE FROM vendas WHERE id = ?", (venda_id,))

    conn.commit()
    conn.close()


# ==============================================================================
# DESPESAS DA LOJA E FECHAMENTO MENSAL (INDEPENDENTE DE FORMA DE PAGAMENTO)
# ==============================================================================
def registrar_despesa(categoria, descricao, valor, data_iso=None):
    """data_iso: formato 'YYYY-MM-DD HH:MM:SS' ou None para data/hora atual."""
    conn = conectar()
    cursor = conn.cursor()
    if data_iso:
        cursor.execute(
            "INSERT INTO despesas (categoria, descricao, valor, data) VALUES (?, ?, ?, ?)",
            (categoria.strip(), descricao.strip(), round(float(valor), 2), data_iso),
        )
    else:
        cursor.execute(
            "INSERT INTO despesas (categoria, descricao, valor) VALUES (?, ?, ?)",
            (categoria.strip(), descricao.strip(), round(float(valor), 2)),
        )
    novo_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return novo_id


def listar_despesas(mes_ano=None):
    """mes_ano: formato 'MM/YYYY', None ou 'Todos' para listar todas."""
    conn = conectar()
    cursor = conn.cursor()
    if mes_ano and mes_ano != "Todos":
        cursor.execute(
            """
            SELECT id, strftime('%d/%m/%Y', data), categoria, descricao, valor
            FROM despesas
            WHERE strftime('%m/%Y', data) = ?
            ORDER BY date(data) DESC, id DESC
            """,
            (mes_ano,),
        )
    else:
        cursor.execute(
            """
            SELECT id, strftime('%d/%m/%Y', data), categoria, descricao, valor
            FROM despesas
            ORDER BY date(data) DESC, id DESC
            """
        )
    dados = cursor.fetchall()
    conn.close()
    return dados


def excluir_despesa(despesa_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM despesas WHERE id = ?", (despesa_id,))
    conn.commit()
    conn.close()


def listar_meses_disponiveis():
    """Retorna lista de 'MM/YYYY' com registros (sempre incluindo o mês atual)."""
    mes_atual = datetime.now().strftime("%m/%Y")
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT DISTINCT mes_ano, ano_mes FROM (
            SELECT strftime('%m/%Y', data) AS mes_ano, strftime('%Y-%m', data) AS ano_mes FROM vendas
            UNION
            SELECT strftime('%m/%Y', data) AS mes_ano, strftime('%Y-%m', data) AS ano_mes FROM despesas
            UNION
            SELECT strftime('%m/%Y', data) AS mes_ano, strftime('%Y-%m', data) AS ano_mes FROM movimentacoes_caixa
        )
        WHERE mes_ano IS NOT NULL
        ORDER BY ano_mes DESC
    """)
    meses = [row[0] for row in cursor.fetchall()]
    conn.close()

    if mes_atual not in meses:
        meses.insert(0, mes_atual)
    return meses


def obter_resumo_mensal(mes_ano=None):
    """Calcula faturamento, custo dos produtos, lucro das vendas, despesas e lucro líquido real."""
    conn = conectar()
    cursor = conn.cursor()

    if mes_ano and mes_ano != "Todos":
        cursor.execute(
            """
            SELECT COALESCE(SUM(total_venda), 0), COALESCE(SUM(lucro_total), 0)
            FROM vendas
            WHERE strftime('%m/%Y', data) = ?
            """,
            (mes_ano,),
        )
        faturamento, lucro_vendas = cursor.fetchone()

        cursor.execute(
            """
            SELECT COALESCE(SUM(valor), 0)
            FROM despesas
            WHERE strftime('%m/%Y', data) = ?
            """,
            (mes_ano,),
        )
        total_despesas = cursor.fetchone()[0]
    else:
        cursor.execute("SELECT COALESCE(SUM(total_venda), 0), COALESCE(SUM(lucro_total), 0) FROM vendas")
        faturamento, lucro_vendas = cursor.fetchone()

        cursor.execute("SELECT COALESCE(SUM(valor), 0) FROM despesas")
        total_despesas = cursor.fetchone()[0]

    conn.close()

    faturamento = round(float(faturamento or 0.0), 2)
    lucro_vendas = round(float(lucro_vendas or 0.0), 2)
    custo_produtos = round(faturamento - lucro_vendas, 2)
    total_despesas = round(float(total_despesas or 0.0), 2)
    lucro_liquido_real = round(lucro_vendas - total_despesas, 2)

    return {
        "faturamento": faturamento,
        "custo_produtos": custo_produtos,
        "lucro_vendas": lucro_vendas,
        "despesas": total_despesas,
        "lucro_liquido_real": lucro_liquido_real,
    }


# ==============================================================================
# CAIXA DIÁRIO E RELATÓRIOS
# ==============================================================================
def obter_caixa_hoje():
    hoje_iso = datetime.now().strftime("%Y-%m-%d")
    hoje_br = datetime.now().strftime("%d/%m/%Y")
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, data_dia, valor_abertura, valor_fechamento, status, COALESCE(observacao, '') FROM caixa_diario WHERE data_dia IN (?, ?)",
        (hoje_iso, hoje_br),
    )
    row = cursor.fetchone()
    conn.close()
    return row


def obter_ultimo_fechamento():
    hoje_iso = datetime.now().strftime("%Y-%m-%d")
    hoje_br = datetime.now().strftime("%d/%m/%Y")
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT valor_fechamento, data_dia
        FROM caixa_diario
        WHERE valor_fechamento IS NOT NULL AND data_dia NOT IN (?, ?)
        ORDER BY id DESC
        LIMIT 1
        """,
        (hoje_iso, hoje_br),
    )
    row = cursor.fetchone()
    conn.close()
    if row:
        return float(row[0]), row[1]
    return 0.0, None


def abrir_caixa_hoje(valor_abertura):
    hoje_iso = datetime.now().strftime("%Y-%m-%d")
    caixa = obter_caixa_hoje()
    conn = conectar()
    cursor = conn.cursor()
    if caixa:
        cursor.execute(
            "UPDATE caixa_diario SET valor_abertura = ?, status = 'ABERTO' WHERE id = ?",
            (valor_abertura, caixa[0]),
        )
    else:
        cursor.execute(
            "INSERT INTO caixa_diario (data_dia, valor_abertura, status, observacao) VALUES (?, ?, 'ABERTO', '')",
            (hoje_iso, valor_abertura),
        )
    conn.commit()
    conn.close()


def fechar_caixa_hoje(valor_fechamento, observacao=""):
    caixa = obter_caixa_hoje()
    if not caixa:
        return
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE caixa_diario SET valor_fechamento = ?, status = 'FECHADO', observacao = ? WHERE id = ?",
        (valor_fechamento, observacao, caixa[0]),
    )
    conn.commit()
    conn.close()


def registrar_movimentacao_caixa(tipo, descricao, valor):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO movimentacoes_caixa (tipo, descricao, valor) VALUES (?, ?, ?)",
        (tipo, descricao, valor),
    )
    conn.commit()
    conn.close()


def listar_movimentacoes_caixa(mes_ano=None):
    """mes_ano: formato 'MM/YYYY', None ou 'Todos' para listar todas."""
    conn = conectar()
    cursor = conn.cursor()
    if mes_ano and mes_ano != "Todos":
        cursor.execute(
            """
            SELECT id, strftime('%d/%m/%Y %H:%M', data), tipo, descricao, valor
            FROM movimentacoes_caixa
            WHERE strftime('%m/%Y', data) = ?
            ORDER BY id DESC
            """,
            (mes_ano,),
        )
    else:
        cursor.execute(
            "SELECT id, strftime('%d/%m/%Y %H:%M', data), tipo, descricao, valor FROM movimentacoes_caixa ORDER BY id DESC"
        )
    dados = cursor.fetchall()
    conn.close()
    return dados


def excluir_movimentacao_caixa(mov_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM movimentacoes_caixa WHERE id = ?", (mov_id,))
    conn.commit()
    conn.close()


def obter_movimento_hoje():
    hoje_iso = datetime.now().strftime("%Y-%m-%d")
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT forma_pagamento, COALESCE(SUM(valor), 0)
        FROM venda_pagamentos
        WHERE date(data) = ?
        GROUP BY forma_pagamento
        """,
        (hoje_iso,),
    )
    pgtos = dict(cursor.fetchall())

    dinheiro = float(pgtos.get("Dinheiro", 0.0))
    pix = float(pgtos.get("Pix", 0.0))
    debito = float(pgtos.get("Cartão de Débito", 0.0))
    credito = float(pgtos.get("Cartão de Crédito", 0.0))
    outros_digitais = round(pix + debito + credito, 2)

    cursor.execute(
        """
        SELECT tipo, COALESCE(SUM(valor), 0)
        FROM movimentacoes_caixa
        WHERE date(data) = ?
        GROUP BY tipo
        """,
        (hoje_iso,),
    )
    movs = dict(cursor.fetchall())
    suprimentos = float(movs.get("SUPRIMENTO", 0.0))
    sangrias = float(movs.get("SANGRIA", 0.0))

    cursor.execute(
        """
        SELECT COALESCE(SUM(total_venda), 0), COALESCE(SUM(lucro_total), 0)
        FROM vendas
        WHERE date(data) = ?
        """,
        (hoje_iso,),
    )
    fat_dia, lucro_dia = cursor.fetchone()
    fat_dia = float(fat_dia or 0.0)
    lucro_dia = float(lucro_dia or 0.0)
    custo_dia = round(fat_dia - lucro_dia, 2)

    conn.close()
    return {
        "dinheiro": dinheiro,
        "pix": pix,
        "debito": debito,
        "credito": credito,
        "outros_digitais": outros_digitais,
        "suprimentos": suprimentos,
        "sangrias": sangrias,
        "faturamento_dia": fat_dia,
        "custo_dia": custo_dia,
        "lucro_dia": lucro_dia,
    }


def obter_resumo_estoque():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COALESCE(SUM(preco_custo * estoque), 0), COALESCE(SUM(estoque), 0) FROM produtos WHERE estoque > 0"
    )
    custo, qtd = cursor.fetchone()
    conn.close()
    return float(custo or 0.0), int(qtd or 0)


def obter_resumo_financeiro():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT COALESCE(SUM(total_venda), 0), COALESCE(SUM(lucro_total), 0) FROM vendas")
    faturamento, lucro = cursor.fetchone()
    faturamento = float(faturamento or 0.0)
    lucro = float(lucro or 0.0)
    custo = round(faturamento - lucro, 2)
    conn.close()
    return faturamento, custo, lucro, 0.0