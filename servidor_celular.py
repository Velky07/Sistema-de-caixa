import os
import sys
import socket
from datetime import datetime
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import uvicorn
import database as db
from venda_telefones import gerar_pdf_nota_telefone
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Oliz Imports - API Completa Mobile", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================================================================
# MODELOS DE ENTRADA (PYDANTIC)
# ==============================================================================
class ProdutoIn(BaseModel):
    nome: str
    preco_custo: float = Field(ge=0)
    preco_venda: float = Field(ge=0)
    estoque: int = Field(ge=0)


class ClienteIn(BaseModel):
    nome: str
    telefone: str = ""
    cpf: str = ""
    observacoes: str = ""


class ItemCarrinhoIn(BaseModel):
    id: int
    qtd: int = Field(gt=0)
    unit: Optional[float] = None  # Se None, usa o preço padrão do produto


class VendaPDVIn(BaseModel):
    itens: List[ItemCarrinhoIn]
    pagamentos: Dict[str, float]


class AparelhoTrocaIn(BaseModel):
    nome: str
    valor: float = Field(gt=0)


class VendaTelefoneIn(BaseModel):
    cliente_id: int
    itens: List[ItemCarrinhoIn]
    pagamentos: Dict[str, float] = {}
    aparelho_troca: Optional[AparelhoTrocaIn] = None
    observacao_nota: str = ""


class CaixaAbrirIn(BaseModel):
    valor_abertura: float = Field(ge=0)


class CaixaFecharIn(BaseModel):
    valor_fechamento: float = Field(ge=0)
    observacao: str = ""


class MovimentacaoCaixaIn(BaseModel):
    tipo: str  # "SUPRIMENTO" ou "SANGRIA"
    descricao: str
    valor: float = Field(gt=0)


class DespesaIn(BaseModel):
    categoria: str
    descricao: str
    valor: float = Field(gt=0)
    data: Optional[str] = None  # Formato "DD/MM/AAAA"


# ==============================================================================
# FUNÇÃO AUXILIAR PARA MONTAR ITENS DO CARRINHO COM VALIDAÇÃO DE ESTOQUE
# ==============================================================================
def _preparar_itens_carrinho(itens_in: List[ItemCarrinhoIn]):
    if not itens_in:
        raise HTTPException(status_code=400, detail="O carrinho está vazio.")

    acumulado_qtd = {}
    for item in itens_in:
        acumulado_qtd[item.id] = acumulado_qtd.get(item.id, 0) + item.qtd

    itens_prontos = []
    total_venda = 0.0

    for item in itens_in:
        prod = db.obter_produto(item.id)
        if not prod:
            raise HTTPException(status_code=404, detail=f"Produto ID {item.id} não encontrado.")

        prod_id, nome, custo, preco_padrao, estoque = prod
        if acumulado_qtd[prod_id] > estoque:
            raise HTTPException(
                status_code=400,
                detail=f"Estoque insuficiente para '{nome}' (disponível: {estoque} un.).",
            )

        preco_unit = round(item.unit if item.unit is not None else preco_padrao, 2)
        subtotal = round(preco_unit * item.qtd, 2)
        lucro = round(subtotal - (custo * item.qtd), 2)
        total_venda = round(total_venda + subtotal, 2)

        itens_prontos.append({
            "id": prod_id,
            "nome": nome,
            "qtd": item.qtd,
            "custo": custo,
            "unit": preco_unit,
            "subtotal": subtotal,
            "lucro": lucro,
        })

    return itens_prontos, total_venda


# ==============================================================================
# 1. PRODUTOS E ESTOQUE
# ==============================================================================
@app.get("/api/produtos")
def listar_produtos(q: str = Query(default=""), apenas_em_estoque: bool = False):
    produtos = db.listar_produtos(q.strip())
    if apenas_em_estoque:
        produtos = [p for p in produtos if p[4] > 0]
    produtos.sort(key=lambda p: (p[4] <= 0, p[1].lower()))
    return [
        {
            "id": p[0],
            "nome": p[1],
            "preco_custo": p[2],
            "preco_venda": p[3],
            "estoque": p[4],
            "lucro_unit": round(p[3] - p[2], 2),
            "margem": round(((p[3] - p[2]) / p[2]) * 100, 1) if p[2] > 0 else 0.0,
        }
        for p in produtos
    ]


