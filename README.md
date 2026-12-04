# 💼 Sistema de Caixa e Gestão de Estoque (PDV) 🏪

Aplicação desktop desenvolvida em **Python** com interface gráfica **Tkinter** e banco de dados local **SQLite**, projetada para gerenciar vendas de balcão, controle de estoque, margem de lucro, cadastro de clientes, emissão de comprovantes/termos de garantia em PDF e fluxo de caixa diário de lojas de eletrônicos e smartphones.

---

## 🎯 Objetivo do Projeto

Centralizar toda a rotina operacional e financeira de uma loja em um único sistema leve, offline e compilável em executável (`.exe`), eliminando planilhas manuais e oferecendo controle preciso sobre:
- 💵 **Dinheiro físico em gaveta:** Abertura, vendas em espécie, suprimentos, sangrias e fechamento diário;
- 📱 **Vendas de smartphones:** Histórico vinculado ao cliente, recebimento de **aparelho usado como entrada** e geração de **comprovante de venda e termo de garantia em PDF**;
- 📊 **Saúde financeira:** Capital investido em estoque e lucro líquido real por operação.

---

## ✨ Funcionalidades Principais

### 🛒 1. Frente de Caixa (PDV Geral)
- **🔍 Busca rápida sem travamento:** Filtragem instantânea por **nome** ou **ID** do produto enquanto digita, ocultando automaticamente itens com estoque zerado.
- **🏷️ Ajustes flexíveis:** Alteração de preço unitário, descontos ou acréscimos (em `%`, `R$` ou valor fechado) por item ou no total do carrinho.
- **💳 Múltiplas formas de pagamento:** Suporte a **Pix**, **Dinheiro** (com cálculo automático de troco), **Cartão de Débito**, **Cartão de Crédito** e **Pagamento Misto** (divisão da mesma compra entre várias formas).

### 📱 2. Venda de Telefones, Troca e Notas em PDF
- **👤 Vínculo obrigatório com cliente:** Seleção ou cadastro rápido do comprador diretamente na tela de venda para rastreabilidade e garantia.
- **🔄 Aparelho de Entrada automático:** Permite receber um aparelho usado como parte do pagamento; ao concluir a venda, o sistema cadastra o aparelho recebido automaticamente no estoque com **margem pré-definida de +10%** sobre o valor pago na troca.
- **📄 Comprovante de Venda e Termo de Garantia em PDF:** Geração automática em PDF (com suporte UTF-8 completo e logotipo personalizado opcional) contendo dados completos do cliente (nome, CPF e telefone), aparelhos adquiridos, detalhes da troca, IMEI, condições de garantia e campos de assinatura — com opção de gerar imediatamente após a venda ou consultar/reimprimir vendas anteriores a qualquer momento.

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
├── 📱 venda_telefones.py   # Tela de Venda de Telefones (cliente, troca e notas PDF)
├── 👥 clientes.py          # Cadastro, busca e histórico de compras por cliente
├── 📦 produtos.py          # Cadastro de produtos, cálculo de margem e reposição
├── 💰 relatorios.py        # Caixa diário, suprimento/sangria, fechamento e estornos
├── 🎨 tema.py              # Paletas de cores (Modo Escuro e Modo Claro)
├── 📄 requirements.txt     # Dependências do projeto (fpdf2 e PyInstaller)
└── 📂 notas_fiscais/       # Pasta criada automaticamente para salvar os PDFs gerados
```

> 💡 **Personalização Opcional:** Você pode adicionar um arquivo **`icone.ico`** (para personalizar o ícone da janela e do `.exe`) e/ou um arquivo **`logo.png`** (para exibir a logomarca da sua loja no cabeçalho das notas em PDF) na raiz do projeto. Caso não sejam adicionados, o sistema funciona normalmente usando o ícone padrão e o nome da loja em texto no cabeçalho do PDF.

---

## 🚀 Como Executar e Compilar

### 📋 Pré-requisitos
- **Python 3.10+** instalado no Windows *(as bibliotecas `tkinter` e `sqlite3` já acompanham a instalação padrão do Python)*.

### ▶️ Rodando pelo código-fonte
1. **Clone este repositório e acesse a pasta do projeto:**
   ```bash
   git clone https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git
   cd "Sistema de caixa"
   ```
2. **Instale as dependências (`fpdf2` e `PyInstaller`):**
   ```bash
   py -m pip install -r requirements.txt
   ```
3. **Execute o arquivo principal:**
   ```bash
   py main.py
   ```
   *(Na primeira execução, o banco de dados `caixa_loja.db` será criado automaticamente na mesma pasta).*

### 🛠️ Gerando o Executável (`.exe`) no Windows
Para garantir que recursos opcionais (`icone.ico` e `logo.png`) sejam embutidos corretamente no executável final, utilize o arquivo `.spec` do PyInstaller:

1. **Gere o arquivo base `SistemaCaixa.spec` (necessário apenas na primeira vez):**
   * *Sem arquivos opcionais:*
     ```bash
     py -m PyInstaller --onefile --windowed --name="SistemaCaixa" main.py
     ```
   * *Com `icone.ico` e/ou `logo.png` opcionais na pasta raiz (ajuste conforme os arquivos que você adicionou):*
     ```bash
     py -m PyInstaller --onefile --windowed --icon="icone.ico" --add-data "icone.ico;." --add-data "logo.png;." --name="SistemaCaixa" main.py
     ```
2. **Sempre que atualizar o código-fonte, recompile usando diretamente o `.spec` (sem sobrescrever suas configurações de recursos):**
   ```bash
   py -m PyInstaller --clean SistemaCaixa.spec
   ```
   *(Evite rodar o PyInstaller apontando para `main.py` novamente depois de configurar o `.spec`, pois isso recria o arquivo `.spec` do zero).*
3. **Pronto!** O executável atualizado estará dentro da pasta `dist/SistemaCaixa.exe`, e o banco `caixa_loja.db` junto à pasta `notas_fiscais/` serão criados automaticamente ao lado dele.