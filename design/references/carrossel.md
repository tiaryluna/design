# Modalidade: Carrossel Instrucional Corporativo • Design 1.3.0

Modalidade permanente da skill **Design** destinada à produção de **sequências editoriais educacionais, informativas e operacionais** com continuidade artística, narrativa progressiva e acabamento publicitário contemporâneo.

Cada carrossel deve ser concebido como uma **publicação editorial completa** — nunca como slides isolados de apresentação genérica.

---

## 1. Quando acionar automaticamente

Ative esta modalidade sempre que o usuário solicitar qualquer variação de:
- *"Crie um carrossel"* / *"Transforme esse material em um carrossel instrucional"*
- *"Divida esse conteúdo em imagens"* / *"Faça uma sequência de peças"*
- *"Crie um treinamento em páginas"* / *"Crie um guia operacional"*
- *"Monte um passo a passo ilustrado"* / apresentação multi-tela de processo ou produto.

---

## 2. Análise das 5 referências visuais principais (`assets/refs/carrossel/`)

As cinco referências fundadoras desta modalidade (`ref-01-capa.png` a `ref-05-encerramento.png`, tema *Cobrança de Multa Contratual — Mudança de Endereço*) estabelecem a régua visual da coleção:

| Referência | Papel | Acertos preservados | Inconsistências corrigidas na v1.3.0 |
| :--- | :--- | :--- | :--- |
| `ref-01-capa.png` | **Capa editorial (`M05`)** | Papel marfim texturizado `#FBF2DF`, spray granulado quente no topo direito, rasgo de papel no rodapé esquerdo, casal recortado real em contexto de mudança olhando para o título, estrela orgânica carmesim + disco rosé + brilhos desenhados à mão, título condensado em 2 níveis + etiqueta inclinada com sombra seca + raios laranja + grifo âmbar único. | Barra de progresso posicionada no canto inferior esquerdo — padronizada agora no **canto superior direito** em todo o carrossel (com cápsula escura de alto contraste sobre o spray quente). |
| `ref-02-conceito.png` | **Conceito e contextualização (`M06 + M07`)** | Faixa superior degradê vermelho-carmesim granulado com ilustração editorial autoral (contrato, chave, selo e casa) sem costuras, texto aberto sobre papel marfim com filetes laterais à esquerda, painel editorial de destaque à direita e barra de alerta de alto contraste escuro/âmbar na base. | Barra de progresso posicionada no canto inferior direito — unificada no **canto superior direito** em linha com a paginação, respeitando folga sobre a ilustração. |
| `ref-03-procedimento-sistema.png` | **Procedimento + Sistema (`M07 + M01`)** | Alternância cromática para base vinho profunda `#180405` texturizada, espaço amplo e limpo para captura do Solar à direita com barra de janela, dimensões em pixels e camada editável dedicada. | Título repetido com a página 04 (`IDENTIFICANDO A FIDELIDADE`); redundância entre o bloco marfim e os 4 cartões abaixo repetindo o mesmo caminho; ausência de elementos gráficos da capa (brilhos/traços gestuais). |
| `ref-04-demonstracao-sistema.png` | **Demonstração de sistema (`M06 + M07`)** | Retorno ao fundo claro marfim com faixa superior quente, inversão intencional da posição do print (esquerda) para quebrar monotonia e 2 blocos sintéticos (`Data de início` e `Data de vencimento`) de alto contraste. | Título idêntico ao da página 03 — substituído por título específico à leitura das datas; incorporação de elementos sutis de continuidade editorial da capa. |
| `ref-05-encerramento-acao.png` | **Ação e encerramento (`M07 + M02`)** | Base vinho profunda com destaque quente no caminho do registro de caso, 3º degrau em cartão branco de alta legibilidade, bloco de resultado com ícone check âmbar e espaço de captura do registro de caso à direita. | Título incompleto (`O QUE FAZER QUANDO HOUVER`) — completado para `O QUE FAZER QUANDO HOUVER FIDELIDADE ATIVA`; reforço da continuidade gráfica com a capa. |

