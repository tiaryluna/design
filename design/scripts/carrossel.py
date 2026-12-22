#!/usr/bin/env python3
"""Motor oficial da modalidade Carrossel Instrucional Corporativo • Design 1.3.0.

Subcomandos:
- storyboard-template : Gera um arquivo storyboard.json estruturado para direção de arte.
- validate-storyboard : Valida um storyboard.json (tipos A..H, títulos únicos/completos, ritmo).
- validate            : Valida um conjunto de SVGs/PNGs (revisão coletiva + individual).
- contact-sheet       : Gera prancha de contato visual com todas as páginas do carrossel.
- export-pdf          : Consolida todos os PNGs em um único PDF multi-página.
- build-batch         : Pipeline completo: embutir fontes OFL -> PNG -> revisão individual
                        e coletiva -> prancha de contato -> PDF consolidado -> pacote ZIP.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from carrossel_componentes import FORMATOS, TIPOS_PAGINA, formatar_paginacao  # noqa: E402

SVG_NS = "http://www.w3.org/2000/svg"
INCOMPLETE_ENDINGS = (
    "quando houver",
    "quando ocorrer",
    "quando existir",
    "como fazer para",
    "o que fazer quando",
    "para",
    "sobre",
    "com",
    "de",
    "da",
    "do",
    "em",
    "no",
    "na",
    "ao",
    "e",
    "ou",
)


@dataclass
class IssueCarrossel:
    severity: str  # ERROR | WARN
    code: str
    message: str
    slides: list[str]


def _load_font(bold: bool = False, size: int = 24, condensed: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    fonts_dir = SKILL_DIR / "assets" / "fonts"
    if condensed:
        candidates = [
            fonts_dir / "barlow-condensed" / "BarlowCondensed_700Bold.ttf",
            fonts_dir / "roboto" / "Roboto_700Bold.ttf",
        ]
    elif bold:
        candidates = [
            fonts_dir / "roboto" / "Roboto_700Bold.ttf",
            fonts_dir / "barlow-condensed" / "BarlowCondensed_700Bold.ttf",
        ]
    else:
        candidates = [
            fonts_dir / "roboto" / "Roboto_400Regular.ttf",
            fonts_dir / "barlow-condensed" / "BarlowCondensed_400Regular.ttf",
        ]
    for p in candidates:
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    for p in sorted(fonts_dir.rglob("*.ttf")):
        return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


def _normalize_title(text: str) -> str:
    clean = re.sub(r"\s+", " ", text.strip()).lower()
    clean = re.sub(r"[?!.:;•—–-]+$", "", clean).strip()
    return clean


def _is_incomplete_title(title: str) -> bool:
    norm = _normalize_title(title)
    if len(norm) < 4:
        return True
    for suffix in INCOMPLETE_ENDINGS:
        if norm == suffix or norm.endswith(" " + suffix):
            return True
    return False


def cmd_storyboard_template(args: argparse.Namespace) -> int:
    if args.formato not in FORMATOS:
        print(f"Erro: formato inválido '{args.formato}'. Opções: {', '.join(FORMATOS)}", file=sys.stderr)
        return 2
    n = max(2, args.paginas)
    sequencia_padrao = ["A", "B", "C", "D", "H"] if n == 5 else (["A"] + ["B"] * (n - 2) + ["H"])
    temas_padrao = ["claro", "quente-claro", "escuro", "quente-claro", "escuro"]

    paginas = []
    for idx in range(1, n + 1):
        tipo = sequencia_padrao[idx - 1] if idx - 1 < len(sequencia_padrao) else ("H" if idx == n else "C")
        tema = temas_padrao[(idx - 1) % len(temas_padrao)]
        paginas.append(
            {
                "numero": idx,
                "codigo": formatar_paginacao(idx, n),
                "tipo": tipo,
                "tipo_nome": TIPOS_PAGINA[tipo],
                "secao": "SEÇÃO DA PÁGINA",
                "titulo": f"Título específico da página {idx:02d}",
                "objetivo": "Descreva a finalidade única desta página.",
                "tema_fundo": tema,
                "espaco_print": tipo == "D",
                "elementos_continuidade": ["brilhos-editoriais", "grifo-ambar"],
            }
        )

    fmt = FORMATOS[args.formato]
    storyboard = {
        "modalidade": "Carrossel Instrucional Corporativo",
        "versao_schema": "1.3.0",
        "slug": args.slug,
        "formato": args.formato,
        "dimensoes": [fmt.largura, fmt.altura],
        "direcao_arte": {
            "conceito_central": "Definir conceito editorial unificador da série",
            "metafora_visual": "Definir metáfora concreta ligada ao tema",
            "publico_alvo": "Equipe operacional / atendimento",
            "objetivo_aprendizagem": "O que o leitor deve compreender, conferir e executar",
            "paleta": ["#180405", "#C8140C", "#FF520C", "#FAB803", "#FBF2DF", "#FFFFFF"],
            "tipografia": {"titulos": "Barlow Condensed Bold/Italic", "corpo": "Roboto Regular/Bold"},
            "linguagem_ilustracao": "Editorial tátil com nanquim escuro, papel creme e granulação sutil",
            "elementos_recorrentes": [
                "brilhos-4-pontas",
                "grifo-ambar",
                "raios-gestuais",
                "acento-papel-rasgado",
            ],
            "ritmo_visual": "Alternância claro/escuro com variação lateral do protagonista/print",
        },
        "paginas": paginas,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(storyboard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Storyboard gerado em: {args.out} ({n} páginas, formato {args.formato})")
    return 0


def cmd_validate_storyboard(args: argparse.Namespace) -> int:
    data = json.loads(args.storyboard.read_text(encoding="utf-8"))
    issues: list[IssueCarrossel] = []

    fmt = data.get("formato")
    if fmt not in FORMATOS:
        issues.append(IssueCarrossel("ERROR", "INVALID_FORMAT", f"Formato '{fmt}' não suportado.", []))

    da = data.get("direcao_arte", {})
    for campo in ("conceito_central", "metafora_visual", "publico_alvo", "objetivo_aprendizagem"):
        if not str(da.get(campo, "")).strip():
            issues.append(IssueCarrossel("ERROR", "MISSING_ART_DIRECTION", f"Campo obrigatório ausente em direcao_arte: '{campo}'.", []))

    paginas = data.get("paginas", [])
    if len(paginas) < 2:
        issues.append(IssueCarrossel("ERROR", "TOO_FEW_PAGES", "Carrossel precisa de pelo menos 2 páginas.", []))

    seen_titles: dict[str, list[str]] = {}
    themes: list[str] = []
    for i, pg in enumerate(paginas, start=1):
        code = pg.get("codigo", f"{i:02d}/{len(paginas):02d}")
        tipo = pg.get("tipo", "")
        if tipo not in TIPOS_PAGINA:
            issues.append(IssueCarrossel("ERROR", "INVALID_PAGE_TYPE", f"Tipo de página inválido '{tipo}' em {code}.", [code]))
        titulo = str(pg.get("titulo", "")).strip()
        if not titulo:
            issues.append(IssueCarrossel("ERROR", "EMPTY_TITLE", f"Página {code} sem título.", [code]))
        else:
            norm = _normalize_title(titulo)
            seen_titles.setdefault(norm, []).append(code)
            if _is_incomplete_title(titulo):
                issues.append(IssueCarrossel("ERROR", "INCOMPLETE_TITLE", f"Título possivelmente incompleto em {code}: '{titulo}'.", [code]))
        themes.append(str(pg.get("tema_fundo", "")).strip().lower())

    for norm, slides in seen_titles.items():
        if len(slides) > 1:
            issues.append(IssueCarrossel("ERROR", "DUPLICATE_SLIDE_TITLE", f"Título repetido nas páginas {', '.join(slides)}: '{norm}'.", slides))

    if len(paginas) >= 3 and len(set(themes)) == 1:
        issues.append(IssueCarrossel("WARN", "MONOTONOUS_RHYTHM", "Todas as páginas usam o mesmo tema_fundo; recomenda-se alternância de ritmo visual.", []))

    errors = [x for x in issues if x.severity == "ERROR"]
    status = "FAIL" if errors else ("WARN" if issues else "OK")
    print(f"[{status}] Storyboard {args.storyboard.name} | {len(paginas)} páginas | formato={fmt}")
    for it in issues:
        print(f"  - [{it.severity}] {it.code}: {it.message}")
    return 1 if errors or (args.strict and issues) else 0


def _parse_svg_meta(svg_path: Path) -> dict:
    tree = ET.parse(svg_path)
    root = tree.getroot()
    vb = root.attrib.get("viewBox", "")
    parts = [float(p) for p in re.split(r"[\s,]+", vb.strip()) if p]
    width = int(round(parts[2])) if len(parts) == 4 else int(float(root.attrib.get("width", "0") or 0))
    height = int(round(parts[3])) if len(parts) == 4 else int(float(root.attrib.get("height", "0") or 0))

    meta: dict = {
        "file": svg_path.name,
        "width": width,
        "height": height,
        "format": root.attrib.get("data-carousel-format", ""),
        "page": root.attrib.get("data-carousel-page", ""),
        "total": root.attrib.get("data-carousel-total", ""),
        "type": root.attrib.get("data-carousel-type", ""),
        "title": root.attrib.get("data-carousel-title", ""),
        "theme": root.attrib.get("data-carousel-theme", ""),
        "pagination_pos": None,
        "pagination_text": "",
        "progress_pos": None,
        "progress_mode": "",
        "screenshot_slots": 0,
        "fonts": set(),
    }

    max_font = 0.0
    fallback_title = ""

    for elem in root.iter():
        role = elem.attrib.get("data-carousel-role", "")
        if role == "pagination":
            meta["pagination_pos"] = (
                float(elem.attrib.get("data-x", "0")),
                float(elem.attrib.get("data-y", "0")),
            )
            meta["pagination_text"] = elem.attrib.get("data-page", "")
        elif role == "progress":
            meta["progress_pos"] = (
                float(elem.attrib.get("data-x-end", elem.attrib.get("data-x", "0"))),
                float(elem.attrib.get("data-y", "0")),
            )
            meta["progress_mode"] = elem.attrib.get("data-mode", "")
        elif role == "page-number" and not meta["pagination_text"]:
            meta["pagination_text"] = "".join(elem.itertext()).strip()
        elif role == "screenshot-slot":
            meta["screenshot_slots"] += 1

        tag = elem.tag.split("}")[-1]
        if tag == "text":
            ff = elem.attrib.get("font-family", "").strip().strip("'\"")
            if ff:
                meta["fonts"].add(ff.split(",")[0].strip())
            try:
                fs = float(elem.attrib.get("font-size", "0").replace("px", ""))
            except ValueError:
                fs = 0.0
            txt = " ".join("".join(elem.itertext()).split())
            if fs > max_font and len(txt) >= 5 and not re.match(r"^\d{2}/\d{2}$", txt):
                max_font = fs
                fallback_title = txt

    if not meta["title"]:
        meta["title"] = fallback_title
    meta["fonts"] = sorted(meta["fonts"])
    return meta


def validate_carousel_dir(
    svg_dir: Path,
    png_dir: Path | None = None,
    strict: bool = False,
    run_individual: bool = True,
) -> tuple[int, dict]:
    svgs = sorted(svg_dir.glob("*.svg"))
    issues: list[IssueCarrossel] = []
    if not svgs:
        return 2, {"status": "ERROR", "message": f"Nenhum SVG encontrado em {svg_dir}"}

    metas = [_parse_svg_meta(p) for p in svgs]
    total = len(metas)

    # 1. Consistência de dimensões
    dims = {(m["width"], m["height"]) for m in metas}
    if len(dims) > 1:
        issues.append(
            IssueCarrossel(
                "ERROR",
                "INCONSISTENT_DIMENSIONS",
                f"Dimensões divergentes no carrossel: {sorted(dims)}.",
                [m["file"] for m in metas],
            )
        )

    w0, h0 = metas[0]["width"], metas[0]["height"]

    # 2. Paginação sequencial + consistência de posição (topo esquerdo)
    pag_positions: list[tuple[str, float, float]] = []
    prog_positions: list[tuple[str, float, float]] = []
    seen_titles: dict[str, list[str]] = {}
    themes: set[str] = set()
    fonts_ref = set(metas[0]["fonts"])

    for idx, m in enumerate(metas, start=1):
        expected_code = formatar_paginacao(idx, total)
        if m["pagination_text"] and m["pagination_text"] != expected_code:
            issues.append(
                IssueCarrossel(
                    "ERROR",
                    "WRONG_PAGINATION_SEQUENCE",
                    f"{m['file']} exibe paginação '{m['pagination_text']}' em vez de '{expected_code}'.",
                    [m["file"]],
                )
            )
        elif not m["pagination_text"]:
            issues.append(
                IssueCarrossel(
                    "WARN",
                    "MISSING_PAGINATION_META",
                    f"{m['file']} não declara metadado data-carousel-role='pagination'.",
                    [m["file"]],
                )
            )

        if m["pagination_pos"] is not None:
            px, py = m["pagination_pos"]
            pag_positions.append((m["file"], px, py))
            if px > w0 * 0.35 or py > h0 * 0.25:
                issues.append(
                    IssueCarrossel(
                        "ERROR",
                        "PAGINATION_NOT_TOP_LEFT",
                        f"Paginação fora do canto superior esquerdo em {m['file']} (x={px:.0f}, y={py:.0f}).",
                        [m["file"]],
                    )
                )

        if m["progress_pos"] is not None:
            rx, ry = m["progress_pos"]
            prog_positions.append((m["file"], rx, ry))
            if rx < w0 * 0.65 or ry > h0 * 0.25:
                issues.append(
                    IssueCarrossel(
                        "ERROR",
                        "PROGRESS_NOT_TOP_RIGHT",
                        f"Indicador de progresso fora do canto superior direito em {m['file']} (x_end={rx:.0f}, y={ry:.0f}).",
                        [m["file"]],
                    )
                )
            if total > 8 and m["progress_mode"] != "proportional":
                issues.append(
                    IssueCarrossel(
                        "WARN",
                        "PROGRESS_MODE_LONG_SERIES",
                        f"Série com {total} páginas deve usar barra proporcional em {m['file']}.",
                        [m["file"]],
                    )
                )
        else:
            issues.append(
                IssueCarrossel(
                    "WARN",
                    "MISSING_PROGRESS_META",
                    f"{m['file']} não declara indicador de progresso padronizado (data-carousel-role='progress').",
                    [m["file"]],
                )
            )

        # 3. Títulos únicos e completos
        title = m["title"].strip()
        if not title:
            issues.append(IssueCarrossel("ERROR", "EMPTY_TITLE", f"{m['file']} sem título identificável.", [m["file"]]))
        else:
            norm = _normalize_title(title)
            seen_titles.setdefault(norm, []).append(m["file"])
            if _is_incomplete_title(title):
                issues.append(
                    IssueCarrossel(
                        "ERROR",
                        "INCOMPLETE_TITLE",
                        f"Título incompleto detectado em {m['file']}: '{title}'.",
                        [m["file"]],
                    )
                )

        if m["theme"]:
            themes.add(m["theme"])

        if set(m["fonts"]) != fonts_ref:
            issues.append(
                IssueCarrossel(
                    "WARN",
                    "INCONSISTENT_FONTS",
                    f"Famílias tipográficas divergentes em {m['file']}: {m['fonts']} vs {sorted(fonts_ref)}.",
                    [m["file"]],
                )
            )

    # 4. Tolerância geométrica (<= 4 px) entre páginas para paginação e progresso
    if len(pag_positions) >= 2:
        xs = [p[1] for p in pag_positions]
        ys = [p[2] for p in pag_positions]
        if (max(xs) - min(xs)) > 4.0 or (max(ys) - min(ys)) > 4.0:
            issues.append(
                IssueCarrossel(
                    "ERROR",
                    "INCONSISTENT_PAGINATION_POS",
                    f"Posição da paginação varia entre páginas: x=[{min(xs):.0f}..{max(xs):.0f}], y=[{min(ys):.0f}..{max(ys):.0f}].",
                    [p[0] for p in pag_positions],
                )
            )

    if len(prog_positions) >= 2:
        xs = [p[1] for p in prog_positions]
        ys = [p[2] for p in prog_positions]
        if (max(xs) - min(xs)) > 4.0 or (max(ys) - min(ys)) > 4.0:
            issues.append(
                IssueCarrossel(
                    "ERROR",
                    "INCONSISTENT_PROGRESS_POS",
                    f"Posição do indicador de progresso varia entre páginas: x_end=[{min(xs):.0f}..{max(xs):.0f}], y=[{min(ys):.0f}..{max(ys):.0f}].",
                    [p[0] for p in prog_positions],
                )
            )

    # 5. Títulos duplicados
    for norm, files in seen_titles.items():
        if len(files) > 1:
            issues.append(
                IssueCarrossel(
                    "ERROR",
                    "DUPLICATE_SLIDE_TITLE",
                    f"Título repetido em {len(files)} páginas ({', '.join(files)}): '{norm}'.",
                    files,
                )
            )

    # 6. Alternância de ritmo
    if total >= 3 and len(themes) == 1:
        issues.append(
            IssueCarrossel(
                "WARN",
                "MONOTONOUS_THEME",
                f"Todas as {total} páginas usam o mesmo tema de fundo ('{next(iter(themes))}'). Considere alternância visual.",
                [m["file"] for m in metas],
            )
        )

    # 7. Revisão individual via auditar_peca.py
    individual_results = []
    if run_individual:
        auditor = SCRIPT_DIR / "auditar_peca.py"
        for svg in svgs:
            cmd = [sys.executable, str(auditor), str(svg), "--json"]
            if png_dir is not None:
                cand_png = png_dir / f"{svg.stem}.png"
                if cand_png.exists():
                    cmd += ["--png", str(cand_png)]
            if strict:
                cmd.append("--strict")
            proc = subprocess.run(cmd, capture_output=True, text=True)
            try:
                rep = json.loads(proc.stdout)
            except json.JSONDecodeError:
                rep = {"file": svg.name, "status": "ERROR", "raw": proc.stdout + proc.stderr}
            individual_results.append(rep)
            if proc.returncode != 0:
                ec = rep.get("error_count", 0)
                wc = rep.get("warning_count", 0)
                sev = "ERROR" if ec > 0 or strict else "WARN"
                first_msg = ""
                if rep.get("issues"):
                    first_msg = f" — {rep['issues'][0].get('code')}: {rep['issues'][0].get('message')}"
                issues.append(
                    IssueCarrossel(
                        sev,
                        "INDIVIDUAL_AUDIT_FAILED",
                        f"Auditoria individual em {svg.name}: {ec} erro(s), {wc} aviso(s){first_msg}",
                        [svg.name],
                    )
                )

    errors = [x for x in issues if x.severity == "ERROR"]
    status = "FAIL" if errors else ("WARN" if issues else "OK")
    report = {
        "status": status,
        "total_pages": total,
        "dimensions": [w0, h0],
        "themes": sorted(themes),
        "slides": metas,
        "collective_issues": [asdict(x) for x in issues],
        "individual_reports": individual_results,
    }
    rc = 1 if errors or (strict and issues) else 0
    return rc, report


def cmd_validate(args: argparse.Namespace) -> int:
    rc, report = validate_carousel_dir(
        args.svg_dir,
        png_dir=args.png_dir,
        strict=args.strict,
        run_individual=not args.collective_only,
    )
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(
            f"[{report['status']}] Carrossel ({report['total_pages']} páginas, "
            f"{report['dimensions'][0]}x{report['dimensions'][1]}) | "
            f"temas={report['themes']}"
        )
        for it in report["collective_issues"]:
            print(f"  - [{it['severity']}] {it['code']}: {it['message']}")
    return rc


def generate_contact_sheet(
    png_paths: list[Path],
    out_path: Path,
    titulo: str = "PRANCHA DE CONTATO — CARROSSEL INSTRUCIONAL CORPORATIVO",
) -> Path:
    """Gera prancha de contato editorial em alta definição com todas as páginas."""
    if not png_paths:
        raise ValueError("Lista de PNGs vazia para prancha de contato.")

    with Image.open(png_paths[0]) as first:
        sw, sh = first.size

    n = len(png_paths)
    cols = 3 if (sw >= sh and n >= 3) else (min(n, 4) if sh > sw else min(n, 2))
    rows = math.ceil(n / cols)

    thumb_w = 720 if sw >= sh else 460
    thumb_h = int(round(thumb_w * (sh / sw)))
    pad = 44
    gap_x = 36
    gap_y = 78
    header_h = 136
    footer_h = 112

    sheet_w = pad * 2 + cols * thumb_w + (cols - 1) * gap_x
    sheet_h = header_h + pad + rows * thumb_h + (rows - 1) * gap_y + footer_h

    sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 4, 5))
    draw = ImageDraw.Draw(sheet)

    # Cabeçalho editorial
    draw.rectangle([0, 0, sheet_w, header_h], fill=(38, 10, 12))
    draw.rectangle([0, header_h - 4, sheet_w, header_h], fill=(200, 20, 12))

    f_title = _load_font(bold=True, size=50, condensed=True)
    f_sub = _load_font(bold=False, size=24)
    f_lbl = _load_font(bold=True, size=22, condensed=True)
    f_small = _load_font(bold=False, size=19)

    draw.text((pad, 24), titulo.upper(), fill=(255, 255, 255), font=f_title)
    sub = f"{n} páginas  •  Resolução individual: {sw} × {sh} px  •  Revisão coletiva de continuidade, ritmo e paginação"
    draw.text((pad, 86), sub, fill=(250, 184, 3), font=f_sub)

    for idx, p in enumerate(png_paths):
        r = idx // cols
        c = idx % cols
        x = pad + c * (thumb_w + gap_x)
        y = header_h + pad + r * (thumb_h + gap_y)

        draw.rounded_rectangle(
            [x - 4, y - 4, x + thumb_w + 4, y + thumb_h + 4],
            radius=12,
            fill=(56, 20, 22),
            outline=(110, 56, 56),
            width=2,
        )
        with Image.open(p) as im:
            im_t = im.convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            sheet.paste(im_t, (x, y))

        pag_code = formatar_paginacao(idx + 1, n)
        draw.rounded_rectangle([x, y + thumb_h + 14, x + 76, y + thumb_h + 46], radius=12, fill=(200, 20, 12))
        draw.text((x + 17, y + thumb_h + 17), pag_code, fill=(255, 255, 255), font=f_lbl)
        label_txt = p.stem
        if len(label_txt) > 54:
            label_txt = label_txt[:51] + "..."
        draw.text((x + 90, y + thumb_h + 19), label_txt, fill=(244, 232, 220), font=f_small)

    draw.line([(pad, sheet_h - 54), (sheet_w - pad, sheet_h - 54)], fill=(76, 30, 32), width=2)
    draw.text(
        (pad, sheet_h - 40),
        "Skill Design 1.3.0  •  Modalidade Carrossel Instrucional Corporativo",
        fill=(196, 162, 154),
        font=f_small,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, "PNG", optimize=True)
    return out_path


def export_consolidated_pdf(png_paths: list[Path], out_pdf: Path) -> Path:
    """Consolida os PNGs em um único PDF multi-página de alta qualidade."""
    if not png_paths:
        raise ValueError("Lista de PNGs vazia para geração de PDF.")
    images = [Image.open(p).convert("RGB") for p in png_paths]
    try:
        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        images[0].save(
            out_pdf,
            "PDF",
            resolution=144.0,
            save_all=True,
            append_images=images[1:],
        )
    finally:
        for im in images:
            im.close()
    return out_pdf


def cmd_contact_sheet(args: argparse.Namespace) -> int:
    pngs = sorted(args.png_dir.glob("*.png"))
    if not pngs:
        print(f"Erro: nenhum PNG encontrado em {args.png_dir}", file=sys.stderr)
        return 2
    out = generate_contact_sheet(pngs, args.out, titulo=args.titulo)
    print(f"Prancha de contato gerada em: {out} ({len(pngs)} páginas)")
    return 0


def cmd_export_pdf(args: argparse.Namespace) -> int:
    pngs = sorted(args.png_dir.glob("*.png"))
    if not pngs:
        print(f"Erro: nenhum PNG encontrado em {args.png_dir}", file=sys.stderr)
        return 2
    out = export_consolidated_pdf(pngs, args.out)
    print(f"PDF consolidado gerado em: {out} ({len(pngs)} páginas, {out.stat().st_size / 1024:.1f} KB)")
    return 0


def cmd_build_batch(args: argparse.Namespace) -> int:
    svgs = sorted(args.svg_dir.glob("*.svg"))
    if not svgs:
        print(f"Erro: nenhum SVG encontrado em {args.svg_dir}", file=sys.stderr)
        return 2

    out_root: Path = args.out
    out_svg = out_root / "editaveis-svg"
    out_png = out_root / "png"
    out_svg.mkdir(parents=True, exist_ok=True)
    out_png.mkdir(parents=True, exist_ok=True)

    embutir = SCRIPT_DIR / "embutir_fontes.py"
    exportar = SCRIPT_DIR / "exportar.py"

    exported_pngs: list[Path] = []
    for svg in svgs:
        dst_svg = out_svg / svg.name
        shutil.copy2(svg, dst_svg)
        subprocess.run([sys.executable, str(embutir), str(dst_svg)], check=True)
        dst_png = out_png / f"{svg.stem}.png"
        subprocess.run(
            [sys.executable, str(exportar), str(dst_svg), str(dst_png)],
            check=True,
            stderr=subprocess.DEVNULL,
        )
        exported_pngs.append(dst_png)

    # Revisão individual + coletiva
    rc, report = validate_carousel_dir(out_svg, png_dir=out_png, strict=args.strict, run_individual=True)
    report_path = out_root / "relatorio-validacao.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Prancha de contato
    sheet_path = out_root / "prancha-contato.png"
    generate_contact_sheet(exported_pngs, sheet_path, titulo=args.titulo or f"PRANCHA DE CONTATO — {args.nome}")

    # PDF consolidado
    pdf_path = out_root / f"{args.nome}.pdf"
    export_consolidated_pdf(exported_pngs, pdf_path)

    # Pacote ZIP organizado
    zip_path = out_root / f"{args.nome}-pacote.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p in sorted(out_png.glob("*.png")):
            zf.write(p, f"{args.nome}/png/{p.name}")
        for p in sorted(out_svg.glob("*.svg")):
            zf.write(p, f"{args.nome}/editaveis-svg/{p.name}")
        zf.write(pdf_path, f"{args.nome}/{pdf_path.name}")
        zf.write(sheet_path, f"{args.nome}/{sheet_path.name}")
        zf.write(report_path, f"{args.nome}/{report_path.name}")

    print(
        f"[{report['status']}] Lote concluído em {out_root}\n"
        f"  - PNGs individuais : {len(exported_pngs)} arquivos em {out_png}\n"
        f"  - SVGs editáveis   : {len(svgs)} arquivos com fontes OFL embutidas em {out_svg}\n"
        f"  - PDF consolidado  : {pdf_path} ({pdf_path.stat().st_size / 1024:.1f} KB)\n"
        f"  - Prancha contato  : {sheet_path} ({sheet_path.stat().st_size / 1024:.1f} KB)\n"
        f"  - Pacote ZIP       : {zip_path} ({zip_path.stat().st_size / 1024:.1f} KB)"
    )
    for it in report["collective_issues"]:
        print(f"  - [{it['severity']}] {it['code']}: {it['message']}")
    return rc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Motor da modalidade Carrossel Instrucional Corporativo (Design 1.3.0).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_st = sub.add_parser("storyboard-template", help="Cria um storyboard.json estruturado.")
    p_st.add_argument("--formato", default="16:9", choices=list(FORMATOS.keys()))
    p_st.add_argument("--paginas", type=int, default=5)
    p_st.add_argument("--slug", default="carrossel-instrucional")
    p_st.add_argument("--out", type=Path, required=True)
    p_st.set_defaults(func=cmd_storyboard_template)

    p_vs = sub.add_parser("validate-storyboard", help="Valida um arquivo storyboard.json.")
    p_vs.add_argument("storyboard", type=Path)
    p_vs.add_argument("--strict", action="store_true")
    p_vs.set_defaults(func=cmd_validate_storyboard)

    p_val = sub.add_parser("validate", help="Valida consistência coletiva e individual de um carrossel.")
    p_val.add_argument("svg_dir", type=Path)
    p_val.add_argument("--png-dir", type=Path, default=None)
    p_val.add_argument("--collective-only", action="store_true")
    p_val.add_argument("--strict", action="store_true")
    p_val.add_argument("--json", action="store_true")
    p_val.set_defaults(func=cmd_validate)

    p_cs = sub.add_parser("contact-sheet", help="Gera prancha de contato visual a partir de PNGs.")
    p_cs.add_argument("png_dir", type=Path)
    p_cs.add_argument("out", type=Path)
    p_cs.add_argument("--titulo", default="PRANCHA DE CONTATO — CARROSSEL INSTRUCIONAL CORPORATIVO")
    p_cs.set_defaults(func=cmd_contact_sheet)

    p_pdf = sub.add_parser("export-pdf", help="Consolida PNGs em um PDF multi-página.")
    p_pdf.add_argument("png_dir", type=Path)
    p_pdf.add_argument("out", type=Path)
    p_pdf.set_defaults(func=cmd_export_pdf)

    p_bb = sub.add_parser("build-batch", help="Pipeline completo: fontes, PNGs, validação, prancha, PDF e ZIP.")
    p_bb.add_argument("svg_dir", type=Path)
    p_bb.add_argument("--out", type=Path, required=True)
    p_bb.add_argument("--nome", default="carrossel")
    p_bb.add_argument("--titulo", default="")
    p_bb.add_argument("--strict", action="store_true")
    p_bb.set_defaults(func=cmd_build_batch)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
