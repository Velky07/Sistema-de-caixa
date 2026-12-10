# 💼 Sistema de Caixa, Gestão de Estoque e App Mobile (PDV) 🏪

Aplicação completa de gestão comercial desenvolvida em **Python** (**Tkinter** + **FastAPI** + **SQLite**) com aplicativo complementar em **React Native (Expo)** para **Android** e **PWA (iOS / Navegador)**. Projetada para gerenciar vendas de balcão, controle de estoque, margem de lucro, despesas da loja, cadastro de clientes, emissão de comprovantes/termos de garantia em PDF e fluxo de caixa diário sincronizado em tempo real na rede local.

---

## 🎯 Objetivo do Projeto

Centralizar toda a rotina operacional e financeira de uma loja em um ecossistema leve, local (sem mensalidades ou dependência de nuvem) e totalmente personalizável para qualquer marca:

- 💻 **Desktop (`.exe` ou Python):** Operação principal no balcão, impressão/geração de PDFs, relatórios completos e hospedagem automática da API local;
- 📱 **Mobile (Android APK ou PWA no iPhone):** Operação móvel no mesmo Wi-Fi da loja para registrar vendas, consultar estoque, lançar despesas/sangrias e fechar o caixa direto do celular;
- 💵 **Dinheiro físico em gaveta:** Controle rigoroso de abertura, vendas em espécie, troco, suprimentos, sangrias e fechamento diário;
- 🔄 **Venda de smartphones com troca:** Histórico vinculado ao cliente, recebimento de **aparelho usado como entrada** e geração de **comprovante de venda e termo de garantia em PDF**;
- 📊 **Saúde financeira real:** Cálculo automático de faturamento, custo dos produtos, despesas operacionais e lucro líquido real.

---

## ✨ Funcionalidades Principais

### 🛒 1. Frente de Caixa (PDV Geral)
- **🔍 Busca instantânea:** Filtragem rápida por **nome** ou **ID** do produto, ocultando automaticamente itens com estoque zerado. No aplicativo mobile, exibe os **3 produtos mais vendidos em estoque** como atalho rápido antes mesmo de digitar.
- **🏷️ Ajustes flexíveis por item ou no total:** Alteração de preço unitário, aplicação de descontos ou acréscimos (em `%`, `R$` ou valor fechado) e opção rápida de **Brinde (`R$ 0,00`)**.
- **💳 Múltiplas formas de pagamento:** Suporte a **Pix**, **Dinheiro** (com cálculo automático de troco), **Cartão de Débito**, **Cartão de Crédito** e **Pagamento Misto** (divisão da mesma compra entre várias formas de pagamento simultaneamente).

### 📱 2. Venda de Telefones, Troca e Notas em PDF
- **👤 Vínculo obrigatório com cliente:** Seleção ou cadastro rápido do comprador para rastreabilidade e garantia.
- **🛍️ Carrinho multi-itens:** Possibilidade de vender o aparelho junto com acessórios (capa, película, carregador, cabo) na mesma operação — inclusive com itens de brinde.
- **🔄 Aparelho de Entrada automático:** Recebimento de aparelho usado como parte do pagamento; ao concluir a venda, o sistema cadastra o aparelho recebido automaticamente no estoque com **margem pré-definida de +10%** sobre o valor pago na troca, abatendo o valor da entrada do saldo restante a pagar (que também pode ser dividido no Pagamento Misto).
- **📄 Comprovante de Venda e Termo de Garantia em PDF:** Geração automática em PDF com suporte UTF-8 completo, logomarca personalizada, dados do cliente (nome, CPF e telefone), itens adquiridos, detalhes da troca, IMEI, condições de garantia e campos de assinatura — acessível tanto no PC quanto diretamente pelo celular.

### 👥 3. Gestão de Clientes
- **📝 Cadastro completo:** Registro de nome, telefone/WhatsApp, CPF/documento e observações gerais.
- **🧾 Histórico integrado:** Consulta completa de todas as compras e trocas realizadas por cada cliente.
- **⚡ Gerenciamento rápido:** Edição com duplo clique e exclusão via menu de contexto (botão direito) no desktop.

### 📦 4. Produtos e Margens
- **🧮 Cálculo automático bidirecional:** Preencha **Custo + Margem (%)** para calcular o **Preço de Venda** exato, ou preencha **Custo + Venda** para descobrir a **Margem (%)** e o **lucro unitário estimado** em tempo real.
- **🚨 Alerta de estoque zerado:** Destaque visual em vermelho e ordenação automática para itens esgotados, facilitando a reposição.
- **➕ Reposição simplificada:** Entrada rápida de unidades no desktop (duplo clique) ou com um toque (`+1 Est.`) no celular.