@app.post("/api/produtos")
def criar_produto(prod: ProdutoIn):
    if not prod.nome.strip():
        raise HTTPException(status_code=400, detail="Informe o nome do produto.")
    novo_id = db.inserir_produto(prod.nome.strip(), prod.preco_custo, prod.preco_venda, prod.estoque)
    return {"status": "ok", "id": novo_id}


@app.put("/api/produtos/{prod_id}")
def editar_produto(prod_id: int, prod: ProdutoIn):
    if not db.obter_produto(prod_id):
        raise HTTPException(status_code=404, detail="Produto não encontrado.")
    db.atualizar_produto(prod_id, prod.nome.strip(), prod.preco_custo, prod.preco_venda, prod.estoque)
    return {"status": "ok"}


@app.delete("/api/produtos/{prod_id}")
def deletar_produto(prod_id: int):
    db.excluir_produto(prod_id)
    return {"status": "ok"}


# ==============================================================================
# 2. CLIENTES
# ==============================================================================
@app.get("/api/clientes")
def listar_clientes(q: str = Query(default="")):
    clientes = db.listar_clientes(q.strip())
    return [
        {
            "id": c[0],
            "nome": c[1],
            "telefone": c[2],
            "cpf": c[3],
            "observacoes": c[4],
            "data_cadastro": c[5],
        }
        for c in clientes
    ]


@app.get("/api/clientes/{cliente_id}/compras")
def compras_cliente(cliente_id: int):
    compras = db.listar_compras_cliente(cliente_id)
    return [
        {
            "id": v[0],
            "data": v[1],
            "produto": v[2],
            "qtd": v[3],
            "total": v[4],
            "pagamento": v[5],
            "troca": v[6],
        }
        for v in compras
    ]


@app.post("/api/clientes")
def criar_cliente(cli: ClienteIn):
    if not cli.nome.strip():
        raise HTTPException(status_code=400, detail="Informe o nome do cliente.")
    novo_id = db.inserir_cliente(cli.nome.strip(), cli.telefone.strip(), cli.cpf.strip(), cli.observacoes.strip())
    return {"status": "ok", "id": novo_id}


@app.put("/api/clientes/{cliente_id}")
def editar_cliente(cliente_id: int, cli: ClienteIn):
    if not db.obter_cliente(cliente_id):
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")
    db.atualizar_cliente(cliente_id, cli.nome.strip(), cli.telefone.strip(), cli.cpf.strip(), cli.observacoes.strip())
    return {"status": "ok"}


@app.delete("/api/clientes/{cliente_id}")
def deletar_cliente(cliente_id: int):
    db.excluir_cliente(cliente_id)
    return {"status": "ok"}


# ==============================================================================
# 3. PDV GERAL E VENDA DE TELEFONES (+ PDF DA NOTA)
# ==============================================================================
@app.post("/api/pdv/vender")
def finalizar_venda_pdv(venda: VendaPDVIn):
    itens_prontos, total_venda = _preparar_itens_carrinho(venda.itens)
    pgtos_ativos = {k: round(v, 2) for k, v in venda.pagamentos.items() if v > 0}
    if not pgtos_ativos:
        raise HTTPException(status_code=400, detail="Informe pelo menos uma forma de pagamento.")

    soma_pgto = round(sum(pgtos_ativos.values()), 2)
    if soma_pgto != total_venda:
        raise HTTPException(
            status_code=400,
            detail=f"Soma dos pagamentos (R$ {soma_pgto:.2f}) difere do total (R$ {total_venda:.2f}).",
        )

    grupo_id = db.registrar_venda(itens_prontos, pgtos_ativos)
    return {"status": "ok", "grupo_id": grupo_id, "total": total_venda}


