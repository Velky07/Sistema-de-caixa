# 💼 Sistema de Caixa e Gestão de Estoque (PDV) 🏪

Aplicação desktop desenvolvida em **Python** com interface gráfica **Tkinter** e banco de dados local **SQLite**, projetada para gerenciar vendas de balcão, controle de estoque, margem de lucro, cadastro de clientes e fluxo de caixa diário de lojas de eletrônicos e smartphones.

---

## 🎯 Objetivo do Projeto

Centralizar toda a rotina operacional e financeira de uma loja em um único sistema leve, offline e compilável em executável (`.exe`), eliminando planilhas manuais e oferecendo controle preciso sobre:
- 💵 **Dinheiro físico em gaveta:** Abertura, vendas em espécie, suprimentos, sangrias e fechamento diário;
- 📱 **Vendas de smartphones:** Histórico vinculado ao cliente e recebimento de **aparelho usado como entrada**;
- 📊 **Saúde financeira:** Capital investido em estoque e lucro líquido real por operação.

---

## ✨ Funcionalidades Principais

### 🛒 1. Frente de Caixa (PDV Geral)
- **🔍 Busca rápida sem travamento:** Filtragem instantânea por **nome** ou **ID** do produto enquanto digita, ocultando automaticamente itens com estoque zerado.
- **🏷️ Ajustes flexíveis:** Alteração de preço unitário, descontos ou acréscimos (em `%`, `R$` ou valor fechado) por item ou no total do carrinho.
- **💳 Múltiplas formas de pagamento:** Suporte a **Pix**, **Dinheiro** (com cálculo automático de troco), **Cartão de Débito**, **Cartão de Crédito** e **Pagamento Misto** (divisão da mesma compra entre várias formas).

### 📱 2. Venda de Telefones e Aparelho de Entrada (Troca)
- **👤 Vínculo obrigatório com cliente:** Seleção ou cadastro rápido do comprador diretamente na tela de venda para rastreabilidade e garantia.
- **🔄 Aparelho de Entrada automático:** Permite receber um aparelho usado como parte do pagamento; ao concluir a venda, o sistema cadastra o aparelho recebido automaticamente no estoque com **margem pré-definida de +10%** sobre o valor pago na troca.

### 👥 3. Gestão de Clientes
- **📝 Cadastro completo:** Registro de nome, telefone/WhatsApp, CPF/documento e observações (como IMEI e detalhes de garantia).
- **🧾 Histórico integrado:** Consulta completa de todas as compras e trocas realizadas por cada cliente.
- **⚡ Gerenciamento rápido:** Edição com duplo clique e exclusão via menu de contexto (botão direito).

### 📦 4. Produtos e Margens
- **🧮 Cálculo automático:** Conversão bidirecional instantânea entre **Preço de Custo**, **Margem (%)** e **Preço de Venda**.
- **🚨 Alerta de estoque zerado:** Destaque visual em vermelho e ordenação automática ao final da lista para itens esgotados, facilitando a reposição.
- **➕ Reposição simplificada:** Edição rápida e entrada de novas unidades com duplo clique.

### 💰 5. Controle de Caixa Diário, Histórico e Lucro
- **🔐 Abertura e Fechamento de Caixa:** Sugere automaticamente na abertura o saldo em dinheiro registrado no fechamento do dia anterior.
- **💸 Suprimentos e Sangrias:** Registro de entradas e retiradas manuais em dinheiro com descrição, data e hora.
- **📲 Resumo para WhatsApp:** Geração de relatório diário formatado pronto para copiar e compartilhar no fechamento.
- **↩️ Estorno completo (Botão Direito):** Cancelamento de vendas simples, mistas ou com aparelho de entrada — devolvendo os produtos vendidos ao estoque, removendo aparelhos recebidos na troca e estornando os valores financeiros.

### 🎨 6. Interface e Personalização
- **🌓 Temas dinâmicos:** Alternância instantânea entre **Modo Escuro** e **Modo Claro**.

---

## 🗂️ Estrutura do Projeto

```text
Sistema de caixa/
├── 🖥️ main.py              # Ponto de entrada, janela principal, abas e tema
├── 🗄️ database.py          # Conexão SQLite, criação de tabelas e regras de negócio
├── 🛒 pdv.py               # Tela de Frente de Caixa (vendas gerais e pagamento misto)
├── 📱 venda_telefones.py   # Tela de Venda de Telefones (cliente + aparelho de entrada)
├── 👥 clientes.py          # Cadastro, busca e histórico de compras por cliente
├── 📦 produtos.py          # Cadastro de produtos, cálculo de margem e reposição
├── 💰 relatorios.py        # Caixa diário, suprimento/sangria, fechamento e estornos
├── 🎨 tema.py              # Paletas de cores (Modo Escuro e Modo Claro)
└── 📄 requirements.txt     # Dependência opcional para compilação do executável
```

> 💡 **Dica:** Você pode adicionar um arquivo `icone.ico` (opcional) na raiz do projeto caso queira personalizar o ícone da janela e do executável.

---

## 🚀 Como Executar e Compilar

### 📋 Pré-requisitos
- **Python 3.10+** instalado no Windows *(as bibliotecas `tkinter` e `sqlite3` já acompanham a instalação padrão do Python)*.

### ▶️ Rodando pelo código-fonte
1. **Clone este repositório:**
   ```bash
   git clone [https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git](https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git)
   ```
2. **Acesse a pasta do projeto e execute o arquivo principal:**
   ```bash
   python main.py
   ```
   *(Na primeira execução, o arquivo `caixa_loja.db` será criado automaticamente na mesma pasta).*

### 🛠️ Gerando o Executável (`.exe`) no Windows
1. **Instale a dependência de compilação via `requirements.txt`:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Compile o projeto em arquivo único sem janela de terminal:**
   ```bash
   python -m PyInstaller --onefile --windowed --name="SistemaCaixa" main.py
   ```
   *(Opcional: caso tenha colocado um arquivo `icone.ico` na pasta raiz do projeto e queira embuti-lo no executável e na barra de tarefas, utilize o comando abaixo)*:
   ```bash
   python -m PyInstaller --onefile --windowed --icon="icone.ico" --add-data "icone.ico;." --name="SistemaCaixa" main.py
   ```
3. **Pronto!** O executável será gerado dentro da pasta `dist/SistemaCaixa.exe` e o banco de dados `caixa_loja.db` será salvo automaticamente ao lado dele.
