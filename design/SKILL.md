---
name: design
description: >-
  Cria, revisa e adapta materiais gráficos profissionais de treinamento corporativo,
  comunicação interna, procedimentos operacionais, infográficos, apresentações e
  Carrosséis Instrucionais Corporativos em português brasileiro (identidade inspirada em
  Claro/BrasilCenter e modelos M01–M08 e C01–C08). Use quando o usuário mencionar Design,
  modelos M01–M08, peças Claro/BrasilCenter ou pedir "crie um carrossel", "divida esse
  conteúdo em imagens", "crie um treinamento em páginas", "faça uma sequência de peças",
  "crie um guia operacional", "monte um passo a passo ilustrado" ou "transforme esse
  material em um carrossel instrucional". Não use para implementação de apps web/front-end,
  código de software sem peça gráfica ou edição pura de texto sem produção visual.
---

# Design • 1.6.0 — ChatGPT

Skill oficial de direção de arte e produção gráfica híbrida para treinamentos corporativos,
comunicação interna e **Carrosséis Instrucionais Corporativos**. Use o perfil
Claro/BrasilCenter para materiais desse contexto e preserve outras identidades quando
solicitadas explicitamente. Não trate escolhas experimentais como normas oficiais sem
aprovação expressa do usuário.

## Controle obrigatório de toda entrega

Antes de produzir, leia `references/validacao.md` e use `scripts/entrega.py` em cinco controles. Toda peça individual, revisão, formato ou série inclui PDF e dois ZIPs (Essencial e Completo), salvo pedido expresso em contrário. O empacotamento intermediário do carrossel não encerra a entrega. Só declare validação após o controle 5. Registre limitações e não simule execução.

## 1. Localização de recursos (portabilidade)

Use caminhos relativos à pasta desta skill (`SKILL.md`):

- `references/guia.md` — paleta, tipografia, formatos, áreas seguras e rubrica (100 pts, mín. 90).
- `references/direcao.md` — protocolo de direção de arte obrigatória e composição híbrida.
- `references/carrossel.md` — manual completo da modalidade **Carrossel Instrucional Corporativo** (8 tipos de página, continuidade, paginação, capturas de tela, 4 formatos e revisão coletiva).
- `references/matriz-decisao.md` — árvore de seleção de modelos, receitas híbridas, carrosséis e controle de densidade.
- `references/prompts-visuais.md` — receitas calibradas de prompts para o gerador nativo.
- `references/catalogo.md` — catálogo das 25 referências visuais originais.
- `references/versoes.md` — histórico de decisões por versão.
- `scripts/carrossel_componentes.py` — componentes reutilizáveis de carrossel (4 formatos, paginação/progresso padronizado, espaços editáveis de captura e elementos de continuidade).
- `scripts/carrossel.py` — motor CLI de carrosséis (`storyboard-template`, `validate-storyboard`, `validate`, `contact-sheet`, `export-pdf`, `build-batch` com PNG/SVG/PDF/prancha/ZIP).
- `scripts/tratar_imagem.py` — inspeção de resolução, ajuste/granulação de fundos, ícones de app, limpeza de recortes e busca oficial (`fetch-app-icon`).
- `scripts/embutir_fontes.py` — embute fontes OFL usadas (`@font-face` base64) no SVG editável para visualização fiel em navegadores sem perder editabilidade.
- `scripts/exportar.py` — exportador SVG → PNG / WEBP / PDF com `fontconfig` (Inkscape, fallback `rsvg-convert` e Chrome/Playwright).
- `scripts/auditar_peca.py` — auditoria automática individual (integridade SVG, `viewBox`, áreas seguras, contraste WCAG sobre pixels reais, resolução de rasters e prancha `--sheet`).
- `scripts/empacotar_skill.py` — empacotador/validador da skill pessoal compacta (limites 2 MiB / 100 arquivos / 24 KB).
- `assets/fonts/` — fontes originais com licença OFL (`Barlow Condensed` e `Roboto`).
- `assets/templates/` — esquemas estruturais `M01.svg`–`M08.svg` e `assets/templates/carrossel/` (`C01-Capa.svg`–`C08-Encerramento.svg`).
- `assets/brands/MANIFEST.json` — catálogo governado de marcas e ícones oficiais verificados (`assets/brands/bancos/` e `assets/brands/streamings/` no repositório).
- `assets/products/MANIFEST.json` — catálogo governado de fotos reais de equipamentos e limites de resolução.
- `assets/approved/` — oito peças horizontais aprovadas (`M01.png`–`M08.png` e `M01.svg`), verticais em `assets/approved/vertical/` (`Debito-Automatico-v1.png`), híbridas em `assets/approved/hibridos/` (`Portabilidade-Numerica-v1.png`) e carrosséis em `assets/approved/carrosseis/`.
- `assets/refs/` — 25 referências visuais originais (`01.webp`–`25.webp`) e 5 referências de carrossel em `assets/refs/carrossel/`.

Use os recursos incluídos neste pacote. Se faltarem arquivos, identifique a ausência e solicite a distribuição completa da mesma versão.

