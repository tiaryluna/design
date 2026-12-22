# Matriz de Decisão de Modelos e Composição Híbrida • Design 1.2.0

Use esta matriz na etapa 6 da direção de arte obrigatória para selecionar o modelo principal (`M01`–`M08`) ou combinar modelos de forma intencional, de acordo com o objetivo pedagógico, o canal e a densidade do conteúdo.

## 1. Seleção rápida por objetivo pedagógico

| O que o leitor precisa fazer | Modelo principal | Combinações híbridas recomendadas | Referência aprovada |
| :--- | :--- | :--- | :--- |
| Distinguir etapas ou conceitos próximos em ordem linear (até 4 passos) | **M01 — Conceitual** | `M01 + M08` (quando houver alerta de consequência no rodapé) | `assets/approved/M01.png` (`M01.svg`) |
| Entender uma regra principal e 2 a 3 perguntas práticas / condições | **M02 — Informativo Pop** | `M02 + M05` (quando uma ação humana contextual ajuda a fixar a regra) | `assets/approved/M02.png` |
| Comparar períodos, valores, planos ou tecnologias na mesma unidade | **M03 — Comparativo** | `M03 + M06` (quando precisar de introdução editorial antes da tabela/calendário) | `assets/approved/M03.png` |
| Apresentar equipamento físico real, diferenciais e formas de conexão | **M04 — Produto** | `M04 + M07` (quando houver múltiplos acessórios ou planos ligados ao aparelho) | `assets/approved/M04.png` |
| Mostrar uma ação/benefício do cliente em contexto humano ou digital | **M05 — Colagem** | `M05 + M07 + M02` (abertura humana/celular + consulta visual + fluxo de exceção) | `assets/approved/M05.png` e `vertical/Debito-Automatico-v1.png` |
| Introduzir um conceito com pergunta orientadora e definição limpa | **M06 — Editorial** | `M06 + M07` (quando a definição desdobrar em 2–3 exemplos visuais) | `assets/approved/M06.png` |
| Organizar definição + ilustração protagonista + blocos de consulta/exemplos | **M07 — Mosaico** | `M07 + M02` (consulta visual + alerta/exceção estruturada em sequência) | `assets/approved/M07.png` |
| Explicar um termo técnico curto e sua consequência prática direta | **M08 — Doodle** | Uso puro recomendado (força está no contraste amarelo solar + base curva escura) | `assets/approved/M08.png` |

## 2. Receitas híbridas validadas

### Receita A — Procedimento com consulta e exceção (`M05 + M07 + M02`)
- **Peça aprovada**: `assets/approved/vertical/Debito-Automatico-v1.png` (`1080 × 1920`).
- **Estrutura vertical**:
  1. **Abertura (`M05`)**: papel marfim texturizado + título condensado com etiqueta inclinada + regra principal com grifo âmbar + colagem editorial lateral (sem texto na arte).
  2. **Consulta (`M07`)**: transição curva para base vinho profunda + grade escaneável em 2 colunas com ícones reais + linha de destaque em largura total para o item de exceção com conector visual para baixo.
  3. **Decisão (`M02`)**: faixa quente granulada com vinheta superior para garantir contraste `>= 4,5:1` + blocos brancos com sombra seca discreta em sequência (`1` opção preferencial → `2` alternativa).

### Receita B — Conceito + comparação concreta (`M06 + M03`)
- **Quando usar**: explicar uma regra abstrata (ex.: mudança de plano, ciclo proporcional) e mostrar imediatamente o antes/depois numérico.
- **Estrutura**: faixa editorial superior compacta (`M06`) seguida de duas metades contrastantes com representação visual concreta (`M03`, como calendários, medidores ou colunas equivalentes).

### Receita C — Produto + ecossistema (`M04 + M07`)
- **Quando usar**: apresentar um equipamento real junto de serviços ou aplicativos incluídos.
- **Estrutura**: foto real em destaque sobre fundo preto-vinho (`M04`) + bloco lateral em mosaico assimétrico (`M07`) com marcas oficiais verificadas.

### Receita D — Carrossel Instrucional Corporativo (`C01`–`C08`, 4 formatos)
- **Quando usar**: guias operacionais, passo a passo ilustrado em sistemas, treinamentos em páginas, divisão de conteúdo denso em sequência narrativa.
- **Referência aprovada**: `assets/approved/carrosseis/multa-contratual-mudanca-endereco/` e `references/carrossel.md`.
- **Estrutura**: direção de arte única do conjunto + alternância rítmica claro/escuro + paginação fixa no topo esquerdo (`01/N`) e progresso fixo no topo direito + títulos únicos e completos + camada editável dedicada para capturas de tela quando houver demonstração de sistema.

## 3. Adaptação por canal e formato (composição independente)

| Canal / Uso | Dimensão | Margens seguras | Regra de composição |
| :--- | :--- | :--- | :--- |
| **Apresentação / OneNote / Carrossel 16:9** | `1920 × 1080` (16:9) | `96 px` laterais, `64 px` verticais | Relações laterais, leitura paralela, protagonista ou print à direita/esquerda com respiro amplo. |
| **E-mail / WhatsApp / Carrossel 9:16** | `1080 × 1920` (9:16) | `72 px` laterais, `96 px` verticais | Fluxo narrativo em 3 zonas verticais (entrada visual → consulta/print → decisão/conclusão). Nunca empilhar recortes do 16:9. |
| **Feed intranet / LinkedIn / Carrossel 4:5** | `1080 × 1350` (4:5) | `64 px` laterais, `72 px` verticais | Equilíbrio vertical compacto (cabeçalho + 1 bloco protagonista ou print + 1 conclusão objetiva por página). |
| **Card quadrado / mural / Carrossel 1:1** | `1080 × 1080` (1:1) | `64 px` em todos os lados | Hierarquia centrada ou 2 faixas horizontais equilibradas; máximo de 2 níveis de texto. |
| **Banner de intranet / cabeçalho** | `1920 × 600` | `96 px` laterais, `48 px` verticais | Uma única mensagem central + protagonista gráfico à direita; sem sub-blocos longos. |
| **Manual / Impressão A4** | `2480 × 3508` | `140 px` em todos os lados | Grade editorial de 2 colunas com exportação vetorial via `exportar.py ... saida.pdf`. |

## 4. Controle de densidade (quando dividir em mais telas / carrossel)

Divida o material em **Carrossel Instrucional Corporativo** (`references/carrossel.md`) em vez de reduzir a fonte abaixo do confortável sempre que ocorrer qualquer um dos sinais abaixo:
- Mais de **1 mensagem central** ou mais de **2 decisões distintas** na mesma tela.
- Corpo de texto principal precisando cair abaixo de **`24 px`** em `1920 × 1080` (ou **`22 px`** em `1080 × 1080`/`4:5`).
- Mais de **4 etapas sequenciais** em `M01` ou mais de **3 cartões brancos** em `M02`.
- Demonstrações de sistema com mais de 1 captura ou lista consultável ultrapassando **10 a 12 itens** sem agrupamento claro.