### 💰 5. Controle de Caixa Diário, Despesas e Lucro Real
- **🔐 Abertura e Fechamento de Caixa:** Sugere automaticamente na abertura o saldo em dinheiro registrado no fechamento anterior e calcula a diferença de gaveta no encerramento do dia.
- **💸 Suprimentos, Sangrias e Despesas:** Registro de entradas e retiradas manuais da gaveta, além do lançamento de despesas operacionais da loja por categoria (Aluguel/Luz, Frete/Embalagem, Marketing, Taxas, Outros) abatidas do lucro mensal.
- **📲 Resumo para WhatsApp:** Geração de relatório diário e mensal formatado pronto para copiar ou compartilhar direto pelo celular ou PC.
- **↩️ Estorno completo:** Cancelamento de vendas simples, mistas ou com aparelho de entrada — devolvendo os produtos vendidos ao estoque, removendo aparelhos recebidos na troca e estornando os valores financeiros.

### 🎨 6. Interface e Sincronização em Tempo Real
- **🌓 Temas dinâmicos:** Alternância instantânea entre **Modo Escuro** e **Modo Claro** no desktop.
- **📡 Servidor integrado:** Ao abrir o programa no PC, uma API local (`FastAPI` na porta `8000`) é iniciada automaticamente em segundo plano e exibe o endereço IP da rede no topo da janela para conexão imediata com os celulares.

---

## 🗂️ Estrutura do Projeto

```text
Sistema de caixa/
├── 🖥️ main.py                  # Ponto de entrada desktop, interface Tkinter e inicialização da API
├── 🌐 servidor_celular.py      # API REST (FastAPI) para sincronização com o app mobile e PWA
├── 🗄️ database.py              # Conexão SQLite, criação de tabelas e regras de negócio
├── 🛒 pdv.py                   # Tela de Frente de Caixa (vendas gerais e pagamento misto)
├── 📱 venda_telefones.py       # Tela de Venda de Telefones (cliente, troca e notas PDF)
├── 👥 clientes.py              # Cadastro, busca e histórico de compras por cliente
├── 📦 produtos.py              # Cadastro de produtos, cálculo de margem e reposição
├── 💰 relatorios.py            # Caixa diário, suprimento/sangria, fechamento e estornos
├── 🎨 tema.py                  # Paletas de cores (Modo Escuro e Modo Claro)
├── ⚙️ SistemaCaixa.spec        # Configuração de empacotamento do executável Windows (.exe)
├── 📄 requirements.txt         # Dependências Python (fpdf2, fastapi, uvicorn, pyinstaller...)
├── 📂 notas_fiscais/           # Pasta criada automaticamente para salvar os PDFs gerados
└── 📂 mobile/                  # Aplicativo complementar (Android APK + Web PWA para iOS)
    ├── 📱 App.js               # Código-fonte completo do aplicativo mobile/web
    ├── ⚙️ app.json             # Configurações de nome, pacote, ícone, splash screen e PWA
    ├── 📦 eas.json             # Perfis de compilação na nuvem (geração opcional de APK)
    ├── 📦 package.json         # Dependências React Native / Expo
    ├── 📂 assets/              # Ícones e imagens do aplicativo mobile
    └── 📂 dist/                # Build estática do PWA (gerada via `npx expo export`)
```

---

## 🎨 Personalização da Marca (White-Label)

O sistema foi construído para ser **100% genérico e adaptável** à identidade visual da sua loja. Veja onde colocar cada arquivo:

### 1. Personalizando o Sistema Desktop e os PDFs (Pasta Raiz)
Coloque os seguintes arquivos opcionais na **pasta raiz** do projeto (ao lado do `main.py`):

| Arquivo | Formato | Onde aparece | Comportamento se não existir |
| :--- | :--- | :--- | :--- |
| **`icone.ico`** | `.ico` | Ícone da janela do Windows, barra de tarefas e ícone do arquivo `SistemaCaixa.exe`. | Usa o ícone padrão do sistema operacional. |
| **`logo.png`** | `.png` | Cabeçalho superior dos comprovantes de venda e termos de garantia em PDF. | Exibe o nome da loja em texto no cabeçalho do PDF. |

> **Dica:** Para alterar o nome da loja exibido nos PDFs e títulos, edite as constantes de cabeçalho em `venda_telefones.py` e `main.py`.