---

## 3. Direção de arte obrigatória do conjunto (etapa interna)

Antes de gerar qualquer imagem ou SVG, execute e registre internamente (ou em `storyboard.json` via `scripts/carrossel.py storyboard-template`) as 13 decisões do conjunto:

1. **Conceito criativo central** — ideia editorial que amarra toda a série.
2. **Metáfora visual do assunto** — elementos concretos recorrentes (ex.: caixa de mudança, chave, contrato, calendário).
3. **Público-alvo** — perfil operacional, comercial ou institucional do leitor.
4. **Objetivo de aprendizagem** — o que o leitor precisa compreender, conferir e executar ao final.
5. **Quantidade ideal de páginas** — adaptável ao volume real de informação (nunca espremer texto diminuindo fonte; divida em mais telas quando necessário).
6. **Sequência narrativa** — progressão lógica sem saltos nem redundâncias.
7. **Paleta principal e secundária** — ancorada em `#180405`, `#341010`, `#C8140C`/`#D21010`, `#FF520C`, `#FAB803`, `#FBF2DF` e `#FFFFFF`.
8. **Sistema tipográfico** — `Barlow Condensed` (Bold/Italic) para títulos e etiquetas + `Roboto` (Regular/Bold) para corpo e destaque (licenças OFL em `assets/fonts/`).
9. **Linguagem de ilustração** — editorial tátil em nanquim escuro `#180405`, papel creme e sombreado risográfico/lápis de cor (sem estética plástica de IA).
10. **Elementos gráficos recorrentes (DNA da coleção)** — escolha 2 a 3 assinaturas da capa (ex.: brilhos de 4 pontas desenhados à mão, grifo âmbar, filete gestual/raios laranja, acento sutil de papel rasgado) e leve-as com moderação às páginas internas.
11. **Ritmo visual** — variação intencional de densidade, lado do protagonista/print e composição.
12. **Alternância de fundos** — intercale superfícies claras (`#FBF2DF` papel marfim) e escuras (`#180405` vinho texturizado) com faixas quentes granuladas (`#B9060E → #EC410A`) para manter atenção e ritmo.
13. **Distribuição do conteúdo por página** — 1 finalidade clara e 1 título específico por tela.

---

## 4. Arquitetura narrativa — 8 tipos de página (flexíveis)

Os modelos estruturais em `assets/templates/carrossel/C01..C08.svg` oferecem **8 arquiteturas combináveis** (não há sequência fixa obrigatória; escolha apenas os tipos necessários ao conteúdo):

| Código | Tipo de página | Finalidade pedagógica | Composição recomendada |
| :--- | :--- | :--- | :--- |
| **A (`C01`)** | **Capa editorial** | Abrir a publicação com impacto, tema, metáfora visual e mapa do conjunto | `M05` assimétrico (texto à esquerda, fotografia recortada ou ilustração protagonista à direita, etiqueta inclinada, grifo âmbar, trilha resumida). |
| **B (`C02`)** | **Conceito e contextualização** | Definir o assunto, explicar importância, exemplos e impacto prático | `M06 + M07` (faixa superior granulada com ilustração editorial + leitura aberta em papel marfim com filetes + painel contextual + alerta opcional). |
| **C (`C03`)** | **Procedimento operacional** | Mostrar sequência de passos obrigatórios sem redundância textual | `M07 + M01` (fluxo numerado contínuo com setas/conexões + destaque âmbar na ação decisiva; combina bem com demonstração lateral). |
| **D (`C04`)** | **Demonstração de sistema** | Integrar captura de tela real ou espaço reservado com leitura guiada | `M06 + M07` ou `M07` (moldura editorial integrada, dimensões em px, chamada dos campos/menus relevantes sem sobrecarregar). |
| **E (`C05`)** | **Comparação** | Diferenciar produtos, regras, cenários ou antes/depois na mesma unidade | `M03` (duas colunas contrastantes de mesma largura, cabeçalhos paralelos, destaque objetivo das diferenças). |
| **F (`C06`)** | **Tomada de decisão** | Orientar condições, perguntas-chave, caminhos alternativos e exceções | `M02 + M07` (pergunta central + bifurcação clara Sim/Não ou Opção 1 → Opção 2 com exceção em destaque). |
| **G (`C07`)** | **Alerta e atenção** | Evidenciar riscos, erros frequentes, restrições e consequências críticas | `M08` ou faixa vinho + âmbar solar (contraste máximo, risco explícito e conduta correta lado a lado). |
| **H (`C08`)** | **Encerramento** | Consolidar ação obrigatória, checklist, caminho final e resultado esperado | `M07 + M02` (regra de fechamento + trilha/checklist em destaque quente + resultado esperado para o cliente/operação). |

