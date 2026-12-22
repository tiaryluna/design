# Playbook de Prompts Visuais (`generate_image`) • Design 1.2.0

Receitas calibradas para produção híbrida no Antigravity usando a ferramenta nativa `generate_image` (zero APIs pagas externas). Sempre passe **1 a 3 referências reais** em `ImagePaths` (`assets/approved/` ou `assets/refs/`) e gere **apenas a camada artística sem texto**, deixando toda tipografia, números, tabelas e logotipos oficiais para o SVG vetorial.

## 1. Regras universais de prompt

1. **Bloqueio absoluto de texto e marcas sintéticas** — inclua em todo prompt:
   > `ABSOLUTELY NO TEXT, NO LETTERS, NO NUMBERS, NO LOGOS, NO WATERMARKS, NO UI FRAMES.`
2. **Reserva explícita de área livre** — informe exatamente qual região deve ficar limpa para tipografia (ex.: `Keep the ENTIRE left 58% completely clean empty warm ivory paper`).
3. **Alinhamento de `AspectRatio`** — gere o recurso na proporção exata em que será encaixado no SVG (`16:9` para faixas horizontais ou hero 1080×608; `4:3` para fundos de painel; `9:16` para fundos verticais de página inteira; `1:1` para ilustrações protagonizadas em blocos quadrados).
4. **Coerência de materialidade** — especifique granulação fina editorial (*subtle fine paper/film grain*), iluminação suave e paleta fiel (`#FBF2DF`, `#180405`, `#C8140C`, `#FF520C`, `#FAB803`), evitando brilho plástico de "imagem genérica de IA".

---

## 2. Receitas por tipo de recurso gráfico

### A. Abertura editorial em papel marfim com colagem (`M05`)
- **Referências (`ImagePaths`)**: `assets/approved/M05.png` (e opcionalmente `assets/approved/M07.png`).
- **Proporção**: `16:9` (funciona tanto para peça horizontal `1920×1080` quanto para o topo `1080×608` da peça vertical).
- **Prompt-modelo**:
  > `Contemporary Brazilian corporate editorial collage artwork matching the exact warm ivory paper texture (#FBF2DF), stippled orange-red spray accent in the upper-right corner, and advertising craft of the M05 reference image. Keep the ENTIRE left 58% of the canvas completely empty, clean warm ivory textured paper with zero elements (reserved for vector typography). On the right 42% ONLY, place [DESCREVER PROTAGONISTA: pessoa recortada com olhar voltado para a esquerda OU mão segurando smartphone + objeto temático contextual] framed by a deep-crimson textured organic 4-point star and a soft blush-pink circle, accented by 2 minimal black hand-drawn thin 4-point sparkles. ABSOLUTELY NO TEXT, NO LETTERS, NO NUMBERS, NO LOGOS, NO UI FRAMES. Clean studio editorial quality, no cartoonish look.`

### B. Fundo editorial escuro vinho texturizado (`M04` / `M07`)
- **Referências (`ImagePaths`)**: `assets/approved/M07.png`, `assets/approved/M04.png`.
- **Proporção**: `16:9` ou `4:3`.
- **Prompt-modelo**:
  > `Minimalist deep dark burgundy-black (#180405 to #290A0C) editorial studio background with very subtle fine tactile film grain and a soft barely-visible warm dark crimson atmospheric glow near the corners. Completely clean, dark, and uniform enough for high-contrast white text and colorful icons placed over it. NO objects, NO shapes, NO lines, NO text, NO icons, NO borders.`

### C. Faixa ou fundo quente granulado vermelho-laranja (`M02` / `M06`)
- **Referências (`ImagePaths`)**: `assets/approved/M02.png` (ou `assets/approved/M06.png`).
- **Proporção**: `16:9`.
- **Prompt-modelo**:
  > `Clean vibrant warm editorial background inspired directly by the textured background of the M02 reference image: rich diagonal gradient from deep crimson red (#C2080E) on the left and bottom-left to luminous warm tangerine orange (#FF5C0A) on the upper-right, with fine authentic tactile paper grain and a subtle smooth darker-red organic diagonal curve on the left side. COMPLETELY EMPTY background only: NO white cards, NO icons, NO text, NO letters, NO shadows, NO borders.`