### 2. Personalizando o Aplicativo Mobile e PWA (`mobile/`)
Para aplicar a logomarca, o nome e as cores da sua loja no celular:

1. **Ícone e Tela de Abertura (`mobile/assets/icon.png`):**
   - Salve a logomarca da sua loja em formato **PNG** quadrado (recomendado `1024x1024 px`) substituindo o arquivo **`mobile/assets/icon.png`**.
   - Se a sua logo tiver fundo colorido sólido, anote o código hexadecimal dessa cor (ex.: `#003373`, `#1e1e1e`, etc.) para que a tela de carregamento (*splash screen*) fique uniforme sem bordas.

2. **Nome, Cores e Identificador (`mobile/app.json`):**
   Edite o arquivo **`mobile/app.json`** ajustando os campos destacados:
   ```json
   {
     "expo": {
       "name": "Nome da Sua Loja Caixa",
       "slug": "sistema-caixa-mobile",
       "version": "1.0.0",
       "orientation": "portrait",
       "icon": "./assets/icon.png",
       "userInterfaceStyle": "dark",
       "splash": {
         "image": "./assets/icon.png",
         "resizeMode": "contain",
         "backgroundColor": "#1e1e1e"
       },
       "android": {
         "adaptiveIcon": {
           "backgroundColor": "#1e1e1e",
           "foregroundImage": "./assets/icon.png"
         },
         "package": "com.sualoja.caixa"
       },
       "web": {
         "output": "single",
         "name": "Nome da Sua Loja Caixa",
         "shortName": "Sua Loja",
         "favicon": "./assets/icon.png",
         "themeColor": "#1e1e1e",
         "backgroundColor": "#1e1e1e",
         "display": "standalone"
       }
     }
   }
   ```

3. **Título interno e IP padrão (`mobile/App.js`):**
   - No topo do `mobile/App.js`, você pode definir o IP padrão da sua rede local na constante `IP_PADRAO` (ex.: `"http://192.168.0.100:8000"`). De qualquer forma, o IP também pode ser alterado a qualquer momento dentro do próprio aplicativo tocando no botão **IP** no canto superior direito.
   - Altere o texto `<Text style={s.headerTitle}>...</Text>` no cabeçalho para exibir o nome da sua loja dentro do app.

---

## 🚀 Instalação e Uso no Computador (Desktop)

### 📋 Pré-requisitos
- **Python 3.10+** instalado no Windows *(as bibliotecas `tkinter` e `sqlite3` já acompanham o Python)*.
- **Node.js (LTS)** instalado *(necessário apenas se você for gerar a versão Web/PWA ou compilar o APK)*.

### ▶️ 1. Rodando pelo Código-Fonte
1. Acesse a pasta do projeto no terminal:
   ```bash
   cd "Sistema de caixa"
   ```
2. Instale as dependências Python:
   ```bash
   py -m pip install -r requirements.txt
   ```
3. Inicie o sistema:
   ```bash
   py main.py
   ```
   - Na primeira execução, o banco de dados **`caixa_loja.db`** e a pasta **`notas_fiscais/`** serão criados automaticamente.
   - No topo da janela aparecerá o endereço de rede para conectar os celulares, por exemplo: `App Mobile: http://192.168.1.50:8000`.

### 📱 2. Gerando o Web App / PWA (Para iPhone iOS e Navegadores)
O próprio servidor integrado no sistema desktop pode servir a interface mobile como um **PWA (Progressive Web App)**, permitindo instalar o aplicativo na tela inicial do **iPhone (Safari)** ou acessar de qualquer tablet/computador na mesma rede sem precisar instalar lojas de aplicativos:

1. Entre na pasta `mobile/` e instale as dependências web:
   ```bash
   cd mobile
   npm install
   npx expo install react-dom react-native-web
   ```
2. Exporte a versão web estática (gera a pasta `mobile/dist/`):
   ```bash
   npx expo export --platform web
   ```
3. *(Opcional)* Se quiser usar o PWA rodando apenas o servidor isolado em modo de desenvolvimento:
   ```bash
   py servidor_celular.py
   ```
4. **Como instalar no iPhone (iOS):**
   - Com o sistema aberto no PC e o iPhone conectado no **mesmo Wi-Fi**, abra o **Safari** no iPhone e acesse o endereço exibido no topo do programa no PC (ex.: `http://192.168.1.50:8000`).
   - Toque no ícone **Compartilhar** (quadrado com seta para cima) → **Adicionar à Tela de Início**.
   - Confirme o nome e toque em **Adicionar**. O app aparecerá com seu ícone na tela inicial e abrirá em tela cheia.