@app.post("/api/telefones/vender")
def finalizar_venda_telefone(venda: VendaTelefoneIn):
    cli = db.obter_cliente(venda.cliente_id)
    if not cli:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")

    itens_prontos, total_venda = _preparar_itens_carrinho(venda.itens)
    pgtos_ativos = {k: round(v, 2) for k, v in venda.pagamentos.items() if v > 0}

    troca_dict = None
    val_troca = 0.0
    if venda.aparelho_troca:
        troca_dict = {"nome": venda.aparelho_troca.nome.strip(), "valor": round(venda.aparelho_troca.valor, 2)}
        val_troca = troca_dict["valor"]

    soma_total = round(val_troca + sum(pgtos_ativos.values()), 2)
    if soma_total != total_venda:
        raise HTTPException(
            status_code=400,
            detail=f"Soma da troca + pagamentos (R$ {soma_total:.2f}) difere do total (R$ {total_venda:.2f}).",
        )

    venda_id = db.registrar_venda_telefone(
        itens_carrinho=itens_prontos,
        pagamentos=pgtos_ativos,
        cliente_id=cli[0],
        cliente_nome=cli[1],
        aparelho_troca=troca_dict,
        observacao_nota=venda.observacao_nota,
    )
    return {"status": "ok", "venda_id": venda_id, "total": total_venda}


@app.get("/api/telefones/vendas")
def listar_vendas_telefones(q: str = Query(default="")):
    vendas = db.listar_vendas_telefone(q)
    return [
        {
            "id": v[0],
            "data": v[1],
            "cliente": v[2],
            "cpf": v[3],
            "telefone": v[4],
            "produto": v[5],
            "qtd": v[6],
            "total": v[7],
            "pagamento": v[8],
            "troca": v[9],
            "observacao_nota": v[10],
        }
        for v in vendas
    ]


@app.get("/api/telefones/nota/{venda_id}/pdf")
def baixar_pdf_nota(venda_id: int):
    dados = db.obter_dados_nota_telefone(venda_id)
    if not dados:
        raise HTTPException(status_code=404, detail="Venda não encontrada para geração de nota.")
    caminho_pdf = gerar_pdf_nota_telefone(dados)
    return FileResponse(
        path=caminho_pdf,
        media_type="application/pdf",
        filename=os.path.basename(caminho_pdf),
    )


# ==============================================================================
# 4. CAIXA DIÁRIO, SUPRIMENTOS E SANGRIAS
# ==============================================================================
@app.get("/api/caixa/hoje")
def status_caixa_hoje():
    caixa = db.obter_caixa_hoje()
    ultimo_val, ultima_data = db.obter_ultimo_fechamento()
    mov = db.obter_movimento_hoje()

    abertura = float(caixa[2]) if caixa else 0.0
    saldo_esperado = round(abertura + mov["dinheiro"] + mov["suprimentos"] - mov["sangrias"], 2)

    return {
        "caixa": {
            "id": caixa[0],
            "data_dia": caixa[1],
            "valor_abertura": caixa[2],
            "valor_fechamento": caixa[3],
            "status": caixa[4],
            "observacao": caixa[5],
        } if caixa else None,
        "ultimo_fechamento": {"valor": ultimo_val, "data": ultima_data},
        "movimento_hoje": mov,
        "saldo_gaveta_esperado": saldo_esperado,
    }


@app.post("/api/caixa/abrir")
def abrir_caixa(dados: CaixaAbrirIn):
    db.abrir_caixa_hoje(round(dados.valor_abertura, 2))
    return {"status": "ok"}


@app.post("/api/caixa/fechar")
def fechar_caixa(dados: CaixaFecharIn):
    if not db.obter_caixa_hoje():
        raise HTTPException(status_code=400, detail="Abra o caixa do dia primeiro.")
    db.fechar_caixa_hoje(round(dados.valor_fechamento, 2), dados.observacao.strip())
    return {"status": "ok"}


@app.get("/api/caixa/movimentacoes")
def listar_movs(mes: Optional[str] = Query(default=None)):
    movs = db.listar_movimentacoes_caixa(mes)
    return [
        {"id": m[0], "data": m[1], "tipo": m[2], "descricao": m[3], "valor": m[4]}
        for m in movs
    ]