---

## 5. Paginação, navegação e continuidade visual

Implementados de forma padronizada em `scripts/carrossel_componentes.py` (`render_cabecalho_carrossel`):

- **Canto superior esquerdo** (sempre na mesma coordenada por formato):
  - Pill de numeração no formato **`01/05`**, **`02/05`**, ..., **`NN/NN`**.
  - Identificação curta da seção/contexto logo ao lado (ex.: `GUIA OPERACIONAL • SOLAR`, `CONCEITO • MULTA DE FIDELIDADE`).
- **Canto superior direito** (sempre alinhado verticalmente à paginação em **todas** as páginas, inclusive capa e páginas com faixa ilustrada):
  - **Até 8 páginas**: segmentos discretos individuais — página atual em destaque cromático (`#FAB803` em fundos escuros/quentes, `#D21010` em fundos claros), páginas anteriores preenchidas em tom secundário e páginas futuras atenuadas.
  - **Mais de 8 páginas**: **barra de progresso proporcional** contínua com preenchimento exato `pagina / total` + marcação discreta de percentual/posição.
  - Sobre cantos claros/quentes intensos (ex.: spray da capa `M05`), aplicar automaticamente cápsula translúcida escura (`backdrop=True`) para garantir legibilidade imediata.

---

## 6. Capturas de tela (espaços reservados vs. prints reais)

- **Quando o usuário solicitar espaço reservado (`render_espaco_print`)**:
  - Camada dedicada e editável no SVG (`Espaco_Print_Solar` / `Espaco_Print_Sistema`) para substituição direta sem refazer o layout.
  - Área interna proporcional à tela esperada (`>= 800 px` de largura em `16:9` para preservar leitura real de interfaces).
  - Dimensões exatas em pixels exibidas discretamente na barra superior da moldura (ex.: `1052 × 632 px`).
  - Identificação clara da captura esperada no interior da área tracejada (sem colchetes `[...]`).
- **Quando o usuário fornecer capturas reais**:
  - Preservar integralmente textos, números e layout original do sistema (nunca reescrever ou inventar dados da interface).
  - Aplicar destaques vetoriais sobrepostos (contorno âmbar/vermelho, lupa/recorte ampliado, setas numeradas) em camada separada.
  - Mascarar/anonimizar CPF, telefone pessoal, e-mail, contrato ou nome real de clientes quando presentes.
  - Nunca simular uma captura "real" de sistema sem rotular explicitamente como representação esquemática.

---

## 7. Formatos independentes suportados

Cada formato recebe **diagramação e hierarquia próprias** (nunca apenas redimensionar ou recortar o `16:9`). Especificações centralizadas em `FORMATOS` (`scripts/carrossel_componentes.py`):