- **Nota de contraste**: ao colocar texto branco menor que `36 px` sobre a metade direita (laranja), adicione no SVG uma vinheta sutil (`#180405` com opacidade `0.48 → 0`) atrás do cabeçalho para garantir contraste WCAG `>= 4,5:1`.

### D. Ilustração editorial autoral temática (`M06` / `M07`)
- **Referências (`ImagePaths`)**: `assets/approved/M07.png` e `assets/approved/M06.png`.
- **Proporção**: `1:1` ou `4:3`.
- **Prompt-modelo**:
  > `Tactile Brazilian editorial spot illustration in the exact ink-outline, warm paper grain, and colored-pencil/risograph shading style of the folder/magnifying-glass illustrations in the reference images. Subject: [OBJETO CONCRETO DO TEMA, ex.: pasta aberta com planilhas e lápis / boleto com lupa / calendário de vencimento]. Palette restricted to deep crimson red (#C8140C), warm cream paper (#FBF2DF), golden amber (#FAB803), burnt orange (#FF5A0A), and dark espresso ink outlines (#180405). Isolated cleanly on a solid [COR DO BLOCO DE DESTINO, ex.: #D91408 OU #FBF2DF] background so it integrates seamlessly without harsh rectangular edges. ABSOLUTELY NO TEXT, NO NUMBERS, NO LETTERS, NO LOGOS.`

### E. Ilustração Doodle conectada sobre amarelo solar (`M08`)
- **Referências (`ImagePaths`)**: `assets/approved/M08.png`, `assets/refs/25.webp`.
- **Proporção**: `16:9`.
- **Prompt-modelo**:
  > `Vibrant editorial doodle illustration inspired directly by the M08 reference image: luminous solar yellow textured background (#FFDD00 to #FFC700) with custom hand-drawn bold tangerine-orange (#FF6200) themed illustrations of [2 A 3 OBJETOS CONCRETOS DO TEMA] outlined with crisp clean white contours and connected horizontally by a playful continuous white hand-drawn line and minimal white starbursts. Reserve the top 22% completely clean solar yellow for the bold title and keep the bottom 32% clean for a dark curved overlay. ABSOLUTELY NO TEXT, NO NUMBERS, NO LETTERS, NO LOGOS.`

### F. Atmosfera de produto com ondas/grafismos sutis (`M04`)
- **Referências (`ImagePaths`)**: `assets/approved/M04.png`, `assets/refs/13.webp`.
- **Proporção**: `16:9`.
- **Prompt-modelo**:
  > `Deep dark wine-black (#160304 to #3A080C) premium product presentation backdrop with fine grain, a subtle warm amber-orange atmospheric spotlight on the upper-right quadrant, and delicate translucent flowing golden-orange light wave lines behind the right side. Leave the entire left half dark and completely clean for white typography. Leave the upper-right clear to composite a real product photograph on top. NO product devices, NO remotes, NO text, NO logos, NO icons.`

---

## 3. Pós-processamento recomendado antes de embutir no SVG

1. Inspecione visualmente a imagem gerada com `view_file` (descarte e regenere imediatamente se houver letras inventadas, deformações anatômicas ou área de texto invadida).
2. Padronize dimensões e peso com `scripts/tratar_imagem.py` (evitando embutir JPEGs de 4 MB quando `1080 × 608` a qualidade 92 ocupa ~140 KB com nitidez total).
3. Para logotipos institucionais e equipamentos físicos, **nunca** use `generate_image`: consulte `assets/brands/MANIFEST.json`, `assets/products/MANIFEST.json` ou obtenha o ícone oficial via `scripts/tratar_imagem.py --fetch-app-icon`.