### 🛠️ 3. Compilando o Executável Único (`SistemaCaixa.exe`)
Para rodar o sistema no PC da loja sem abrir janelas de terminal e com o servidor mobile + PWA embutidos:

1. Certifique-se de que:
   - Seus arquivos opcionais (`icone.ico` e `logo.png`) já estão na pasta raiz;
   - A pasta `mobile/dist` já foi gerada (caso utilize o PWA no iOS).
2. No arquivo `SistemaCaixa.spec`, confirme que a lista `datas` inclui os recursos desejados:
   ```python
   datas=[
       ('icone.ico', '.'),
       ('logo.png', '.'),
       ('mobile/dist', 'mobile/dist'),
   ],
   ```
   *(Remova da lista os itens opcionais que você não estiver utilizando).*
3. Execute a compilação usando o `.spec`:
   ```bash
   py -m PyInstaller --clean SistemaCaixa.spec
   ```
4. O executável final estará em **`dist/SistemaCaixa.exe`**. Ao movê-lo para a pasta definitiva da loja, o banco de dados `caixa_loja.db` será lido ou criado automaticamente ao lado dele.

> 🔥 **Atenção ao Firewall do Windows:** Na primeira vez que abrir o `SistemaCaixa.exe`, o Windows perguntará se deseja permitir o acesso à rede. Marque **Redes Privadas** e clique em **Permitir acesso** para que os celulares na mesma rede Wi-Fi consigam se conectar à porta `8000`.

---

## 📦 Opcional: Gerando o Aplicativo Android (`.apk`)

Caso queira instalar o aplicativo nativamente em celulares Android sem depender do navegador ou do Expo Go, você pode compilar um arquivo **`.apk`** instalável gratuitamente usando o **EAS Build** (serviço em nuvem da Expo):

1. **Crie uma conta gratuita** em [expo.dev](https://expo.dev).
2. **Instale o EAS CLI e faça login** no terminal:
   ```bash
   npm install -g eas-cli
   eas login
   ```
3. **Configure o projeto na pasta `mobile/`:**
   ```bash
   cd mobile
   eas build:configure
   ```
   *(Quando solicitado, selecione a plataforma **Android**).*
4. **Configure o `mobile/eas.json` para gerar `.apk`** (em vez de `.aab` da Play Store):
   ```json
   {
     "cli": {
       "version": ">= 28.2.0",
       "appVersionSource": "remote"
     },
     "build": {
       "preview": {
         "distribution": "internal",
         "android": {
           "buildType": "apk"
         }
       }
     }
   }
   ```
5. **Inicie a compilação na nuvem:**
   ```bash
   eas build -p android --profile preview
   ```
6. **Instale no celular:**
   - Após a fila e compilação concluírem (acompanhe pelo terminal ou pelo painel em [expo.dev](https://expo.dev)), será exibido um **link direto e um QR Code**.
   - Escaneie o QR Code com a câmera do Android, baixe o `.apk`, autorize a instalação de fontes desconhecidas e abra o app.
   - No primeiro uso, toque no botão **IP** no canto superior direito do app e digite o endereço exibido no topo da janela do sistema no PC (ex.: `http://192.168.1.50:8000`).

---

## 📖 Guia Rápido de Uso Diário

1. **Início do Expediente:** Abra o `SistemaCaixa.exe` no computador. Confira na aba **Histórico e Lucro** (ou na aba **Resumo** do celular) se o caixa do dia está **ABERTO** com o fundo de troco correto na gaveta.
2. **Vendas de Balcão (PDV):** Busque o item por nome ou ID, adicione ao carrinho, aplique descontos/acréscimos se necessário, selecione a forma de pagamento (ou **Pagamento Misto**) e finalize.
3. **Venda de Smartphones:** Na aba **Venda de Telefones**, selecione o **Cliente**, adicione o aparelho (e eventuais acessórios/brindes), preencha os dados do **Aparelho de Entrada** (se houver troca), informe IMEI/garantia nas observações, finalize a venda e gere/envie a **Nota PDF**.
4. **Movimentações e Despesas:** Registre retiradas de dinheiro da gaveta como **Sangria**, reforços de troco como **Suprimento** e contas pagas da loja como **Despesa** (para que sejam descontadas do lucro líquido real).
5. **Encerramento do Dia:** Acesse o **Fechamento de Caixa**, confira o saldo esperado em dinheiro na gaveta, informe o valor contado, confirme o fechamento e utilize o botão de **Copiar / Enviar Resumo** para salvar ou enviar o relatório diário no WhatsApp.
```