No ChatGPT, use o gerador nativo de imagens e o visualizador disponível. Respeite as regras de edição e de armazenamento da sessão. Salve as entregas na Biblioteca quando disponível. Não dependa de caminhos do Antigravity.

Para ornamentos, fundos e traços, consulte `references/autorais.md` e `assets/autorais/manifest.json`. Use o acervo autoral quando contribuir para a composição.

## 2. Direção de arte obrigatória (14 etapas internas)

Execute internamente em toda peça — inclusive revisões, comparativos simples ou carrosséis — sem
pedir aprovação para decisões intermediárias:

1. **Interpretação do conteúdo**: extraia fatos, regras, condições, exceções, público e canal.
   Confira números, datas e nomes com o original; corrija erros gramaticais; elimine redundâncias;
   não invente caminhos de sistema ou regras; nunca publique dados pessoais/internos sensíveis.
2. **Objetivo pedagógico**: identifique o que a pessoa em treinamento precisa reconhecer,
   compreender, conferir ou decidir.
3. **Consulta às referências visuais**: leia `references/guia.md`, `references/direcao.md`,
   `references/catalogo.md` e (em sequências/carrosséis) `references/carrossel.md`; inspecione
   visualmente com o visualizador disponível as referências em `assets/refs/` e `assets/approved/`.
4. **Conceito artístico**: defina a ideia visual e a metáfora concreta antes da diagramação.
5. **Alternativas de composição**: avalie opções pela clareza pedagógica, fidelidade e personalidade.
6. **Seleção ou combinação de modelos**: escolha um modelo principal (`M01`–`M08`, ou arquiteturas
   `C01`–`C08` em carrosséis) e combine recursos quando elevar a qualidade artística e didática.
7. **Elemento visual protagonista**: defina fotografia, ilustração, diagrama ou comparação concreta
   que explique o tema (não apenas enfeite).
8. **Produção individualizada dos recursos gráficos**: gere cada elemento artístico separadamente
   (sem texto na arte raster), com iluminação, textura e paleta integradas.
9. **Diagramação vetorial**: monte a composição final em SVG com `viewBox`, camadas nomeadas
   (`inkscape:groupmode="layer"`: `Fundo`, `Elementos`, `Espaco_Print_Solar` quando aplicável,
   `Tipografia`), fontes locais (`Barlow Condensed` e `Roboto`), áreas seguras do formato e
   espaçamentos múltiplos de 8. Antes de entregar o SVG editável, execute
   `python3 scripts/embutir_fontes.py entrada.svg`.
10. **Renderização e auditoria técnica**: execute `python3 scripts/exportar.py entrada.svg saida.png`
    e valide com `python3 scripts/auditar_peca.py entrada.svg --png saida.png --sheet revisao.png --strict`
    (em carrosséis, use `python3 scripts/carrossel.py build-batch ... --strict`).
11. **Inspeção visual**: abra cada PNG final e a prancha de revisão/contato usando o visualizador disponível;
    verifique hierarquia, integração, contraste, respiro e continuidade narrativa.
12. **Revisão ortográfica e técnica**: confira palavra por palavra, acentos, títulos completos e
    únicos, números, proporções, ausência de placeholders `[...]` e contraste mínimo (`4,5:1` / `3:1`).
13. **Correção**: se falhar em conceito ou composição, reestruture (não tente consertar erro
    estrutural apenas trocando cor ou adicionando cartões/ornamentos).
14. **Exportação e entrega**: entregue PNGs em alta resolução e SVGs editáveis autocontidos, PDF, prancha e ZIPs Essencial e Completo.

## 3. Produção híbrida (ferramentas nativas e portabilidade)

- **Geração de imagens**:
  use para fotografias editoriais/recortadas, ilustrações autorais, colagens digitais, texturas de
  papel/granulação, fundos com degradê profundo e grafismos personalizados. Passe até 3 referências
  pelos meios disponíveis e defina proporção compatível. Sempre gere bases **sem texto, sem números,
  sem logos inventados e sem molduras de tela**, reservando área livre para diagramação. Nunca
  acione APIs pagas externas sem autorização explícita.
- **Diagramação vetorial/programática (SVG + `scripts/exportar.py`)**: use para títulos, textos,
  alinhamentos, tabelas, calendários, números, paginação, molduras de captura e composição final.
- **Equipamentos, produtos e logotipos institucionais**: use exclusivamente fotos reais e marcas
  autênticas verificáveis (`assets/brands/MANIFEST.json`, `assets/products/MANIFEST.json`).
- **Fallback sem Inkscape**: `scripts/exportar.py` tenta `inkscape` → `rsvg-convert` →
  `playwright + google-chrome` (com `@font-face` embutido) → CairoSVG, quando disponível.

## 4. Formatos independentes

Projete diagramação própria para cada proporção — **nunca** apenas redimensione ou recorte:

- **Horizontal `16:9` (`1920 × 1080`)**: margens `96 × 64 px` — leitura paralela e relações laterais.
- **Vertical `9:16` (`1080 × 1920`)**: margens `72 × 96 px` — leitura móvel em fluxo narrativo vertical.
- **Retrato `4:5` (`1080 × 1350`)**: margens `64 × 72 px` — carrosséis de intranet/feed com leitura equilibrada.
- **Quadrado `1:1` (`1080 × 1080`)**: margens `64 × 64 px` — cards de mural e comunicados sintéticos.

## 5. Os oito modelos aprovados (prioridade sobre templates)

As peças em `assets/approved/` têm prioridade sobre os esquemas estruturais em `assets/templates/`:

- **M01 — Conceitual (`assets/approved/M01.png`, `M01.svg`)**: fundo claro, título condensado em
  itálico, sequência limpa de até 4 etapas (setas terminando exatamente na metade do espaço entre arcos).
- **M02 — Informativo Pop (`assets/approved/M02.png`)**: título simples, fundo quente granulado,
  ícone linear, cartões brancos com contorno escuro e sombra seca discreta.
- **M03 — Comparativo (`assets/approved/M03.png`)**: colunas equivalentes em metades granuladas
  contrastantes com representação concreta (calendários, proporções ou tabela editorial).
- **M04 — Produto (`assets/approved/M04.png`)**: fundo preto-vinho profundo, foto real do aparelho
  integrada a grafismos sutis, lista à esquerda e conexões à direita com ícones em âmbar.
- **M05 — Colagem publicitária (`assets/approved/M05.png`)**: papel marfim texturizado com spray
  quente nas bordas, fotografia recortada sobre estrela carmesim + disco rosé, etiqueta inclinada
  com sombra seca, raios gestuais, brilhos desenhados e grifo âmbar único. Olhar voltado ao texto.
- **M06 — Editorial com degradê (`assets/approved/M06.png`)**: faixa superior granulada +
  ilustração autoral integrada e área inferior neutra/papel texturizado.
- **M07 — Mosaico (`assets/approved/M07.png`)**: mosaico assimétrico sobre base escura vinho,
  bloco protagonista, definição sobre papel claro texturizado e sub-blocos diferenciados.
- **M08 — Ilustração Doodle (`assets/approved/M08.png`)**: campo amarelo solar, ilustração autoral
  laranja com contorno branco fino conectada, título preto em itálico, base curva escura com âmbar.

## 6. Modalidade: Carrossel Instrucional Corporativo (nativa desde 1.3.0)

Acione automaticamente quando o usuário pedir carrossel, sequência de peças, treinamento em páginas,
guia operacional, divisão de conteúdo em imagens ou passo a passo ilustrado. Consulte
`references/carrossel.md` e use `scripts/carrossel_componentes.py` + `scripts/carrossel.py`:

- **Direção de arte do conjunto**: defina antes da diagramação conceito central, metáfora visual,
  quantidade ideal de páginas (adaptável ao conteúdo), sequência narrativa, alternância de fundos
  (claro/escuro/quente) e 2–3 elementos gráficos recorrentes da capa levados às páginas internas.
- **8 arquiteturas combináveis (`C01`–`C08`)**: Capa editorial (`A`), Conceito (`B`), Procedimento
  operacional (`C`), Demonstração de sistema (`D`), Comparação (`E`), Tomada de decisão (`F`),
  Alerta e atenção (`G`) e Encerramento (`H`). Sem sequência fixa obrigatória.
- **Paginação e progresso fixos (`render_cabecalho_carrossel`)**: numeração `01/05` + seção no
  **canto superior esquerdo** e indicador de progresso no **canto superior direito** na mesma posição
  em todas as páginas (barra proporcional automática para `> 8` páginas).
- **Títulos e conteúdo**: cada página tem finalidade única e título específico e completo (nunca
  repetir títulos entre telas nem truncar títulos; eliminar redundâncias; dividir em mais telas em
  vez de espremer texto).
- **Capturas de tela (`render_espaco_print`)**: espaços reservados proporcionais com dimensões em
  pixels e camada editável dedicada (`Espaco_Print_Solar` / `Espaco_Print_Sistema`); em capturas
  reais, preservar fidelidade absoluta e proteger dados pessoais.
- **Revisão obrigatória em duas etapas + entregáveis**: auditoria individual (`auditar_peca.py --strict`)
  + revisão coletiva (`carrossel.py validate` + inspeção visual de `prancha-contato.png`) gerando
  PNGs individuais, SVGs editáveis, PDF consolidado, prancha de contato e os dois ZIPs finais.

## 7. Diretrizes estéticas e restrições

**Valorize**: direção de arte autoral, acabamento editorial/publicitário contemporâneo, texturas
granuladas sutis, degradês com profundidade, fotografias recortadas integradas, ilustrações
temáticas originais, tipografia expressiva, continuidade entre páginas e assimetria equilibrada.

**Evite**: aparência genérica de IA, grades repetitivas de cartões, excesso de retângulos
arredondados, fundos brancos chapados, simetria mecânica, ícones decorativos aleatórios, colagens
improvisadas, excesso de brilho/3D, sombras pesadas, repetição de estrutura em todas as páginas e
visual básico de PowerPoint.
