#!/usr/bin/env python3
"""Componentes reutilizáveis de SVG para a modalidade Carrossel Instrucional Corporativo.

Fornece:
- Especificações oficiais dos 4 formatos independentes (16:9, 9:16, 4:5, 1:1).
- Componente unificado de cabeçalho de carrossel (paginação 01/05 no topo esquerdo +
  seção ao lado + indicador de progresso no topo direito, com barra proporcional
  automática para sequências > 8 páginas).
- Componente editável de espaço reservado para captura de tela (camada dedicada,
  dimensões exatas em pixels, moldura integrada ao tema claro ou escuro).
- Assinaturas gráficas de continuidade editorial (brilhos de 4 pontas, raios gestuais,
  grifo âmbar, acento sutil de borda rasgada/quente).
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
from html import escape
from pathlib import Path


@dataclass(frozen=True)
class FormatoCarrossel:
    codigo: str
    nome: str
    largura: int
    altura: int
    margem_x: int
    margem_y: int
    topo_pill_y: int
    pill_w: int
    pill_h: int
    titulo_y: int
    titulo_size: int
    corpo_size: int


FORMATOS: dict[str, FormatoCarrossel] = {
    "16:9": FormatoCarrossel(
        codigo="16:9",
        nome="Horizontal 16:9",
        largura=1920,
        altura=1080,
        margem_x=96,
        margem_y=64,
        topo_pill_y=64,
        pill_w=112,
        pill_h=44,
        titulo_y=198,
        titulo_size=92,
        corpo_size=26,
    ),
    "9:16": FormatoCarrossel(
        codigo="9:16",
        nome="Vertical 9:16",
        largura=1080,
        altura=1920,
        margem_x=72,
        margem_y=96,
        topo_pill_y=96,
        pill_w=112,
        pill_h=44,
        titulo_y=232,
        titulo_size=82,
        corpo_size=28,
    ),
    "4:5": FormatoCarrossel(
        codigo="4:5",
        nome="Retrato 4:5",
        largura=1080,
        altura=1350,
        margem_x=64,
        margem_y=72,
        topo_pill_y=72,
        pill_w=108,
        pill_h=42,
        titulo_y=198,
        titulo_size=74,
        corpo_size=25,
    ),
    "1:1": FormatoCarrossel(
        codigo="1:1",
        nome="Quadrado 1:1",
        largura=1080,
        altura=1080,
        margem_x=64,
        margem_y=64,
        topo_pill_y=64,
        pill_w=108,
        pill_h=42,
        titulo_y=186,
        titulo_size=70,
        corpo_size=24,
    ),
}

TIPOS_PAGINA: dict[str, str] = {
    "A": "Capa editorial",
    "B": "Conceito e contextualização",
    "C": "Procedimento operacional",
    "D": "Demonstração de sistema",
    "E": "Comparação",
    "F": "Tomada de decisão",
    "G": "Alerta e atenção",
    "H": "Encerramento",
}


def obter_formato(codigo: str) -> FormatoCarrossel:
    if codigo not in FORMATOS:
        validos = ", ".join(FORMATOS.keys())
        raise ValueError(f"Formato inválido '{codigo}'. Use um de: {validos}.")
    return FORMATOS[codigo]


def imagem_data_uri(caminho: Path) -> str:
    ext = caminho.suffix.lower()
    mime = "image/png" if ext == ".png" else ("image/webp" if ext == ".webp" else "image/jpeg")
    b64 = base64.b64encode(caminho.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def formatar_paginacao(pagina: int, total: int) -> str:
    if pagina < 1 or total < 1 or pagina > total:
        raise ValueError(f"Paginação inválida: {pagina}/{total}.")
    digitos = max(2, len(str(total)))
    return f"{pagina:0{digitos}d}/{total:0{digitos}d}"


def render_cabecalho_carrossel(
    pagina: int,
    total: int,
    secao: str,
    formato: str = "16:9",
    tema: str = "escuro",
    pill_estilo: str = "auto",
    progress_backdrop: bool = False,
) -> tuple[str, str]:
    """Retorna `(elementos_svg, tipografia_svg)` para paginação + barra de progresso.

    - Paginação (`01/05`) + seção: sempre no canto superior esquerdo (`x=margem_x`, `y=topo_pill_y`).
    - Indicador de progresso: sempre no canto superior direito (`x_end=largura-margem_x`,
      centralizado verticalmente na mesma linha da paginação).
    - Para `total <= 8`: segmentos individuais (atual destacado, anteriores preenchidos, futuros atenuados).
    - Para `total > 8`: barra de progresso proporcional contínua.
    """
    fmt = obter_formato(formato)
    x_left = fmt.margem_x
    y_top = fmt.topo_pill_y
    pill_w = fmt.pill_w
    pill_h = fmt.pill_h
    y_mid = y_top + pill_h // 2
    x_right = fmt.largura - fmt.margem_x
    codigo_pag = formatar_paginacao(pagina, total)

    # Paleta do pill e da seção conforme tema do topo
    if tema == "claro":
        pill_bg = "#180405"
        pill_fg = "#FAB803"
        sec_fg = "#9E0B09"
        prog_active = "#D21010"
        prog_done = "#180405"
        prog_done_op = "0.55"
        prog_todo = "#180405"
        prog_todo_op = "0.20"
    elif tema == "quente":
        pill_bg = "#180405"
        pill_fg = "#FAB803"
        sec_fg = "#FFFFFF"
        prog_active = "#FAB803"
        prog_done = "#FFFFFF"
        prog_done_op = "0.85"
        prog_todo = "#FFFFFF"
        prog_todo_op = "0.28"
    else:  # escuro (vinho profundo)
        pill_bg = "#C8140C"
        pill_fg = "#FFFFFF"
        sec_fg = "#FAB803"
        prog_active = "#FAB803"
        prog_done = "#FFFFFF"
        prog_done_op = "0.78"
        prog_todo = "#FFFFFF"
        prog_todo_op = "0.24"

    if pill_estilo == "ambar":
        pill_bg = "#FAB803"
        pill_fg = "#180405"
    elif pill_estilo == "vermelho":
        pill_bg = "#C8140C"
        pill_fg = "#FFFFFF"
    elif pill_estilo == "vinho":
        pill_bg = "#180405"
        pill_fg = "#FAB803"

    # Se o progresso ficar sobre spray/ilustração no canto superior direito,
    # envolve em cápsula escura elegante garantindo contraste perfeito.
    if progress_backdrop:
        prog_active = "#FAB803"
        prog_done = "#FFFFFF"
        prog_done_op = "0.82"
        prog_todo = "#FFFFFF"
        prog_todo_op = "0.28"

    bar_h = 8
    bar_y = y_mid - bar_h // 2

    prog_shapes: list[str] = []
    if total <= 8:
        seg_w = 34 if fmt.largura >= 1600 else 26
        gap = 10 if fmt.largura >= 1600 else 8
        total_w = total * seg_w + (total - 1) * gap
        px0 = x_right - total_w
        if progress_backdrop:
            pad_x, pad_y = 18, 12
            prog_shapes.append(
                f'      <rect x="{px0 - pad_x}" y="{bar_y - pad_y}" '
                f'width="{total_w + 2 * pad_x}" height="{bar_h + 2 * pad_y}" '
                f'rx="{(bar_h + 2 * pad_y) // 2}" fill="#180405" fill-opacity="0.78"/>'
            )
        for i in range(1, total + 1):
            sx = px0 + (i - 1) * (seg_w + gap)
            if i == pagina:
                fill, op = prog_active, "1"
            elif i < pagina:
                fill, op = prog_done, prog_done_op
            else:
                fill, op = prog_todo, prog_todo_op
            prog_shapes.append(
                f'      <rect x="{sx}" y="{bar_y}" width="{seg_w}" height="{bar_h}" '
                f'rx="4" fill="{fill}" fill-opacity="{op}"/>'
            )
    else:
        # Barra de progresso proporcional contínua para sequências extensas (> 8 páginas)
        track_w = 240 if fmt.largura >= 1600 else 180
        fill_w = max(16, int(round(track_w * (pagina / total))))
        px0 = x_right - track_w
        if progress_backdrop:
            pad_x, pad_y = 18, 12
            prog_shapes.append(
                f'      <rect x="{px0 - pad_x}" y="{bar_y - pad_y}" '
                f'width="{track_w + 2 * pad_x}" height="{bar_h + 2 * pad_y}" '
                f'rx="{(bar_h + 2 * pad_y) // 2}" fill="#180405" fill-opacity="0.78"/>'
            )
        prog_shapes.append(
            f'      <rect x="{px0}" y="{bar_y}" width="{track_w}" height="{bar_h}" '
            f'rx="4" fill="{prog_todo}" fill-opacity="{prog_todo_op}"/>'
        )
        prog_shapes.append(
            f'      <rect x="{px0}" y="{bar_y}" width="{fill_w}" height="{bar_h}" '
            f'rx="4" fill="{prog_active}"/>'
        )

    elems = f'''    <g data-carousel-role="pagination" data-x="{x_left}" data-y="{y_top}" data-page="{codigo_pag}">
      <rect x="{x_left}" y="{y_top}" width="{pill_w}" height="{pill_h}" rx="{pill_h // 2}" fill="{pill_bg}"/>
    </g>
    <g data-carousel-role="progress" data-x="{px0}" data-x-end="{x_right}" data-y="{bar_y}" data-mode="{"proportional" if total > 8 else "segmented"}" data-page="{pagina}" data-total="{total}">
{chr(10).join(prog_shapes)}
    </g>'''

    pill_text_x = x_left + pill_w // 2
    pill_text_y = y_top + int(pill_h * 0.69)
    sec_x = x_left + pill_w + 20
    sec_font = 22 if fmt.largura >= 1600 else 20

    typo = f'''    <text x="{pill_text_x}" y="{pill_text_y}" text-anchor="middle" font-family="Barlow Condensed" font-weight="700" font-size="27" fill="{pill_fg}" letter-spacing="1.4" data-carousel-role="page-number">{escape(codigo_pag)}</text>
    <text x="{sec_x}" y="{pill_text_y}" font-family="Roboto" font-weight="700" font-size="{sec_font}" fill="{sec_fg}" letter-spacing="2.0" data-carousel-role="section-label">{escape(secao)}</text>'''

    return elems, typo


def render_espaco_print(
    x: int,
    y: int,
    w: int,
    h: int,
    barra_titulo: str,
    orientacao_linha1: str,
    orientacao_linha2: str = "",
    sobre_fundo_escuro: bool = True,
    layer_label: str = "Espaco_Print_Solar",
    titulo_interno: str = "ESPAÇO RESERVADO PARA PRINT DO SISTEMA",
) -> str:
    """Camada editável e autocontida para inserção posterior de captura de tela."""
    bar_h = 54
    pad = 24
    ix = x + pad
    iy = y + bar_h + pad
    iw = w - 2 * pad
    ih = h - bar_h - 2 * pad
    cx = ix + iw // 2
    cy = iy + ih // 2

    if sobre_fundo_escuro:
        shell_fill = "#FAF3E8"
        shell_stroke = "#FFFFFF"
        shell_stroke_op = "0.18"
        shadow = ""
        bar_fill = "#2C0D0F"
        inner_fill = "#F3E8D8"
        dash_color = "#B89D82"
        corner_color = "#C8140C"
        icon_color = "#B50C0A"
        title_color = "#3A1919"
        sub_color = "#5E3F3B"
    else:
        shell_fill = "#FFFFFF"
        shell_stroke = "#180405"
        shell_stroke_op = "1"
        shadow = (
            f'    <rect x="{x + 8}" y="{y + 8}" width="{w}" height="{h}" '
            f'rx="24" fill="#180405" fill-opacity="0.92"/>'
        )
        bar_fill = "#180405"
        inner_fill = "#F9F3EA"
        dash_color = "#C4A88B"
        corner_color = "#C8140C"
        icon_color = "#C8140C"
        title_color = "#2C1212"
        sub_color = "#5B3D38"

    cl = 26
    corners = f'''    <path d="M {ix+14} {iy+14+cl} L {ix+14} {iy+14} L {ix+14+cl} {iy+14}" fill="none" stroke="{corner_color}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M {ix+iw-14-cl} {iy+14} L {ix+iw-14} {iy+14} L {ix+iw-14} {iy+14+cl}" fill="none" stroke="{corner_color}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M {ix+14} {iy+ih-14-cl} L {ix+14} {iy+ih-14} L {ix+14+cl} {iy+ih-14}" fill="none" stroke="{corner_color}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M {ix+iw-14-cl} {iy+ih-14} L {ix+iw-14} {iy+ih-14} L {ix+iw-14} {iy+ih-14-cl}" fill="none" stroke="{corner_color}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'''

    clip_id = f"clip-print-{x}-{y}-{w}"
    linha2_svg = (
        f'\n    <text x="{cx}" y="{cy + 98}" text-anchor="middle" font-family="Roboto" font-weight="700" font-size="24" fill="{icon_color}">{escape(orientacao_linha2)}</text>'
        if orientacao_linha2
        else ""
    )

    return f'''  <g id="layer-print-sistema" inkscape:groupmode="layer" inkscape:label="{escape(layer_label)}" data-carousel-role="screenshot-slot" data-slot-width="{iw}" data-slot-height="{ih}">
    <defs>
      <clipPath id="{clip_id}">
        <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24"/>
      </clipPath>
    </defs>
{shadow}
    <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24" fill="{shell_fill}" stroke="{shell_stroke}" stroke-width="3" stroke-opacity="{shell_stroke_op}"/>
    <g clip-path="url(#{clip_id})">
      <rect x="{x}" y="{y}" width="{w}" height="{bar_h}" fill="{bar_fill}"/>
      <circle cx="{x + 30}" cy="{y + 27}" r="6.5" fill="#E03124"/>
      <circle cx="{x + 52}" cy="{y + 27}" r="6.5" fill="#FAB803"/>
      <circle cx="{x + 74}" cy="{y + 27}" r="6.5" fill="#47B881"/>
      <text x="{x + 100}" y="{y + 34}" font-family="Roboto" font-weight="700" font-size="20" fill="#FFF4E3" letter-spacing="1.0">{escape(barra_titulo)}</text>
      <text x="{x + w - 26}" y="{y + 34}" text-anchor="end" font-family="Roboto" font-weight="400" font-size="20" fill="#FAB803">{iw} × {ih} px</text>
    </g>
    <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="16" fill="{inner_fill}" stroke="{dash_color}" stroke-width="3" stroke-dasharray="14 10"/>
{corners}
    <g transform="translate({cx - 46}, {cy - 98})">
      <rect x="6" y="10" width="80" height="56" rx="10" fill="none" stroke="{icon_color}" stroke-width="4.5"/>
      <line x1="6" y1="26" x2="86" y2="26" stroke="{icon_color}" stroke-width="3.5"/>
      <circle cx="19" cy="18" r="2.5" fill="{icon_color}"/>
      <circle cx="29" cy="18" r="2.5" fill="{icon_color}"/>
      <path d="M 22 56 L 38 40 L 50 50 L 60 42 L 72 56" fill="none" stroke="{icon_color}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="66" cy="35" r="4" fill="#FAB803"/>
      <line x1="34" y1="76" x2="58" y2="76" stroke="{icon_color}" stroke-width="4.5" stroke-linecap="round"/>
      <line x1="46" y1="66" x2="46" y2="76" stroke="{icon_color}" stroke-width="4.5" stroke-linecap="round"/>
    </g>
    <text x="{cx}" y="{cy + 26}" text-anchor="middle" font-family="Barlow Condensed" font-weight="700" font-size="38" fill="{title_color}" letter-spacing="0.4">{escape(titulo_interno)}</text>
    <text x="{cx}" y="{cy + 66}" text-anchor="middle" font-family="Roboto" font-weight="400" font-size="24" fill="{sub_color}">{escape(orientacao_linha1)}</text>{linha2_svg}
  </g>'''


def render_brilho_editorial(
    cx: float,
    cy: float,
    raio: float = 20.0,
    cor: str = "#180405",
    stroke_width: float = 2.6,
    opacidade: float = 0.85,
) -> str:
    """Estrela editorial de 4 pontas desenhada (assinatura recorrente da capa M05)."""
    r = raio
    q = r * 0.22
    d = (
        f"M {cx:.1f} {cy - r:.1f} "
        f"Q {cx + q:.1f} {cy - q:.1f} {cx + r:.1f} {cy:.1f} "
        f"Q {cx + q:.1f} {cy + q:.1f} {cx:.1f} {cy + r:.1f} "
        f"Q {cx - q:.1f} {cy + q:.1f} {cx - r:.1f} {cy:.1f} "
        f"Q {cx - q:.1f} {cy - q:.1f} {cx:.1f} {cy - r:.1f} Z"
    )
    return (
        f'    <path d="{d}" fill="none" stroke="{cor}" stroke-width="{stroke_width:.1f}" '
        f'stroke-linejoin="round" stroke-opacity="{opacidade:.2f}"/>'
    )


def render_raios_gestuais(
    x: float,
    y: float,
    cor: str = "#FF6A00",
    escala: float = 1.0,
    espelhado: bool = False,
) -> str:
    """Três traços gestuais expressivos (assinatura M05) para ancorar destaques."""
    sx = -escala if espelhado else escala
    return (
        f'    <g transform="translate({x:.1f}, {y:.1f}) scale({sx:.2f}, {escala:.2f})" '
        f'stroke="{cor}" stroke-width="8" stroke-linecap="round">\n'
        f'      <line x1="0" y1="0" x2="24" y2="-20"/>\n'
        f'      <line x1="6" y1="26" x2="38" y2="18"/>\n'
        f'      <line x1="2" y1="54" x2="30" y2="64"/>\n'
        f'    </g>'
    )


def render_acento_rasgo_canto(
    formato: str = "16:9",
    canto: str = "inferior-esquerdo",
    opacidade: float = 0.92,
) -> str:
    """Pequeno acento gráfico em papel rasgado vermelho/laranja conectando a capa às páginas internas."""
    fmt = obter_formato(formato)
    w, h = fmt.largura, fmt.altura
    if canto == "inferior-direito":
        return (
            f'    <g opacity="{opacidade:.2f}" data-carousel-role="art-continuity">\n'
            f'      <path d="M {w - 290} {h} L {w - 235} {h - 14} L {w - 170} {h - 28} L {w - 92} {h - 46} L {w} {h - 68} L {w} {h} Z" fill="#FF6200"/>\n'
            f'      <path d="M {w - 230} {h} L {w - 156} {h - 18} L {w - 76} {h - 34} L {w} {h - 52} L {w} {h} Z" fill="#C8140C"/>\n'
            f'    </g>'
        )
    return (
        f'    <g opacity="{opacidade:.2f}" data-carousel-role="art-continuity">\n'
        f'      <path d="M 0 {h - 62} L 92 {h - 42} L 176 {h - 24} L 260 {h - 10} L 312 {h} L 0 {h} Z" fill="#FF6200"/>\n'
        f'      <path d="M 0 {h - 46} L 78 {h - 28} L 164 {h - 14} L 238 {h} L 0 {h} Z" fill="#C8140C"/>\n'
        f'    </g>'
    )


def montar_svg_carrossel(
    titulo_doc: str,
    formato: str,
    defs: str,
    camadas: str,
    pagina: int,
    total: int,
    tipo_pagina: str,
    titulo_pagina: str,
    tema_fundo: str,
) -> str:
    """Envolve as camadas em um documento SVG padronizado com metadados de carrossel."""
    fmt = obter_formato(formato)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg"\n'
        '     xmlns:xlink="http://www.w3.org/1999/xlink"\n'
        '     xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"\n'
        f'     viewBox="0 0 {fmt.largura} {fmt.altura}" width="{fmt.largura}" height="{fmt.altura}"\n'
        f'     data-carousel-format="{fmt.codigo}"\n'
        f'     data-carousel-page="{pagina}"\n'
        f'     data-carousel-total="{total}"\n'
        f'     data-carousel-type="{escape(tipo_pagina)}"\n'
        f'     data-carousel-title="{escape(titulo_pagina)}"\n'
        f'     data-carousel-theme="{escape(tema_fundo)}">\n'
        f'  <title>{escape(titulo_doc)}</title>\n'
        '  <defs>\n'
        f'{defs}\n'
        '  </defs>\n'
        f'{camadas}\n'
        '</svg>\n'
    )