@app.post("/api/caixa/movimentacoes")
def criar_movimentacao(mov: MovimentacaoCaixaIn):
    tipo = mov.tipo.strip().upper()
    if tipo not in ("SUPRIMENTO", "SANGRIA"):
        raise HTTPException(status_code=400, detail="Tipo deve ser SUPRIMENTO ou SANGRIA.")
    db.registrar_movimentacao_caixa(tipo, mov.descricao.strip(), round(mov.valor, 2))
    return {"status": "ok"}


@app.delete("/api/caixa/movimentacoes/{mov_id}")
def deletar_movimentacao(mov_id: int):
    db.excluir_movimentacao_caixa(mov_id)
    return {"status": "ok"}


# ==============================================================================
# 5. DESPESAS, HISTÓRICO DE VENDAS, ESTORNO E RESUMO MENSAL
# ==============================================================================
@app.get("/api/despesas")
def listar_despesas(mes: Optional[str] = Query(default=None)):
    desps = db.listar_despesas(mes)
    return [
        {"id": d[0], "data": d[1], "categoria": d[2], "descricao": d[3], "valor": d[4]}
        for d in desps
    ]


@app.post("/api/despesas")
def criar_despesa(desp: DespesaIn):
    data_iso = None
    if desp.data:
        try:
            dt = datetime.strptime(desp.data.strip(), "%d/%m/%Y")
            data_iso = f"{dt.strftime('%Y-%m-%d')} {datetime.now().strftime('%H:%M:%S')}"
        except ValueError:
            raise HTTPException(status_code=400, detail="Data deve estar no formato DD/MM/AAAA.")
    desp_id = db.registrar_despesa(desp.categoria, desp.descricao, desp.valor, data_iso)
    return {"status": "ok", "id": desp_id}


@app.delete("/api/despesas/{desp_id}")
def deletar_despesa(desp_id: int):
    db.excluir_despesa(desp_id)
    return {"status": "ok"}


@app.get("/api/resumo")
def resumo_geral(mes: Optional[str] = Query(default=None)):
    mes_alvo = mes or datetime.now().strftime("%m/%Y")
    meses = db.listar_meses_disponiveis()
    hoje = db.obter_movimento_hoje()
    resumo_mes = db.obter_resumo_mensal(mes_alvo)
    custo_est, qtd_est = db.obter_resumo_estoque()
    return {
        "mes_selecionado": mes_alvo,
        "meses_disponiveis": meses + ["Todos"],
        "hoje": hoje,
        "mes": resumo_mes,
        "estoque": {"custo": custo_est, "unidades": qtd_est},
    }


@app.get("/api/vendas")
def listar_vendas(mes: Optional[str] = Query(default=None)):
    vendas = db.listar_vendas(mes)
    return [
        {
            "id": v[0],
            "data": v[1],
            "produto": v[2],
            "qtd": v[3],
            "custo": v[4],
            "total": v[5],
            "lucro": v[6],
            "pagamento": v[7],
            "cliente": v[8],
        }
        for v in vendas
    ]


@app.get("/api/vendas/{venda_id}/detalhes-cancelamento")
def detalhes_cancelamento(venda_id: int):
    det = db.obter_detalhes_cancelamento(venda_id)
    if not det:
        raise HTTPException(status_code=404, detail="Venda não encontrada.")
    return det


@app.delete("/api/vendas/{venda_id}")
def estornar_venda(venda_id: int):
    db.cancelar_venda(venda_id)
    return {"status": "ok"}


def obter_ip_local():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
pasta_web = os.path.join(base_dir, "mobile", "dist")
if not os.path.isdir(pasta_web):
    pasta_web = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mobile", "dist")
if os.path.isdir(pasta_web):
    app.mount("/", StaticFiles(directory=pasta_web, html=True), name="pwa")

if __name__ == "__main__":
    db.inicializar_banco()
    ip_local = obter_ip_local()
    print("\nAPI Oliz Imports (FastAPI) ativa!")
    print(f"Endereço para colocar no APK: http://{ip_local}:8000")
    print(f"Documentação / Testes (Swagger): http://{ip_local}:8000/docs\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)