import React, { useEffect, useState } from "react";
import {
  Alert,
  Linking,
  Modal,
  Platform,
  SafeAreaView,
  ScrollView,
  Share,
  StatusBar,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";
import AsyncStorage from "@react-native-async-storage/async-storage";

const IP_PADRAO = "http://192.168.3.8:8000";
const FORMAS_BASE = ["Dinheiro", "Pix", "Cartão de Débito", "Cartão de Crédito"];
const FORMAS_SELECAO = ["Pix", "Dinheiro", "Cartão de Débito", "Cartão de Crédito", "Pagamento Misto"];
const MISTO_VAZIO = {
  Dinheiro: "",
  Pix: "",
  "Cartão de Débito": "",
  "Cartão de Crédito": "",
};
const CATEGORIAS_DESP = [
  "Fixa / Estrutura (Aluguel, Luz, Net)",
  "Frete / Embalagem / Insumos",
  "Marketing / Tráfego Pago",
  "Taxas / Sistemas / Serviços",
  "Outros",
];
const OPS_ITEM = [
  "Preço Unit. (R$)",
  "Desc. (%)",
  "Desc. (R$)",
  "Acrésc. (%)",
  "Acrésc. (R$)",
];
const OPS_TOTAL = [
  "Valor Final (R$)",
  "Desc. (%)",
  "Desc. (R$)",
  "Acrésc. (%)",
  "Acrésc. (R$)",
];

const brl = (v) =>
  `R$ ${Number(v || 0)
    .toFixed(2)
    .replace(".", ",")}`;

const calcularTotalLista = (lista) =>
  Number(
    lista
      .reduce((s, i) => s + Number((Number(i.unit) * Number(i.qtd)).toFixed(2)), 0)
      .toFixed(2)
  );

function avaliarMisto(campos, alvo) {
  const dados = {};
  for (const forma of FORMAS_BASE) {
    const txt = (campos[forma] || "").trim().replace(",", ".");
    const val = txt ? parseFloat(txt) : 0;
    if (isNaN(val) || val < 0) {
      return {
        valido: false,
        soma: 0,
        diferenca: -alvo,
        troco: 0,
        textoStatus: "Digite apenas valores numéricos válidos.",
        corStatus: "#f87171",
        pagamentosFinais: {},
      };
    }
    dados[forma] = Number(val.toFixed(2));
  }

  const soma = Number(
    Object.values(dados)
      .reduce((a, b) => a + b, 0)
      .toFixed(2)
  );
  const diferenca = Number((soma - alvo).toFixed(2));

  if (diferenca < 0) {
    return {
      valido: false,
      soma,
      diferenca,
      troco: 0,
      textoStatus: `Soma: ${brl(soma)}  |  Falta: ${brl(Math.abs(diferenca))}`,
      corStatus: "#f87171",
      pagamentosFinais: {},
    };
  }

  if (diferenca === 0) {
    const finais = Object.fromEntries(Object.entries(dados).filter(([, v]) => v > 0));
    return {
      valido: Object.keys(finais).length > 0 || alvo === 0,
      soma,
      diferenca: 0,
      troco: 0,
      textoStatus: `Soma: ${brl(soma)}  |  Valor exato fechado!`,
      corStatus: "#4ade80",
      pagamentosFinais: finais,
    };
  }

  if (dados.Dinheiro >= diferenca) {
    const ajustado = { ...dados, Dinheiro: Number((dados.Dinheiro - diferenca).toFixed(2)) };
    const finais = Object.fromEntries(Object.entries(ajustado).filter(([, v]) => v > 0));
    return {
      valido: true,
      soma,
      diferenca,
      troco: diferenca,
      textoStatus: `Soma: ${brl(soma)}  |  Troco (Dinheiro): ${brl(diferenca)}`,
      corStatus: "#60a5fa",
      pagamentosFinais: finais,
    };
  }

  return {
    valido: false,
    soma,
    diferenca,
    troco: 0,
    textoStatus: `Excesso de ${brl(diferenca)} sem dinheiro suficiente para troco.`,
    corStatus: "#f87171",
    pagamentosFinais: {},
  };
}

export default function App() {
  const [apiUrl, setApiUrl] = useState(IP_PADRAO);
  const [modalIp, setModalIp] = useState(false);
  const [ipInput, setIpInput] = useState(IP_PADRAO);
  const [aba, setAba] = useState("resumo");

  // Dados gerais
  const [resumo, setResumo] = useState(null);
  const [caixaHoje, setCaixaHoje] = useState(null);
  const [produtos, setProdutos] = useState([]);
  const [clientes, setClientes] = useState([]);
  const [vendas, setVendas] = useState([]);
  const [despesas, setDespesas] = useState([]);
  const [vendasTel, setVendasTel] = useState([]);

  // Filtros
  const [buscaProd, setBuscaProd] = useState("");
  const [buscaCli, setBuscaCli] = useState("");
  const [buscaPdv, setBuscaPdv] = useState("");
  const [buscaTelCli, setBuscaTelCli] = useState("");
  const [buscaTelProd, setBuscaTelProd] = useState("");

  // PDV
  const [carrinho, setCarrinho] = useState([]);
  const [pgtoPdv, setPgtoPdv] = useState("Pix");
  const [recebidoPdv, setRecebidoPdv] = useState("");
  const [mistoPdv, setMistoPdv] = useState({ ...MISTO_VAZIO });

  // Telefones (carrinho de múltiplos itens + troca + pagamento misto)
  const [telCliente, setTelCliente] = useState(null);
  const [carrinhoTel, setCarrinhoTel] = useState([]);
  const [telPgto, setTelPgto] = useState("Pix");
  const [recebidoTel, setRecebidoTel] = useState("");
  const [mistoTel, setMistoTel] = useState({ ...MISTO_VAZIO });
  const [telTrocaNome, setTelTrocaNome] = useState("");
  const [telTrocaValor, setTelTrocaValor] = useState("");
  const [telObs, setTelObs] = useState("IMEI 1: \nGarantia: 90 dias");

  // Modais de Ajuste (Item e Total — compartilhados entre PDV e Telefones)
  const [modalAjusteItem, setModalAjusteItem] = useState({ aberto: false, origem: "pdv", index: -1 });
  const [opItem, setOpItem] = useState(OPS_ITEM[0]);
  const [valAjusteItem, setValAjusteItem] = useState("");

  const [modalAjusteTotal, setModalAjusteTotal] = useState({ aberto: false, origem: "pdv" });
  const [opTotal, setOpTotal] = useState(OPS_TOTAL[0]);
  const [valAjusteTotal, setValAjusteTotal] = useState("");

  // Modais (Despesa / Movimentação / Fechamento)
  const [modalDesp, setModalDesp] = useState(false);
  const [despCat, setDespCat] = useState(CATEGORIAS_DESP[0]);
  const [despDesc, setDespDesc] = useState("");
  const [despValor, setDespValor] = useState("");

  const [modalMov, setModalMov] = useState(false);
  const [movTipo, setMovTipo] = useState("SUPRIMENTO");
  const [movDesc, setMovDesc] = useState("");
  const [movValor, setMovValor] = useState("");

  const [modalFechar, setModalFechar] = useState(false);
  const [fecharValor, setFecharValor] = useState("");
  const [fecharObs, setFecharObs] = useState("");

  // Formulários Produto / Cliente
  const [novoProdNome, setNovoProdNome] = useState("");
  const [novoProdCusto, setNovoProdCusto] = useState("");
  const [novoProdMargem, setNovoProdMargem] = useState("");
  const [novoProdVenda, setNovoProdVenda] = useState("");
  const [novoProdEst, setNovoProdEst] = useState("");

  const [novoCliNome, setNovoCliNome] = useState("");
  const [novoCliTel, setNovoCliTel] = useState("");
  const [novoCliCpf, setNovoCliCpf] = useState("");
  const [novoCliObs, setNovoCliObs] = useState("");

  useEffect(() => {
    AsyncStorage.getItem("@oliz_api_url").then((salvo) => {
      const url = salvo || IP_PADRAO;
      setApiUrl(url);
      setIpInput(url);
      carregarTudo(url);
    });
  }, []);

  async function req(caminho, opcoes = {}, urlBase = apiUrl) {
    const resp = await fetch(`${urlBase}${caminho}`, {
      headers: { "Content-Type": "application/json" },
      ...opcoes,
    });
    const data = await resp.json().catch(() => ({}));
    if (!resp.ok) throw new Error(data.detail || "Erro na comunicação com o servidor.");
    return data;
  }

  async function carregarTudo(urlBase = apiUrl) {
    try {
      const [res, cx, prods, clis, vds, dsps, vTel] = await Promise.all([
        req("/api/resumo", {}, urlBase),
        req("/api/caixa/hoje", {}, urlBase),
        req("/api/produtos", {}, urlBase),
        req("/api/clientes", {}, urlBase),
        req("/api/vendas", {}, urlBase),
        req("/api/despesas", {}, urlBase),
        req("/api/telefones/vendas", {}, urlBase),
      ]);
      setResumo(res);
      setCaixaHoje(cx);
      setProdutos(prods);
      setClientes(clis);
      setVendas(vds);
      setDespesas(dsps);
      setVendasTel(vTel);
    } catch (e) {
      Alert.alert(
        "Sem conexão com o PC",
        `Verifique se o sistema está aberto no PC.\n\nEndereço atual: ${urlBase}`
      );
    }
  }

  async function salvarIp() {
    const limpo = ipInput.trim().replace(/\/$/, "");
    await AsyncStorage.setItem("@oliz_api_url", limpo);
    setApiUrl(limpo);
    setModalIp(false);
    carregarTudo(limpo);
  }

  // --- AÇÕES CAIXA, FECHAMENTO, RESUMOS E DESPESAS ---
  async function abrirCaixaRapido() {
    const sugerido =
      caixaHoje?.caixa?.valor_abertura ?? caixaHoje?.ultimo_fechamento?.valor ?? 0;
    try {
      await req("/api/caixa/abrir", {
        method: "POST",
        body: JSON.stringify({ valor_abertura: Number(sugerido) }),
      });
      Alert.alert("Caixa Aberto", `Caixa aberto com ${brl(sugerido)}.`);
      carregarTudo();
    } catch (e) {
      Alert.alert("Erro", e.message);
    }
  }

  function abrirModalFechamento() {
    if (!caixaHoje?.caixa) return Alert.alert("Aviso", "Abra o caixa do dia primeiro.");
    const valorInicial =
      caixaHoje.caixa.valor_fechamento !== null && caixaHoje.caixa.valor_fechamento !== undefined
        ? caixaHoje.caixa.valor_fechamento
        : caixaHoje.saldo_gaveta_esperado;
    setFecharValor(Number(valorInicial || 0).toFixed(2));
    setFecharObs(caixaHoje.caixa.observacao || "");
    setModalFechar(true);
  }

  async function confirmarFechamentoCaixa() {
    const val = parseFloat((fecharValor || "").replace(",", "."));
    if (isNaN(val) || val < 0) return Alert.alert("Erro", "Informe um valor válido para o fechamento.");
    try {
      await req("/api/caixa/fechar", {
        method: "POST",
        body: JSON.stringify({ valor_fechamento: val, observacao: fecharObs.trim() }),
      });
      setModalFechar(false);
      carregarTudo();
      Alert.alert("Caixa Fechado", `Fechamento registrado com ${brl(val)}.`);
    } catch (e) {
      Alert.alert("Erro", e.message);
    }
  }

  async function compartilharResumoDia() {
    if (!caixaHoje?.caixa) return;
    const cx = caixaHoje.caixa;
    const mov = caixaHoje.movimento_hoje || {};
    const esperado = Number(caixaHoje.saldo_gaveta_esperado || 0);
    const valFinal = parseFloat((fecharValor || "").replace(",", "."));
    const contado = isNaN(valFinal) ? esperado : valFinal;
    const dif = contado - esperado;

    const linhas = [
      `*FECHAMENTO DE CAIXA - ${cx.data_dia}*`,
      `Abertura: ${brl(cx.valor_abertura)}`,
      `(+) Vendas Dinheiro: ${brl(mov.dinheiro)}`,
      `(+) Suprimentos: ${brl(mov.suprimentos)}`,
      `(-) Sangrias: ${brl(mov.sangrias)}`,
      `Saldo Esperado: ${brl(esperado)}`,
      `Dinheiro em Caixa (Fechamento): ${brl(contado)}`,
      `Diferença: ${dif >= 0 ? "+" : "-"}${brl(Math.abs(dif))}`,
      "---",
      `Pix: ${brl(mov.pix)}`,
      `Cartão Débito: ${brl(mov.debito)}`,
      `Cartão Crédito: ${brl(mov.credito)}`,
      "---",
      `Faturamento Dia: ${brl(mov.faturamento_dia)}`,
      `Custo Itens Dia: ${brl(mov.custo_dia)}`,
      `Lucro Líquido Dia: ${brl(mov.lucro_dia)}`,
    ];
    if (fecharObs.trim()) linhas.push(`Obs: ${fecharObs.trim()}`);

    await Share.share({ message: linhas.join("\n") });
  }

  async function compartilharResumoMensal() {
    if (!resumo?.mes) return;
    const m = resumo.mes;
    const periodo = resumo.mes_selecionado || "ATUAL";
    const linhas = [
      `*RESUMO FINANCEIRO - ${periodo.toUpperCase()}*`,
      `Faturamento Bruto: ${brl(m.faturamento)}`,
      `(-) Custo dos Produtos: ${brl(m.custo_produtos)}`,
      `(=) Lucro das Vendas: ${brl(m.lucro_vendas)}`,
      `(-) Despesas da Loja: ${brl(m.despesas)}`,
      "---",
      `*LUCRO LÍQUIDO REAL: ${brl(m.lucro_liquido_real)}*`,
    ];
    await Share.share({ message: linhas.join("\n") });
  }

  async function salvarMovimentacao() {
    const val = parseFloat(movValor.replace(",", "."));
    if (!movDesc.trim() || isNaN(val) || val <= 0) return Alert.alert("Aviso", "Preencha descrição e valor.");
    try {
      await req("/api/caixa/movimentacoes", {
        method: "POST",
        body: JSON.stringify({ tipo: movTipo, descricao: movDesc, valor: val }),
      });
      setMovDesc("");
      setMovValor("");
      setModalMov(false);
      carregarTudo();
    } catch (e) {
      Alert.alert("Erro", e.message);
    }
  }

  async function salvarDespesa() {
    const val = parseFloat(despValor.replace(",", "."));
    if (!despDesc.trim() || isNaN(val) || val <= 0) return Alert.alert("Aviso", "Preencha descrição e valor.");
    try {
      await req("/api/despesas", {
        method: "POST",
        body: JSON.stringify({ categoria: despCat, descricao: despDesc, valor: val }),
      });
      setDespDesc("");
      setDespValor("");
      setModalDesp(false);
      carregarTudo();
    } catch (e) {
      Alert.alert("Erro", e.message);
    }
  }

  function excluirDespesa(id) {
    Alert.alert("Excluir Despesa", "Confirmar exclusão?", [
      { text: "Cancelar", style: "cancel" },
      {
        text: "Excluir",
        style: "destructive",
        onPress: async () => {
          await req(`/api/despesas/${id}`, { method: "DELETE" });
          carregarTudo();
        },
      },
    ]);
  }

  function estornarVenda(id) {
    Alert.alert("Estornar Venda", "Isso devolverá os itens ao estoque. Confirmar?", [
      { text: "Cancelar", style: "cancel" },
      {
        text: "Estornar",
        style: "destructive",
        onPress: async () => {
          await req(`/api/vendas/${id}`, { method: "DELETE" });
          carregarTudo();
        },
      },
    ]);
  }

  // --- FILTROS INTELIGENTES (PDV E TELEFONES) ---
  const produtosEmEstoque = produtos.filter((p) => p.estoque > 0);

  const contagemVendas = {};
  vendas.forEach((v) => {
    contagemVendas[v.produto] = (contagemVendas[v.produto] || 0) + Number(v.qtd || 1);
  });

  const listaPdv = buscaPdv.trim()
    ? produtosEmEstoque
        .filter(
          (p) =>
            p.nome.toLowerCase().includes(buscaPdv.toLowerCase()) ||
            String(p.id).includes(buscaPdv.trim())
        )
        .sort((a, b) => a.nome.localeCompare(b.nome))
    : [...produtosEmEstoque]
        .sort(
          (a, b) =>
            (contagemVendas[b.nome] || 0) - (contagemVendas[a.nome] || 0) ||
            a.nome.localeCompare(b.nome)
        )
        .slice(0, 3);

  const clientesTelFiltrados = buscaTelCli.trim()
    ? clientes
        .filter(
          (c) =>
            c.nome.toLowerCase().includes(buscaTelCli.toLowerCase()) ||
            (c.cpf || "").includes(buscaTelCli.trim()) ||
            (c.telefone || "").includes(buscaTelCli.trim())
        )
        .sort((a, b) => a.nome.localeCompare(b.nome))
    : [];

  const produtosTelFiltrados = buscaTelProd.trim()
    ? produtosEmEstoque
        .filter(
          (p) =>
            p.nome.toLowerCase().includes(buscaTelProd.toLowerCase()) ||
            String(p.id).includes(buscaTelProd.trim())
        )
        .sort((a, b) => a.nome.localeCompare(b.nome))
    : [];

  // --- FUNÇÕES DE CARRINHO (PDV E TELEFONES) ---
  function adicionarItemNaLista(setter, p) {
    setter((prev) => {
      const idx = prev.findIndex((i) => i.id === p.id);
      if (idx >= 0) {
        if (prev[idx].qtd + 1 > p.estoque) {
          Alert.alert("Estoque", `Máximo disponível: ${p.estoque} un.`);
          return prev;
        }
        const copia = [...prev];
        copia[idx] = { ...copia[idx], qtd: copia[idx].qtd + 1 };
        return copia;
      }
      return [...prev, { id: p.id, nome: p.nome, unit: Number(p.preco_venda), qtd: 1, estoque: p.estoque }];
    });
  }

  // --- AJUSTE POR ITEM E NO TOTAL (PDV E TELEFONES) ---
  function abrirModalItem(origem, index) {
    const lista = origem === "pdv" ? carrinho : carrinhoTel;
    const item = lista[index];
    if (!item) return;
    setOpItem(OPS_ITEM[0]);
    setValAjusteItem(Number(item.unit).toFixed(2));
    setModalAjusteItem({ aberto: true, origem, index });
  }

  function aplicarAjusteItem(forcarBrinde = false) {
    const { origem, index } = modalAjusteItem;
    const lista = origem === "pdv" ? carrinho : carrinhoTel;
    const setter = origem === "pdv" ? setCarrinho : setCarrinhoTel;
    const item = lista[index];
    if (!item) return;

    let novoUnit = item.unit;

    if (forcarBrinde) {
      novoUnit = 0;
    } else {
      const val = parseFloat((valAjusteItem || "").replace(",", "."));
      if (isNaN(val) || val < 0) return Alert.alert("Erro", "Digite um valor numérico válido.");

      const subtotalAtual = Number((item.unit * item.qtd).toFixed(2));
      let novoSubtotal = subtotalAtual;

      if (opItem === "Preço Unit. (R$)") {
        novoUnit = val;
      } else if (opItem === "Desc. (%)") {
        novoSubtotal = subtotalAtual * (1 - val / 100);
        novoUnit = novoSubtotal / item.qtd;
      } else if (opItem === "Desc. (R$)") {
        novoSubtotal = subtotalAtual - val;
        novoUnit = novoSubtotal / item.qtd;
      } else if (opItem === "Acrésc. (%)") {
        novoSubtotal = subtotalAtual * (1 + val / 100);
        novoUnit = novoSubtotal / item.qtd;
      } else if (opItem === "Acrésc. (R$)") {
        novoSubtotal = subtotalAtual + val;
        novoUnit = novoSubtotal / item.qtd;
      }
    }

    if (novoUnit < 0) return Alert.alert("Erro", "O valor do item não pode ficar negativo.");

    const copia = [...lista];
    copia[index] = { ...copia[index], unit: Number(novoUnit.toFixed(2)) };
    setter(copia);
    setModalAjusteItem({ aberto: false, origem: "pdv", index: -1 });
  }

  function abrirModalTotal(origem) {
    const lista = origem === "pdv" ? carrinho : carrinhoTel;
    const total = calcularTotalLista(lista);
    if (!lista.length || total <= 0) {
      return Alert.alert("Aviso", "Adicione itens com valor ao carrinho antes de ajustar o total.");
    }
    setOpTotal(OPS_TOTAL[0]);
    setValAjusteTotal(total.toFixed(2));
    setModalAjusteTotal({ aberto: true, origem });
  }

  function aplicarAjusteTotal() {
    const { origem } = modalAjusteTotal;
    const lista = origem === "pdv" ? carrinho : carrinhoTel;
    const setter = origem === "pdv" ? setCarrinho : setCarrinhoTel;
    const totalAntigo = calcularTotalLista(lista);

    const val = parseFloat((valAjusteTotal || "").replace(",", "."));
    if (isNaN(val) || val < 0) return Alert.alert("Erro", "Digite um valor numérico válido.");

    let novoTotal = totalAntigo;
    if (opTotal === "Valor Final (R$)") {
      novoTotal = val;
    } else if (opTotal === "Desc. (%)") {
      novoTotal = totalAntigo * (1 - val / 100);
    } else if (opTotal === "Desc. (R$)") {
      novoTotal = totalAntigo - val;
    } else if (opTotal === "Acrésc. (%)") {
      novoTotal = totalAntigo * (1 + val / 100);
    } else if (opTotal === "Acrésc. (R$)") {
      novoTotal = totalAntigo + val;
    }

    novoTotal = Number(novoTotal.toFixed(2));
    if (novoTotal < 0) return Alert.alert("Erro", "O total da venda não pode ficar negativo.");

    const fator = totalAntigo > 0 ? novoTotal / totalAntigo : 0;
    let acumulado = 0;

    const novaLista = lista.map((item, idx) => {
      const subAntigo = Number((item.unit * item.qtd).toFixed(2));
      if (idx < lista.length - 1) {
        const novoUnit = Number(((subAntigo * fator) / item.qtd).toFixed(2));
        acumulado = Number((acumulado + novoUnit * item.qtd).toFixed(2));
        return { ...item, unit: novoUnit };
      }
      const restante = Math.max(0, Number((novoTotal - acumulado).toFixed(2)));
      const novoUnit = Number((restante / item.qtd).toFixed(2));
      return { ...item, unit: novoUnit };
    });

    setter(novaLista);
    setModalAjusteTotal({ aberto: false, origem: "pdv" });
  }

  // --- AÇÕES PDV ---
  const totalCarrinho = calcularTotalLista(carrinho);
  const valRecebidoPdv = parseFloat((recebidoPdv || "").replace(",", "."));
  const trocoPdv = !isNaN(valRecebidoPdv) ? valRecebidoPdv - totalCarrinho : null;
  const statusMistoPdv = avaliarMisto(mistoPdv, totalCarrinho);

  async function finalizarPdv() {
    if (!carrinho.length) return Alert.alert("Aviso", "Carrinho vazio.");

    let pagamentosParaEnviar = {};
    if (pgtoPdv === "Pagamento Misto") {
      if (!statusMistoPdv.valido) {
        return Alert.alert("Pagamento Incompleto", statusMistoPdv.textoStatus);
      }
      pagamentosParaEnviar = statusMistoPdv.pagamentosFinais;
    } else if (pgtoPdv === "Dinheiro") {
      if (isNaN(valRecebidoPdv)) return Alert.alert("Aviso", "Informe o valor recebido em dinheiro.");
      if (valRecebidoPdv < totalCarrinho) {
        return Alert.alert("Valor Insuficiente", `Faltam ${brl(totalCarrinho - valRecebidoPdv)}.`);
      }
      pagamentosParaEnviar = { Dinheiro: totalCarrinho };
    } else {
      pagamentosParaEnviar = { [pgtoPdv]: totalCarrinho };
    }

    try {
      await req("/api/pdv/vender", {
        method: "POST",
        body: JSON.stringify({
          itens: carrinho.map((i) => ({ id: i.id, qtd: i.qtd, unit: i.unit })),
          pagamentos: pagamentosParaEnviar,
        }),
      });
      setCarrinho([]);
      setRecebidoPdv("");
      setMistoPdv({ ...MISTO_VAZIO });
      Alert.alert("Sucesso", `Venda de ${brl(totalCarrinho)} registrada!`);
      carregarTudo();
    } catch (e) {
      Alert.alert("Erro", e.message);
    }
  }

  // --- AÇÕES TELEFONES ---
  const totalTel = calcularTotalLista(carrinhoTel);
  const valTrocaTelNum = parseFloat((telTrocaValor || "0").replace(",", ".")) || 0;
  const restanteTel = Number((totalTel - valTrocaTelNum).toFixed(2));
  const valRecebidoTel = parseFloat((recebidoTel || "").replace(",", "."));
  const trocoTel = !isNaN(valRecebidoTel) ? valRecebidoTel - restanteTel : null;
  const statusMistoTel = avaliarMisto(mistoTel, Math.max(0, restanteTel));

  async function finalizarTelefone() {
    if (!telCliente) return Alert.alert("Aviso", "Selecione um cliente.");
    if (!carrinhoTel.length) return Alert.alert("Aviso", "Adicione pelo menos um item ao carrinho.");

    if (valTrocaTelNum > 0 && !telTrocaNome.trim()) return Alert.alert("Aviso", "Informe o nome do aparelho de entrada.");
    if (restanteTel < 0) return Alert.alert("Aviso", "Valor da troca maior que o total da venda.");

    let pagamentosParaEnviar = {};
    if (restanteTel > 0) {
      if (telPgto === "Pagamento Misto") {
        if (!statusMistoTel.valido) {
          return Alert.alert("Pagamento Incompleto", statusMistoTel.textoStatus);
        }
        pagamentosParaEnviar = statusMistoTel.pagamentosFinais;
      } else if (telPgto === "Dinheiro") {
        if (isNaN(valRecebidoTel)) return Alert.alert("Aviso", "Informe o valor recebido em dinheiro.");
        if (valRecebidoTel < restanteTel) {
          return Alert.alert("Valor Insuficiente", `Faltam ${brl(restanteTel - valRecebidoTel)}.`);
        }
        pagamentosParaEnviar = { Dinheiro: restanteTel };
      } else {
        pagamentosParaEnviar = { [telPgto]: restanteTel };
      }
    }

    try {
      const resp = await req("/api/telefones/vender", {
        method: "POST",
        body: JSON.stringify({
          cliente_id: telCliente.id,
          itens: carrinhoTel.map((i) => ({ id: i.id, qtd: i.qtd, unit: i.unit })),
          pagamentos: pagamentosParaEnviar,
          aparelho_troca: valTrocaTelNum > 0 ? { nome: telTrocaNome.trim(), valor: valTrocaTelNum } : null,
          observacao_nota: telObs,
        }),
      });

      setTelCliente(null);
      setCarrinhoTel([]);
      setTelTrocaNome("");
      setTelTrocaValor("");
      setRecebidoTel("");
      setMistoTel({ ...MISTO_VAZIO });
      setBuscaTelCli("");
      setBuscaTelProd("");
      carregarTudo();

      Alert.alert("Venda Concluída", `Venda #${resp.venda_id} salva! Deseja abrir a Nota PDF agora?`, [
        { text: "Depois", style: "cancel" },
        { text: "Abrir PDF", onPress: () => Linking.openURL(`${apiUrl}/api/telefones/nota/${resp.venda_id}/pdf`) },
      ]);
    } catch (e) {
      Alert.alert("Erro", e.message);
    }
  }

  // --- CÁLCULO AUTOMÁTICO DE MARGEM E VENDA (PRODUTOS) ---
  function aoMudarCusto(texto) {
    setNovoProdCusto(texto);
    const custo = parseFloat(texto.replace(",", "."));
    const venda = parseFloat(novoProdVenda.replace(",", "."));
    const margem = parseFloat(novoProdMargem.replace(",", "."));

    if (!isNaN(custo) && custo > 0) {
      if (novoProdVenda.trim() !== "" && !isNaN(venda)) {
        setNovoProdMargem((((venda - custo) / custo) * 100).toFixed(1));
      } else if (novoProdMargem.trim() !== "" && !isNaN(margem)) {
        setNovoProdVenda((custo * (1 + margem / 100)).toFixed(2));
      }
    }
  }

  function aoMudarMargem(texto) {
    setNovoProdMargem(texto);
    const custo = parseFloat(novoProdCusto.replace(",", "."));
    const margem = parseFloat(texto.replace(",", "."));
    if (!isNaN(custo) && !isNaN(margem)) {
      setNovoProdVenda((custo * (1 + margem / 100)).toFixed(2));
    }
  }

  function aoMudarVenda(texto) {
    setNovoProdVenda(texto);
    const custo = parseFloat(novoProdCusto.replace(",", "."));
    const venda = parseFloat(texto.replace(",", "."));
    if (!isNaN(custo) && custo > 0 && !isNaN(venda)) {
      setNovoProdMargem((((venda - custo) / custo) * 100).toFixed(1));
    }
  }

  const custoNumPreview = parseFloat(novoProdCusto.replace(",", "."));
  const vendaNumPreview = parseFloat(novoProdVenda.replace(",", "."));
  const lucroPreview =
    !isNaN(custoNumPreview) && !isNaN(vendaNumPreview) ? vendaNumPreview - custoNumPreview : 0;

  // --- AÇÕES PRODUTOS / CLIENTES ---
  async function cadastrarProduto() {
    const custo = parseFloat(novoProdCusto.replace(",", "."));
    const venda = parseFloat(novoProdVenda.replace(",", "."));
    const est = parseInt(novoProdEst, 10);
    if (!novoProdNome.trim() || isNaN(custo) || isNaN(venda) || isNaN(est)) {
      return Alert.alert("Aviso", "Preencha nome, custo, venda e estoque.");
    }
    try {
      await req("/api/produtos", {
        method: "POST",
        body: JSON.stringify({ nome: novoProdNome, preco_custo: custo, preco_venda: venda, estoque: est }),
      });
      setNovoProdNome("");
      setNovoProdCusto("");
      setNovoProdMargem("");
      setNovoProdVenda("");
      setNovoProdEst("");
      carregarTudo();
    } catch (e) {
      Alert.alert("Erro", e.message);
    }
  }

  async function reporUmEstoque(p) {
    await req(`/api/produtos/${p.id}`, {
      method: "PUT",
      body: JSON.stringify({
        nome: p.nome,
        preco_custo: p.preco_custo,
        preco_venda: p.preco_venda,
        estoque: p.estoque + 1,
      }),
    });
    carregarTudo();
  }

  async function cadastrarCliente() {
    if (!novoCliNome.trim()) return Alert.alert("Aviso", "Informe o nome do cliente.");
    try {
      await req("/api/clientes", {
        method: "POST",
        body: JSON.stringify({
          nome: novoCliNome,
          telefone: novoCliTel,
          cpf: novoCliCpf,
          observacoes: novoCliObs,
        }),
      });
      setNovoCliNome("");
      setNovoCliTel("");
      setNovoCliCpf("");
      setNovoCliObs("");
      carregarTudo();
    } catch (e) {
      Alert.alert("Erro", e.message);
    }
  }

  const statusCaixa = caixaHoje?.caixa?.status || "NÃO ABERTO";
  const itemEmEdicao =
    modalAjusteItem.aberto && modalAjusteItem.index >= 0
      ? (modalAjusteItem.origem === "pdv" ? carrinho : carrinhoTel)[modalAjusteItem.index]
      : null;

  return (
    <SafeAreaView style={s.safe}>
      <StatusBar barStyle="light-content" backgroundColor="#252526" />

      {/* CABEÇALHO */}
      <View style={s.header}>
        <Text style={s.headerTitle}>Oliz Imports</Text>
        <View style={{ flexDirection: "row", gap: 8 }}>
          <TouchableOpacity style={s.btnTop} onPress={() => setModalIp(true)}>
            <Text style={s.btnTopTxt}>IP</Text>
          </TouchableOpacity>
          <TouchableOpacity style={s.btnTop} onPress={() => carregarTudo()}>
            <Text style={s.btnTopTxt}>Atualizar</Text>
          </TouchableOpacity>
        </View>
      </View>

      {/* CONTEÚDO */}
      <ScrollView style={s.body} contentContainerStyle={{ paddingBottom: 24 }}>
        {/* ================= ABA RESUMO / CAIXA / DESPESAS ================= */}
        {aba === "resumo" && (
          <>
            <View style={s.card}>
              <Text style={s.cardTitle}>CAIXA DIÁRIO (GAVETA)</Text>
              <Text style={s.sub}>
                Status:{" "}
                <Text
                  style={{
                    color: statusCaixa === "ABERTO" ? "#4ade80" : statusCaixa === "FECHADO" ? "#60a5fa" : "#f87171",
                    fontWeight: "bold",
                  }}
                >
                  {statusCaixa}
                </Text>{" "}
                • Gaveta: <Text style={s.azul}>{brl(caixaHoje?.saldo_gaveta_esperado)}</Text>
              </Text>
              <View style={[s.rowBtns, { flexWrap: "wrap" }]}>
                {statusCaixa !== "ABERTO" && (
                  <TouchableOpacity style={[s.btnSmall, { backgroundColor: "#16a34a" }]} onPress={abrirCaixaRapido}>
                    <Text style={s.btnTxt}>{statusCaixa === "FECHADO" ? "Reabrir" : "Abrir Caixa"}</Text>
                  </TouchableOpacity>
                )}
                {caixaHoje?.caixa && (
                  <TouchableOpacity style={[s.btnSmall, { backgroundColor: "#d97706" }]} onPress={abrirModalFechamento}>
                    <Text style={s.btnTxt}>{statusCaixa === "ABERTO" ? "Fechar Caixa" : "Ver Resumo"}</Text>
                  </TouchableOpacity>
                )}
                <TouchableOpacity
                  style={s.btnSmall}
                  onPress={() => {
                    setMovTipo("SUPRIMENTO");
                    setModalMov(true);
                  }}
                >
                  <Text style={s.btnTxt}>+ Suprimento</Text>
                </TouchableOpacity>
                <TouchableOpacity
                  style={[s.btnSmall, { backgroundColor: "#b91c1c" }]}
                  onPress={() => {
                    setMovTipo("SANGRIA");
                    setModalMov(true);
                  }}
                >
                  <Text style={s.btnTxt}>- Sangria</Text>
                </TouchableOpacity>
              </View>
            </View>

            <View style={s.card}>
              <View style={s.rowBetween}>
                <Text style={s.cardTitle}>FECHAMENTO ({resumo?.mes_selecionado || "..."})</Text>
                <View style={{ flexDirection: "row", gap: 6 }}>
                  <TouchableOpacity style={s.btnSmall} onPress={compartilharResumoMensal}>
                    <Text style={s.btnTxt}>Copiar Mês</Text>
                  </TouchableOpacity>
                  <TouchableOpacity style={[s.btnSmall, { backgroundColor: "#dc2626" }]} onPress={() => setModalDesp(true)}>
                    <Text style={s.btnTxt}>- Despesa</Text>
                  </TouchableOpacity>
                </View>
              </View>
              <View style={s.grid2}>
                <View style={s.box}>
                  <Text style={s.boxLbl}>Faturamento Mês</Text>
                  <Text style={s.boxVal}>{brl(resumo?.mes?.faturamento)}</Text>
                </View>
                <View style={s.box}>
                  <Text style={s.boxLbl}>Lucro Vendas</Text>
                  <Text style={[s.boxVal, s.azul]}>{brl(resumo?.mes?.lucro_vendas)}</Text>
                </View>
                <View style={s.box}>
                  <Text style={s.boxLbl}>(-) Despesas</Text>
                  <Text style={[s.boxVal, s.vermelho]}>{brl(resumo?.mes?.despesas)}</Text>
                </View>
                <View style={s.box}>
                  <Text style={s.boxLbl}>(=) Lucro Real</Text>
                  <Text style={[s.boxVal, (resumo?.mes?.lucro_liquido_real || 0) >= 0 ? s.verde : s.vermelho]}>
                    {brl(resumo?.mes?.lucro_liquido_real)}
                  </Text>
                </View>
              </View>
            </View>

            <Text style={s.secTitle}>Despesas Recentes</Text>
            {despesas.slice(0, 6).map((d) => (
              <View key={d.id} style={s.item}>
                <View style={{ flex: 1 }}>
                  <Text style={s.itemTitle}>{d.descricao}</Text>
                  <Text style={s.sub}>
                    {d.data} • {d.categoria}
                  </Text>
                </View>
                <Text style={[s.vermelho, { fontWeight: "bold", marginRight: 10 }]}>{brl(d.valor)}</Text>
                <TouchableOpacity onPress={() => excluirDespesa(d.id)}>
                  <Text style={s.vermelho}>✕</Text>
                </TouchableOpacity>
              </View>
            ))}

            <Text style={s.secTitle}>Últimas Vendas</Text>
            {vendas.slice(0, 10).map((v) => (
              <View key={v.id} style={s.item}>
                <View style={{ flex: 1 }}>
                  <Text style={s.itemTitle}>
                    {v.produto} ({v.qtd}x)
                  </Text>
                  <Text style={s.sub}>
                    {v.data} • {v.pagamento}
                  </Text>
                </View>
                <Text style={[s.verde, { fontWeight: "bold", marginRight: 10 }]}>{brl(v.total)}</Text>
                <TouchableOpacity onPress={() => estornarVenda(v.id)}>
                  <Text style={s.vermelho}>Estornar</Text>
                </TouchableOpacity>
              </View>
            ))}
          </>
        )}

        {/* ================= ABA PDV GERAL ================= */}
        {aba === "pdv" && (
          <>
            <TextInput
              style={s.input}
              placeholder="Buscar produto em estoque (Nome ou ID)..."
              placeholderTextColor="#888"
              value={buscaPdv}
              onChangeText={setBuscaPdv}
            />
            {!buscaPdv.trim() && listaPdv.length > 0 && (
              <Text style={[s.sub, { marginBottom: 6 }]}>Mais vendidos em estoque:</Text>
            )}
            {listaPdv.map((p) => (
              <TouchableOpacity key={p.id} style={s.item} onPress={() => adicionarItemNaLista(setCarrinho, p)}>
                <View style={{ flex: 1 }}>
                  <Text style={s.itemTitle}>
                    #{p.id} {p.nome}
                  </Text>
                  <Text style={s.sub}>Estoque: {p.estoque} un.</Text>
                </View>
                <Text style={[s.verde, { fontWeight: "bold" }]}>+ {brl(p.preco_venda)}</Text>
              </TouchableOpacity>
            ))}

            <View style={s.card}>
              <View style={s.rowBetween}>
                <Text style={s.cardTitle}>CARRINHO ({brl(totalCarrinho)})</Text>
                {carrinho.length > 0 && (
                  <TouchableOpacity style={s.btnTiny} onPress={() => abrirModalTotal("pdv")}>
                    <Text style={s.btnTinyTxt}>Desc. / Acrésc. Total</Text>
                  </TouchableOpacity>
                )}
              </View>
              {carrinho.map((c, idx) => (
                <View key={c.id} style={s.cartRow}>
                  <View style={{ flex: 1 }}>
                    <Text style={s.txt}>
                      {c.qtd}x {c.nome}
                    </Text>
                    <Text style={s.sub}>
                      Unit: {brl(c.unit)} • Sub: {brl(c.unit * c.qtd)}
                    </Text>
                  </View>
                  <TouchableOpacity style={[s.btnTiny, { marginRight: 8 }]} onPress={() => abrirModalItem("pdv", idx)}>
                    <Text style={s.btnTinyTxt}>Ajustar</Text>
                  </TouchableOpacity>
                  <TouchableOpacity onPress={() => setCarrinho((prev) => prev.filter((x) => x.id !== c.id))}>
                    <Text style={[s.vermelho, { fontWeight: "bold", paddingHorizontal: 4 }]}>✕</Text>
                  </TouchableOpacity>
                </View>
              ))}
              <View style={s.chips}>
                {FORMAS_SELECAO.map((f) => (
                  <TouchableOpacity
                    key={f}
                    style={[s.chip, pgtoPdv === f && s.chipAtivo]}
                    onPress={() => setPgtoPdv(f)}
                  >
                    <Text style={s.btnTxt}>{f}</Text>
                  </TouchableOpacity>
                ))}
              </View>

              {pgtoPdv === "Dinheiro" && (
                <View style={{ marginBottom: 8 }}>
                  <TextInput
                    style={s.input}
                    placeholder="Valor recebido em dinheiro (R$)"
                    placeholderTextColor="#888"
                    keyboardType="numeric"
                    value={recebidoPdv}
                    onChangeText={setRecebidoPdv}
                  />
                  <Text
                    style={{
                      fontWeight: "bold",
                      fontSize: 14,
                      color:
                        trocoPdv === null ? "#60a5fa" : trocoPdv >= 0 ? "#4ade80" : "#f87171",
                    }}
                  >
                    {trocoPdv === null
                      ? "Troco: R$ 0,00"
                      : trocoPdv >= 0
                      ? `Troco: ${brl(trocoPdv)}`
                      : `Falta: ${brl(Math.abs(trocoPdv))}`}
                  </Text>
                </View>
              )}

              {pgtoPdv === "Pagamento Misto" && (
                <View style={s.mistoBox}>
                  <Text style={s.cardTitle}>DIVIDIR PAGAMENTO (TOTAL: {brl(totalCarrinho)})</Text>
                  <View style={s.grid2}>
                    {FORMAS_BASE.map((forma) => (
                      <View key={forma} style={{ width: "48%" }}>
                        <Text style={s.boxLbl}>{forma} (R$)</Text>
                        <TextInput
                          style={s.input}
                          placeholder="0,00"
                          placeholderTextColor="#777"
                          keyboardType="numeric"
                          value={mistoPdv[forma]}
                          onChangeText={(txt) => setMistoPdv((prev) => ({ ...prev, [forma]: txt }))}
                        />
                      </View>
                    ))}
                  </View>
                  <Text style={{ fontWeight: "bold", fontSize: 13, color: statusMistoPdv.corStatus }}>
                    {statusMistoPdv.textoStatus}
                  </Text>
                </View>
              )}

              <TouchableOpacity style={s.btnFull} onPress={finalizarPdv}>
                <Text style={s.btnTxt}>Finalizar Venda ({brl(totalCarrinho)})</Text>
              </TouchableOpacity>
            </View>
          </>
        )}

        {/* ================= ABA TELEFONES + NOTA PDF ================= */}
        {aba === "telefones" && (
          <>
            <View style={s.card}>
              <Text style={s.cardTitle}>NOVA VENDA DE TELEFONE</Text>

              {/* 1. BUSCA DE CLIENTE */}
              <View style={s.rowBetween}>
                <Text style={s.sub}>
                  1. Cliente:{" "}
                  <Text style={telCliente ? s.verde : s.sub}>
                    {telCliente ? telCliente.nome : "Nenhum selecionado"}
                  </Text>
                </Text>
                {telCliente && (
                  <TouchableOpacity onPress={() => setTelCliente(null)}>
                    <Text style={s.vermelho}>Trocar ✕</Text>
                  </TouchableOpacity>
                )}
              </View>
              <TextInput
                style={s.input}
                placeholder="Buscar cliente (Nome, CPF ou Telefone)..."
                placeholderTextColor="#888"
                value={buscaTelCli}
                onChangeText={setBuscaTelCli}
              />
              {clientesTelFiltrados.length > 0 && (
                <View style={s.listaBusca}>
                  {clientesTelFiltrados.map((c) => (
                    <TouchableOpacity
                      key={c.id}
                      style={s.itemBusca}
                      onPress={() => {
                        setTelCliente(c);
                        setBuscaTelCli("");
                      }}
                    >
                      <Text style={s.itemTitle}>{c.nome}</Text>
                      <Text style={s.sub}>
                        {c.telefone || "Sem tel"} • {c.cpf || "Sem CPF"}
                      </Text>
                    </TouchableOpacity>
                  ))}
                </View>
              )}

              {/* 2. BUSCA E CARRINHO DE APARELHOS / ACESSÓRIOS */}
              <View style={[s.rowBetween, { marginTop: 4 }]}>
                <Text style={s.sub}>2. Itens da Venda ({brl(totalTel)}):</Text>
                {carrinhoTel.length > 0 && (
                  <TouchableOpacity style={s.btnTiny} onPress={() => abrirModalTotal("tel")}>
                    <Text style={s.btnTinyTxt}>Desc. / Acrésc. Total</Text>
                  </TouchableOpacity>
                )}
              </View>
              <TextInput
                style={s.input}
                placeholder="Buscar aparelho ou acessório (Nome ou ID)..."
                placeholderTextColor="#888"
                value={buscaTelProd}
                onChangeText={setBuscaTelProd}
              />
              {produtosTelFiltrados.length > 0 && (
                <View style={s.listaBusca}>
                  {produtosTelFiltrados.map((p) => (
                    <TouchableOpacity
                      key={p.id}
                      style={s.itemBusca}
                      onPress={() => {
                        adicionarItemNaLista(setCarrinhoTel, p);
                        setBuscaTelProd("");
                      }}
                    >
                      <Text style={s.itemTitle}>
                        #{p.id} {p.nome}
                      </Text>
                      <Text style={s.sub}>
                        + {brl(p.preco_venda)} • Estoque: {p.estoque} un.
                      </Text>
                    </TouchableOpacity>
                  ))}
                </View>
              )}

              {carrinhoTel.length > 0 && (
                <View style={s.cartBox}>
                  {carrinhoTel.map((c, idx) => (
                    <View key={c.id} style={s.cartRow}>
                      <View style={{ flex: 1 }}>
                        <Text style={s.txt}>
                          {c.qtd}x {c.nome}
                        </Text>
                        <Text style={s.sub}>
                          Unit: {brl(c.unit)} • Sub: {brl(c.unit * c.qtd)}
                        </Text>
                      </View>
                      <TouchableOpacity style={[s.btnTiny, { marginRight: 8 }]} onPress={() => abrirModalItem("tel", idx)}>
                        <Text style={s.btnTinyTxt}>Ajustar</Text>
                      </TouchableOpacity>
                      <TouchableOpacity onPress={() => setCarrinhoTel((prev) => prev.filter((x) => x.id !== c.id))}>
                        <Text style={[s.vermelho, { fontWeight: "bold", paddingHorizontal: 4 }]}>✕</Text>
                      </TouchableOpacity>
                    </View>
                  ))}
                </View>
              )}

              <TextInput
                style={s.input}
                placeholder="Aparelho de Entrada / Troca (Opcional - Nome)"
                placeholderTextColor="#888"
                value={telTrocaNome}
                onChangeText={setTelTrocaNome}
              />
              <TextInput
                style={s.input}
                placeholder="Valor da Entrada / Troca (R$)"
                placeholderTextColor="#888"
                keyboardType="numeric"
                value={telTrocaValor}
                onChangeText={setTelTrocaValor}
              />
              {valTrocaTelNum > 0 && (
                <Text style={[s.azul, { fontSize: 12, fontWeight: "bold", marginBottom: 8 }]}>
                  Restante a pagar após troca: {brl(Math.max(0, restanteTel))}
                </Text>
              )}

              <TextInput
                style={[s.input, { height: 64 }]}
                multiline
                placeholder="IMEI / Garantia / Observações da Nota"
                placeholderTextColor="#888"
                value={telObs}
                onChangeText={setTelObs}
              />

              {restanteTel > 0 && (
                <>
                  <View style={s.chips}>
                    {FORMAS_SELECAO.map((f) => (
                      <TouchableOpacity
                        key={f}
                        style={[s.chip, telPgto === f && s.chipAtivo]}
                        onPress={() => setTelPgto(f)}
                      >
                        <Text style={s.btnTxt}>{f}</Text>
                      </TouchableOpacity>
                    ))}
                  </View>

                  {telPgto === "Dinheiro" && (
                    <View style={{ marginBottom: 8 }}>
                      <TextInput
                        style={s.input}
                        placeholder={`Valor recebido em dinheiro (Restante: ${brl(restanteTel)})`}
                        placeholderTextColor="#888"
                        keyboardType="numeric"
                        value={recebidoTel}
                        onChangeText={setRecebidoTel}
                      />
                      <Text
                        style={{
                          fontWeight: "bold",
                          fontSize: 14,
                          color:
                            trocoTel === null ? "#60a5fa" : trocoTel >= 0 ? "#4ade80" : "#f87171",
                        }}
                      >
                        {trocoTel === null
                          ? "Troco: R$ 0,00"
                          : trocoTel >= 0
                          ? `Troco: ${brl(trocoTel)}`
                          : `Falta: ${brl(Math.abs(trocoTel))}`}
                      </Text>
                    </View>
                  )}

                  {telPgto === "Pagamento Misto" && (
                    <View style={s.mistoBox}>
                      <Text style={s.cardTitle}>
                        DIVIDIR RESTANTE ({brl(restanteTel)})
                      </Text>
                      <View style={s.grid2}>
                        {FORMAS_BASE.map((forma) => (
                          <View key={forma} style={{ width: "48%" }}>
                            <Text style={s.boxLbl}>{forma} (R$)</Text>
                            <TextInput
                              style={s.input}
                              placeholder="0,00"
                              placeholderTextColor="#777"
                              keyboardType="numeric"
                              value={mistoTel[forma]}
                              onChangeText={(txt) => setMistoTel((prev) => ({ ...prev, [forma]: txt }))}
                            />
                          </View>
                        ))}
                      </View>
                      <Text style={{ fontWeight: "bold", fontSize: 13, color: statusMistoTel.corStatus }}>
                        {statusMistoTel.textoStatus}
                      </Text>
                    </View>
                  )}
                </>
              )}

              <TouchableOpacity style={s.btnFull} onPress={finalizarTelefone}>
                <Text style={s.btnTxt}>Finalizar e Gerar Nota PDF ({brl(totalTel)})</Text>
              </TouchableOpacity>
            </View>

            <Text style={s.secTitle}>Notas de Telefones (Toque em PDF para baixar)</Text>
            {vendasTel.slice(0, 15).map((v) => (
              <View key={v.id} style={s.item}>
                <View style={{ flex: 1 }}>
                  <Text style={s.itemTitle}>
                    #{v.id} • {v.cliente}
                  </Text>
                  <Text style={s.sub}>
                    {v.produto} • {brl(v.total)}
                  </Text>
                </View>
                <TouchableOpacity
                  style={s.btnSmall}
                  onPress={() => Linking.openURL(`${apiUrl}/api/telefones/nota/${v.id}/pdf`)}
                >
                  <Text style={s.btnTxt}>PDF</Text>
                </TouchableOpacity>
              </View>
            ))}
          </>
        )}

        {/* ================= ABA CLIENTES ================= */}
        {aba === "clientes" && (
          <>
            <View style={s.card}>
              <Text style={s.cardTitle}>NOVO CLIENTE</Text>
              <TextInput style={s.input} placeholder="Nome completo *" placeholderTextColor="#888" value={novoCliNome} onChangeText={setNovoCliNome} />
              <TextInput style={s.input} placeholder="Telefone / WhatsApp" placeholderTextColor="#888" value={novoCliTel} onChangeText={setNovoCliTel} />
              <TextInput style={s.input} placeholder="CPF" placeholderTextColor="#888" value={novoCliCpf} onChangeText={setNovoCliCpf} />
              <TextInput style={s.input} placeholder="Observações (Opcional)" placeholderTextColor="#888" value={novoCliObs} onChangeText={setNovoCliObs} />
              <TouchableOpacity style={s.btnFull} onPress={cadastrarCliente}>
                <Text style={s.btnTxt}>Cadastrar Cliente</Text>
              </TouchableOpacity>
            </View>
            <TextInput style={s.input} placeholder="Buscar cliente..." placeholderTextColor="#888" value={buscaCli} onChangeText={setBuscaCli} />
            {clientes
              .filter((c) => c.nome.toLowerCase().includes(buscaCli.toLowerCase()))
              .map((c) => (
                <View key={c.id} style={s.item}>
                  <View style={{ flex: 1 }}>
                    <Text style={s.itemTitle}>{c.nome}</Text>
                    <Text style={s.sub}>
                      {c.telefone || "Sem tel"} • {c.cpf || "Sem CPF"}
                    </Text>
                    {c.observacoes ? <Text style={s.sub}>Obs: {c.observacoes}</Text> : null}
                  </View>
                </View>
              ))}
          </>
        )}

        {/* ================= ABA PRODUTOS ================= */}
        {aba === "produtos" && (
          <>
            <View style={s.card}>
              <Text style={s.cardTitle}>NOVO PRODUTO</Text>
              <TextInput
                style={s.input}
                placeholder="Nome do produto *"
                placeholderTextColor="#888"
                value={novoProdNome}
                onChangeText={setNovoProdNome}
              />
              <View style={{ flexDirection: "row", gap: 6 }}>
                <TextInput
                  style={[s.input, { flex: 1 }]}
                  placeholder="Custo (R$)"
                  placeholderTextColor="#888"
                  keyboardType="numeric"
                  value={novoProdCusto}
                  onChangeText={aoMudarCusto}
                />
                <TextInput
                  style={[s.input, { flex: 1 }]}
                  placeholder="Margem (%)"
                  placeholderTextColor="#888"
                  keyboardType="numeric"
                  value={novoProdMargem}
                  onChangeText={aoMudarMargem}
                />
                <TextInput
                  style={[s.input, { flex: 1 }]}
                  placeholder="Venda (R$)"
                  placeholderTextColor="#888"
                  keyboardType="numeric"
                  value={novoProdVenda}
                  onChangeText={aoMudarVenda}
                />
              </View>
              <Text
                style={{
                  fontSize: 12,
                  fontWeight: "bold",
                  color: lucroPreview >= 0 ? "#4ade80" : "#f87171",
                  marginBottom: 8,
                }}
              >
                Lucro estimado: {brl(lucroPreview)} / un.
              </Text>
              <TextInput
                style={s.input}
                placeholder="Estoque inicial"
                placeholderTextColor="#888"
                keyboardType="numeric"
                value={novoProdEst}
                onChangeText={setNovoProdEst}
              />
              <TouchableOpacity style={s.btnFull} onPress={cadastrarProduto}>
                <Text style={s.btnTxt}>Salvar Produto</Text>
              </TouchableOpacity>
            </View>
            <TextInput style={s.input} placeholder="Buscar produto..." placeholderTextColor="#888" value={buscaProd} onChangeText={setBuscaProd} />
            {produtos
              .filter((p) => p.nome.toLowerCase().includes(buscaProd.toLowerCase()))
              .map((p) => (
                <View key={p.id} style={s.item}>
                  <View style={{ flex: 1 }}>
                    <Text style={s.itemTitle}>
                      #{p.id} {p.nome}
                    </Text>
                    <Text style={[s.sub, p.estoque <= 0 && s.vermelho]}>
                      Est: {p.estoque} un. • Venda: {brl(p.preco_venda)} • Margem: {p.margem}%
                    </Text>
                  </View>
                  <TouchableOpacity style={s.btnSmall} onPress={() => reporUmEstoque(p)}>
                    <Text style={s.btnTxt}>+1 Est.</Text>
                  </TouchableOpacity>
                </View>
              ))}
          </>
        )}
      </ScrollView>

      {/* MENU INFERIOR (5 ABAS) */}
      <View style={s.nav}>
        {[
          ["resumo", "Resumo"],
          ["pdv", "PDV"],
          ["telefones", "Telefones"],
          ["clientes", "Clientes"],
          ["produtos", "Produtos"],
        ].map(([key, label]) => (
          <TouchableOpacity key={key} style={[s.navBtn, aba === key && s.navAtivo]} onPress={() => setAba(key)}>
            <Text style={[s.navTxt, aba === key && { color: "#fff", fontWeight: "bold" }]}>{label}</Text>
          </TouchableOpacity>
        ))}
      </View>

      {/* MODAL AJUSTAR ITEM */}
      <Modal visible={modalAjusteItem.aberto} transparent animationType="fade">
        <View style={s.modalBg}>
          <View style={s.modalCard}>
            <Text style={s.cardTitle}>AJUSTAR ITEM</Text>
            {itemEmEdicao && (
              <Text style={[s.sub, { marginBottom: 8 }]}>
                {itemEmEdicao.qtd}x {itemEmEdicao.nome} • Atual: {brl(itemEmEdicao.unit)}/un.
              </Text>
            )}
            <View style={s.chips}>
              {OPS_ITEM.map((op) => (
                <TouchableOpacity key={op} style={[s.chip, opItem === op && s.chipAtivo]} onPress={() => setOpItem(op)}>
                  <Text style={{ color: "#fff", fontSize: 12 }}>{op}</Text>
                </TouchableOpacity>
              ))}
            </View>
            <TextInput
              style={s.input}
              placeholder="Valor"
              placeholderTextColor="#888"
              keyboardType="numeric"
              value={valAjusteItem}
              onChangeText={setValAjusteItem}
            />
            <View style={s.rowBetween}>
              <TouchableOpacity style={s.btnSmall} onPress={() => setModalAjusteItem({ aberto: false, origem: "pdv", index: -1 })}>
                <Text style={s.btnTxt}>Cancelar</Text>
              </TouchableOpacity>
              <TouchableOpacity style={[s.btnSmall, { backgroundColor: "#d97706" }]} onPress={() => aplicarAjusteItem(true)}>
                <Text style={s.btnTxt}>Brinde (R$ 0)</Text>
              </TouchableOpacity>
              <TouchableOpacity style={[s.btnSmall, { backgroundColor: "#16a34a" }]} onPress={() => aplicarAjusteItem(false)}>
                <Text style={s.btnTxt}>Aplicar</Text>
              </TouchableOpacity>
            </View>
          </View>
        </View>
      </Modal>

      {/* MODAL AJUSTAR TOTAL */}
      <Modal visible={modalAjusteTotal.aberto} transparent animationType="fade">
        <View style={s.modalBg}>
          <View style={s.modalCard}>
            <Text style={s.cardTitle}>DESCONTO / ACRÉSCIMO NO TOTAL</Text>
            <View style={s.chips}>
              {OPS_TOTAL.map((op) => (
                <TouchableOpacity key={op} style={[s.chip, opTotal === op && s.chipAtivo]} onPress={() => setOpTotal(op)}>
                  <Text style={{ color: "#fff", fontSize: 12 }}>{op}</Text>
                </TouchableOpacity>
              ))}
            </View>
            <TextInput
              style={s.input}
              placeholder="Valor"
              placeholderTextColor="#888"
              keyboardType="numeric"
              value={valAjusteTotal}
              onChangeText={setValAjusteTotal}
            />
            <View style={s.rowBetween}>
              <TouchableOpacity style={s.btnSmall} onPress={() => setModalAjusteTotal({ aberto: false, origem: "pdv" })}>
                <Text style={s.btnTxt}>Cancelar</Text>
              </TouchableOpacity>
              <TouchableOpacity style={[s.btnSmall, { backgroundColor: "#16a34a" }]} onPress={aplicarAjusteTotal}>
                <Text style={s.btnTxt}>Aplicar no Total</Text>
              </TouchableOpacity>
            </View>
          </View>
        </View>
      </Modal>

      {/* MODAL IP */}
      <Modal visible={modalIp} transparent animationType="fade">
        <View style={s.modalBg}>
          <View style={s.modalCard}>
            <Text style={s.cardTitle}>ENDEREÇO DO SERVIDOR NO PC</Text>
            <TextInput style={s.input} value={ipInput} onChangeText={setIpInput} autoCapitalize="none" />
            <View style={s.rowBetween}>
              <TouchableOpacity style={s.btnSmall} onPress={() => setModalIp(false)}>
                <Text style={s.btnTxt}>Cancelar</Text>
              </TouchableOpacity>
              <TouchableOpacity style={[s.btnSmall, { backgroundColor: "#16a34a" }]} onPress={salvarIp}>
                <Text style={s.btnTxt}>Salvar</Text>
              </TouchableOpacity>
            </View>
          </View>
        </View>
      </Modal>

      {/* MODAL FECHAMENTO DE CAIXA */}
      <Modal visible={modalFechar} transparent animationType="fade">
        <View style={s.modalBg}>
          <View style={s.modalCard}>
            <Text style={s.cardTitle}>FECHAMENTO DE CAIXA ({caixaHoje?.caixa?.data_dia || ""})</Text>
            <View style={{ backgroundColor: "#1e1e1e", padding: 10, borderRadius: 8, marginBottom: 10 }}>
              <Text style={s.sub}>Abertura: {brl(caixaHoje?.caixa?.valor_abertura)}</Text>
              <Text style={s.sub}>(+) Vendas Dinheiro: {brl(caixaHoje?.movimento_hoje?.dinheiro)}</Text>
              <Text style={s.sub}>(+) Suprimentos: {brl(caixaHoje?.movimento_hoje?.suprimentos)}</Text>
              <Text style={s.sub}>(-) Sangrias: {brl(caixaHoje?.movimento_hoje?.sangrias)}</Text>
              <Text style={[s.azul, { fontWeight: "bold", marginTop: 4 }]}>
                (=) Saldo Esperado Gaveta: {brl(caixaHoje?.saldo_gaveta_esperado)}
              </Text>
              <Text style={[s.sub, { marginTop: 6 }]}>
                Pix: {brl(caixaHoje?.movimento_hoje?.pix)} | Déb: {brl(caixaHoje?.movimento_hoje?.debito)} | Créd:{" "}
                {brl(caixaHoje?.movimento_hoje?.credito)}
              </Text>
              <Text style={[s.verde, { fontWeight: "bold", marginTop: 2 }]}>
                Faturamento Hoje: {brl(caixaHoje?.movimento_hoje?.faturamento_dia)} | Lucro:{" "}
                {brl(caixaHoje?.movimento_hoje?.lucro_dia)}
              </Text>
            </View>

            <Text style={s.sub}>Dinheiro contado no fechamento (R$):</Text>
            <TextInput
              style={[s.input, { marginTop: 4 }]}
              keyboardType="numeric"
              value={fecharValor}
              onChangeText={setFecharValor}
            />
            <TextInput
              style={s.input}
              placeholder="Observação (Opcional)"
              placeholderTextColor="#888"
              value={fecharObs}
              onChangeText={setFecharObs}
            />

            <View style={[s.rowBetween, { marginTop: 6 }]}>
              <TouchableOpacity style={s.btnSmall} onPress={() => setModalFechar(false)}>
                <Text style={s.btnTxt}>Voltar</Text>
              </TouchableOpacity>
              <TouchableOpacity style={[s.btnSmall, { backgroundColor: "#0e639c" }]} onPress={compartilharResumoDia}>
                <Text style={s.btnTxt}>Copiar / Enviar</Text>
              </TouchableOpacity>
              <TouchableOpacity style={[s.btnSmall, { backgroundColor: "#16a34a" }]} onPress={confirmarFechamentoCaixa}>
                <Text style={s.btnTxt}>Confirmar</Text>
              </TouchableOpacity>
            </View>
          </View>
        </View>
      </Modal>

      {/* MODAL DESPESA */}
      <Modal visible={modalDesp} transparent animationType="fade">
        <View style={s.modalBg}>
          <View style={s.modalCard}>
            <Text style={s.cardTitle}>LANÇAR DESPESA DA LOJA</Text>
            <View style={s.chips}>
              {CATEGORIAS_DESP.map((c) => (
                <TouchableOpacity key={c} style={[s.chip, despCat === c && s.chipAtivo]} onPress={() => setDespCat(c)}>
                  <Text style={{ color: "#fff", fontSize: 11 }}>{c.split(" ")[0]}</Text>
                </TouchableOpacity>
              ))}
            </View>
            <TextInput style={s.input} placeholder="Descrição (Ex: Luz, Embalagem)" placeholderTextColor="#888" value={despDesc} onChangeText={setDespDesc} />
            <TextInput style={s.input} placeholder="Valor (R$)" placeholderTextColor="#888" keyboardType="numeric" value={despValor} onChangeText={setDespValor} />
            <View style={s.rowBetween}>
              <TouchableOpacity style={s.btnSmall} onPress={() => setModalDesp(false)}>
                <Text style={s.btnTxt}>Cancelar</Text>
              </TouchableOpacity>
              <TouchableOpacity style={[s.btnSmall, { backgroundColor: "#dc2626" }]} onPress={salvarDespesa}>
                <Text style={s.btnTxt}>Salvar</Text>
              </TouchableOpacity>
            </View>
          </View>
        </View>
      </Modal>

      {/* MODAL SUPRIMENTO / SANGRIA */}
      <Modal visible={modalMov} transparent animationType="fade">
        <View style={s.modalBg}>
          <View style={s.modalCard}>
            <Text style={s.cardTitle}>{movTipo}</Text>
            <TextInput style={s.input} placeholder="Descrição / Motivo" placeholderTextColor="#888" value={movDesc} onChangeText={setMovDesc} />
            <TextInput style={s.input} placeholder="Valor (R$)" placeholderTextColor="#888" keyboardType="numeric" value={movValor} onChangeText={setMovValor} />
            <View style={s.rowBetween}>
              <TouchableOpacity style={s.btnSmall} onPress={() => setModalMov(false)}>
                <Text style={s.btnTxt}>Cancelar</Text>
              </TouchableOpacity>
              <TouchableOpacity style={[s.btnSmall, { backgroundColor: "#16a34a" }]} onPress={salvarMovimentacao}>
                <Text style={s.btnTxt}>Confirmar</Text>
              </TouchableOpacity>
            </View>
          </View>
        </View>
      </Modal>
    </SafeAreaView>
  );
}

const s = StyleSheet.create({
  safe: {
    flex: 1,
    backgroundColor: "#1e1e1e",
    paddingTop: Platform.OS === "android" ? StatusBar.currentHeight : 0,
  },
  header: { backgroundColor: "#252526", padding: 14, flexDirection: "row", justifyContent: "space-between", alignItems: "center", borderBottomWidth: 1, borderColor: "#3e3e42" },
  headerTitle: { color: "#f0f0f0", fontSize: 18, fontWeight: "bold" },
  btnTop: { backgroundColor: "#0e639c", paddingHorizontal: 12, paddingVertical: 6, borderRadius: 6 },
  btnTopTxt: { color: "#fff", fontWeight: "bold", fontSize: 13 },
  body: { flex: 1, padding: 12 },
  card: { backgroundColor: "#252526", borderRadius: 10, padding: 12, marginBottom: 12, borderWidth: 1, borderColor: "#3e3e42" },
  cardTitle: { color: "#b0b0b0", fontWeight: "bold", fontSize: 12, marginBottom: 8 },
  secTitle: { color: "#b0b0b0", fontWeight: "bold", fontSize: 13, marginVertical: 8 },
  grid2: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  box: { width: "48%", backgroundColor: "#1e1e1e", padding: 10, borderRadius: 8, borderWidth: 1, borderColor: "#333" },
  boxLbl: { color: "#b0b0b0", fontSize: 11, marginBottom: 4 },
  boxVal: { color: "#f0f0f0", fontSize: 15, fontWeight: "bold" },
  item: { backgroundColor: "#252526", padding: 12, borderRadius: 8, marginBottom: 8, borderWidth: 1, borderColor: "#3e3e42", flexDirection: "row", alignItems: "center" },
  itemTitle: { color: "#f0f0f0", fontWeight: "bold", fontSize: 14 },
  listaBusca: { backgroundColor: "#1e1e1e", borderRadius: 8, borderWidth: 1, borderColor: "#3e3e42", marginBottom: 10, overflow: "hidden" },
  itemBusca: { padding: 10, borderBottomWidth: 1, borderColor: "#333" },
  cartBox: { backgroundColor: "#1e1e1e", borderRadius: 8, padding: 8, marginBottom: 10, borderWidth: 1, borderColor: "#333" },
  cartRow: { flexDirection: "row", alignItems: "center", paddingVertical: 6, borderBottomWidth: 1, borderColor: "#333" },
  mistoBox: { backgroundColor: "#1e1e1e", borderRadius: 8, padding: 10, marginBottom: 10, borderWidth: 1, borderColor: "#333" },
  txt: { color: "#f0f0f0", fontSize: 14 },
  sub: { color: "#b0b0b0", fontSize: 12, marginTop: 2 },
  input: { backgroundColor: "#333", color: "#fff", borderRadius: 8, padding: 10, marginBottom: 8, borderWidth: 1, borderColor: "#3e3e42" },
  rowBtns: { flexDirection: "row", gap: 8, marginTop: 10 },
  rowBetween: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: 6 },
  btnSmall: { backgroundColor: "#0e639c", paddingHorizontal: 12, paddingVertical: 8, borderRadius: 6 },
  btnTiny: { backgroundColor: "#333", paddingHorizontal: 8, paddingVertical: 4, borderRadius: 6, borderWidth: 1, borderColor: "#555" },
  btnTinyTxt: { color: "#f0f0f0", fontSize: 11, fontWeight: "bold" },
  btnFull: { backgroundColor: "#16a34a", padding: 12, borderRadius: 8, alignItems: "center", marginTop: 6 },
  btnTxt: { color: "#fff", fontWeight: "bold", fontSize: 13 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 6, marginVertical: 8 },
  chip: { backgroundColor: "#333", paddingHorizontal: 10, paddingVertical: 6, borderRadius: 6, marginRight: 6 },
  chipAtivo: { backgroundColor: "#0e639c" },
  nav: { flexDirection: "row", backgroundColor: "#252526", borderTopWidth: 1, borderColor: "#3e3e42" },
  navBtn: { flex: 1, paddingVertical: 12, alignItems: "center" },
  navAtivo: { borderTopWidth: 2, borderColor: "#0e639c" },
  navTxt: { color: "#b0b0b0", fontSize: 12 },
  modalBg: { flex: 1, backgroundColor: "rgba(0,0,0,0.7)", justifyContent: "center", padding: 20 },
  modalCard: { backgroundColor: "#252526", padding: 16, borderRadius: 10, borderWidth: 1, borderColor: "#3e3e42" },
  verde: { color: "#4ade80" },
  azul: { color: "#60a5fa" },
  vermelho: { color: "#f87171" },
});