| Formato | Dimensão | Margens seguras (L × V) | Cabeçalho / Paginação | Uso principal |
| :--- | :--- | :--- | :--- | :--- |
| **`16:9` (Horizontal)** | `1920 × 1080` | `96 × 64 px` | `y = 64`, título `88–112 px`, corpo `24–30 px` | Apresentações, OneNote, TV corporativa, LMS |
| **`9:16` (Vertical)** | `1080 × 1920` | `72 × 96 px` | `y = 96`, título `76–96 px`, corpo `26–32 px` | Stories, WhatsApp corporativo, leitura móvel |
| **`4:5` (Retrato)** | `1080 × 1350` | `64 × 72 px` | `y = 72`, título `68–84 px`, corpo `24–28 px` | Feed de intranet, LinkedIn, Workplace, carrossel social |
| **`1:1` (Quadrado)** | `1080 × 1080` | `64 × 64 px` | `y = 64`, título `64–78 px`, corpo `24–27 px` | Murais, cards de feed, comunicados rápidos |

---

## 8. Tratamento do conteúdo e restrições estéticas

- **Antes de diagramar**: corrija erros gramaticais, elimine redundâncias entre blocos da mesma tela, crie títulos específicos e completos para cada página (nunca repetir o mesmo título em duas páginas seguidas nem terminar um título no ar), preserve 100% das regras, exceções e caminhos literais de sistema.
- **Nunca invente** caminhos de sistema, regras comerciais, prazos ou valores.
- **Evite**: grades repetitivas de cartões, excesso de retângulos arredondados, fundos brancos chapados, ícones decorativos aleatórios, repetição da mesma estrutura em páginas consecutivas ou visual básico de PowerPoint.
- **Quando pedirem "mais vida/criatividade"**: reavalie o conceito, a metáfora visual e a composição antes de adicionar ornamentos.

---

## 9. Pipeline técnico, validação em duas etapas e entregáveis

Todo carrossel passa por **duas etapas obrigatórias de revisão** antes da entrega:

1. **Revisão individual** (`scripts/auditar_peca.py --strict` + inspeção visual de cada PNG com `view_file`): ortografia, completude do título, contraste WCAG real (`>= 4,5:1` / `>= 3:1`), margens seguras, fontes OFL e ausência de cortes/sobreposições.
2. **Revisão coletiva** (`scripts/carrossel.py validate` + inspeção visual de `prancha-contato.png` com `view_file`): continuidade artística, progressão narrativa, consistência geométrica da paginação e do indicador de progresso (`<= 4 px` de variação), ausência de títulos duplicados ou incompletos, alternância de ritmo visual e integridade das capturas.

### Comandos oficiais (`scripts/carrossel.py`)

```bash
# 1. Criar modelo de storyboard estruturado
python3 scripts/carrossel.py storyboard-template --formato 16:9 --paginas 5 --out storyboard.json

# 2. Validar o storyboard antes da produção
python3 scripts/carrossel.py validate-storyboard storyboard.json

# 3. Processar lote completo (fontes OFL + PNGs + auditoria individual/coletiva + prancha + PDF + ZIP)
python3 scripts/carrossel.py build-batch pasta_svgs/ --out pasta_entrega/ --nome meu-carrossel --strict

# 4. Validar apenas a consistência coletiva + individual de um conjunto já pronto
python3 scripts/carrossel.py validate pasta_svgs/ --png-dir pasta_pngs/ --strict

# 5. Gerar prancha de contato ou PDF consolidado separadamente
python3 scripts/carrossel.py contact-sheet pasta_pngs/ prancha-contato.png --titulo "Meu Carrossel"
python3 scripts/carrossel.py export-pdf pasta_pngs/ meu-carrossel.pdf
```

### Entregáveis padrão da modalidade
1. **PNGs individuais em alta resolução** (`01-<slug>.png` ... `NN-<slug>.png`)
2. **SVGs editáveis autocontidos** com camadas nomeadas e fontes OFL embutidas (`01-<slug>.svg` ... `NN-<slug>.svg`)
3. **PDF consolidado multi-página** (`<slug>.pdf`)
4. **Prancha de contato do conjunto** (`prancha-contato.png`)
5. **Pacote ZIP organizado** (`<slug>-pacote.zip`)
