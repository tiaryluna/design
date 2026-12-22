#!/usr/bin/env python3
"""Exportador SVG -> PNG / WEBP / PDF para o projeto Design (ChatGPT, Codex e Linux).

Uso básico (100% retrocompatível com Design 1.0/1.1):
    python3 scripts/exportar.py entrada.svg saida.png

Exemplos multi-formato (1.2.x):
    python3 scripts/exportar.py entrada.svg saida.webp --webp-quality 92
    python3 scripts/exportar.py entrada.svg saida.pdf
    python3 scripts/exportar.py entrada.svg saida.png --thumbnail revisao-thumb.png

Recursos:
- Valida ausência de campos provisórios entre colchetes ([...]) em elementos <text>.
- Carrega automaticamente as fontes OFL locais em assets/fonts/ via FONTCONFIG_FILE.
- Normaliza automaticamente <image href="..."> (SVG2) para xlink:href no Inkscape 1.2.2.
- Suporte multi-backend (--backend auto|inkscape|rsvg|chrome|cairosvg):
    1. inkscape (prioritário; paridade pixel-a-pixel com v1.0/v1.1 + PDF vetorial)
    2. rsvg-convert (librsvg2-bin; rápido e leve + PDF vetorial)
    3. playwright + google-chrome (fallback PNG/WEBP com @font-face embutido)
    4. cairosvg (fallback Python puro para PNG/PDF quando instalado no ambiente)
- Valida as dimensões exatas (largura x altura) da imagem raster gerada.
- Opcionalmente gera miniatura (--thumbnail) para inspeção de legibilidade reduzida.
"""

from __future__ import annotations

import argparse
import base64
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape


def parse_svg_dimension(val: str | None, fallback: float | None = None) -> int:
    if val:
        m = re.match(r"^\s*([0-9]+(?:\.[0-9]+)?)", val)
        if m:
            return int(round(float(m.group(1))))
    if fallback is not None:
        return int(round(fallback))
    raise ValueError(f"Dimensão SVG inválida ou ausente: {val!r}")


def get_svg_dimensions(doc: ET.Element) -> tuple[int, int]:
    vb_w = vb_h = None
    vb = doc.get("viewBox")
    if vb:
        parts = [float(p) for p in re.split(r"[\s,]+", vb.strip()) if p]
        if len(parts) == 4:
            vb_w, vb_h = parts[2], parts[3]
    w = parse_svg_dimension(doc.get("width"), vb_w)
    h = parse_svg_dimension(doc.get("height"), vb_h)
    return w, h


def check_placeholders(doc: ET.Element) -> list[str]:
    found: list[str] = []
    for elem in doc.iter():
        if elem.tag.endswith("text"):
            txt = "".join(elem.itertext())
            if "[" in txt:
                found.append(txt.strip())
    return found


def read_png_dimensions(png_path: Path) -> tuple[int, int]:
    data = png_path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Arquivo gerado não é um PNG válido: {png_path}")
    return struct.unpack(">II", data[16:24])


def build_fontconfig_env(fonts_dir: Path, tmp_dir: Path) -> dict[str, str]:
    cfg = tmp_dir / "fonts.conf"
    include_system = "<include>/etc/fonts/fonts.conf</include>" if Path("/etc/fonts/fonts.conf").exists() else ""
    cfg.write_text(
        f"<fontconfig><dir>{escape(str(fonts_dir.resolve()))}</dir>{include_system}</fontconfig>\n",
        encoding="utf-8",
    )
    return dict(os.environ, FONTCONFIG_FILE=str(cfg))


def detect_backends() -> dict[str, str | None]:
    backends: dict[str, str | None] = {
        "inkscape": shutil.which("inkscape"),
        "rsvg": shutil.which("rsvg-convert"),
        "chrome": None,
        "cairosvg": None,
    }
    chrome_bin = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    if chrome_bin:
        try:
            import playwright  # noqa: F401
            backends["chrome"] = chrome_bin
        except ImportError:
            backends["chrome"] = None
    try:
        import cairosvg  # noqa: F401
        backends["cairosvg"] = "python:cairosvg"
    except ImportError:
        backends["cairosvg"] = None
    return backends


def _prepare_inkscape_svg(src: Path, tmp_dir: Path) -> Path:
    """Garante compatibilidade com Inkscape 1.2.2 quando <image> usa href (SVG2) sem xlink:href."""
    text = src.read_text(encoding="utf-8")
    if not re.search(r"<image\b[^>]*\bhref=", text):
        return src
    if "xmlns:xlink=" not in text:
        text = re.sub(r"<svg\b", '<svg xmlns:xlink="http://www.w3.org/1999/xlink"', text, count=1)
    text = re.sub(
        r"(<image\b(?![^>]*\bxlink:href=)[^>]*?)\bhref=",
        r"\1xlink:href=",
        text,
    )
    patched = tmp_dir / src.name
    patched.write_text(text, encoding="utf-8")
    return patched


def render_inkscape_png(src: Path, dst: Path, env: dict[str, str], tmp_dir: Path) -> None:
    effective_src = _prepare_inkscape_svg(src, tmp_dir)
    subprocess.run(
        ["inkscape", str(effective_src), "--export-area-page", f"--export-filename={dst}"],
        env=env,
        check=True,
    )


def render_inkscape_pdf(src: Path, dst: Path, env: dict[str, str], tmp_dir: Path) -> None:
    effective_src = _prepare_inkscape_svg(src, tmp_dir)
    subprocess.run(
        ["inkscape", str(effective_src), "--export-area-page", "--export-type=pdf", f"--export-filename={dst}"],
        env=env,
        check=True,
    )


def render_rsvg_png(src: Path, dst: Path, w: int, h: int, env: dict[str, str]) -> None:
    subprocess.run(
        ["rsvg-convert", "-w", str(w), "-h", str(h), "-o", str(dst), str(src)],
        env=env,
        check=True,
    )


def render_rsvg_pdf(src: Path, dst: Path, env: dict[str, str]) -> None:
    subprocess.run(
        ["rsvg-convert", "-f", "pdf", "-o", str(dst), str(src)],
        env=env,
        check=True,
    )


def _font_face_css(fonts_dir: Path) -> str:
    rules: list[str] = []
    if not fonts_dir.exists():
        return ""
    for ttf in sorted(fonts_dir.rglob("*.ttf")):
        name_low = ttf.name.lower()
        if "barlowcondensed" in name_low or "barlow-condensed" in str(ttf.parent).lower():
            family = "Barlow Condensed"
        elif "roboto" in name_low or "roboto" in str(ttf.parent).lower():
            family = "Roboto"
        else:
            family = ttf.stem
        weight = "700" if ("700" in name_low or "bold" in name_low) else "400"
        style = "italic" if "italic" in name_low else "normal"
        b64 = base64.b64encode(ttf.read_bytes()).decode("ascii")
        rules.append(
            f"@font-face {{ font-family: '{family}'; font-weight: {weight}; font-style: {style}; "
            f"src: url('data:font/ttf;base64,{b64}') format('truetype'); }}"
        )
    return "\n".join(rules)


def render_chrome_png(src: Path, dst: Path, w: int, h: int, fonts_dir: Path, tmp_dir: Path, chrome_bin: str) -> None:
    from playwright.sync_api import sync_playwright

    svg_text = src.read_text(encoding="utf-8")
    css = _font_face_css(fonts_dir)
    html = (
        "<!doctype html><html><head><meta charset='utf-8'><style>"
        f"{css}\n"
        "html, body { margin: 0; padding: 0; overflow: hidden; background: transparent; }"
        f"svg {{ display: block; width: {w}px; height: {h}px; }}"
        "</style></head><body>"
        f"{svg_text}"
        "</body></html>"
    )
    html_path = tmp_dir / "render.html"
    html_path.write_text(html, encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chrome_bin, args=["--no-sandbox", "--disable-gpu"])
        try:
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            page.goto(html_path.as_uri(), wait_until="load")
            page.evaluate("() => document.fonts.ready")
            page.screenshot(path=str(dst), full_page=False, omit_background=True)
        finally:
            browser.close()


def render_cairosvg_png(src: Path, dst: Path, w: int, h: int, env: dict[str, str]) -> None:
    code = (
        "import sys, cairosvg; "
        "cairosvg.svg2png(url=sys.argv[1], write_to=sys.argv[2], "
        "output_width=int(sys.argv[3]), output_height=int(sys.argv[4]))"
    )
    subprocess.run([sys.executable, "-c", code, str(src), str(dst), str(w), str(h)], env=env, check=True)


def render_cairosvg_pdf(src: Path, dst: Path, env: dict[str, str]) -> None:
    code = "import sys, cairosvg; cairosvg.svg2pdf(url=sys.argv[1], write_to=sys.argv[2])"
    subprocess.run([sys.executable, "-c", code, str(src), str(dst)], env=env, check=True)


def convert_png_to_webp(png_path: Path, webp_path: Path, quality: int = 92, lossless: bool = False) -> tuple[int, int]:
    from PIL import Image

    with Image.open(png_path) as im:
        im.save(webp_path, format="WEBP", quality=quality, lossless=lossless, method=6)
        return im.size


def generate_thumbnail(img_path: Path, thumb_path: Path, max_width: int = 480) -> tuple[int, int]:
    from PIL import Image

    with Image.open(img_path) as im:
        ratio = max_width / im.width
        new_size = (max_width, max(1, int(round(im.height * ratio))))
        thumb = im.resize(new_size, Image.Resampling.LANCZOS)
        thumb_path.parent.mkdir(parents=True, exist_ok=True)
        thumb.save(thumb_path, format="PNG")
        return new_size


def infer_format(dst: Path, explicit: str | None) -> str:
    if explicit and explicit != "auto":
        return explicit
    ext = dst.suffix.lower().lstrip(".")
    if ext in ("png", "webp", "pdf"):
        return ext
    return "png"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Exporta SVG do projeto Design para PNG, WEBP ou PDF com fontes OFL locais."
    )
    parser.add_argument("src", nargs="?", type=Path, help="Arquivo SVG de entrada")
    parser.add_argument("dst", nargs="?", type=Path, help="Arquivo de saída (.png, .webp ou .pdf)")
    parser.add_argument(
        "--format",
        choices=["auto", "png", "webp", "pdf"],
        default="auto",
        help="Formato de saída (padrão: detectado pela extensão do arquivo de destino)",
    )
    parser.add_argument(
        "--backend",
        choices=["auto", "inkscape", "rsvg", "chrome", "cairosvg"],
        default="auto",
        help="Motor de renderização (padrão: auto -> inkscape, rsvg, chrome, cairosvg)",
    )
    parser.add_argument(
        "--fonts-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "assets" / "fonts",
        help="Diretório de fontes locais (padrão: ../assets/fonts)",
    )
    parser.add_argument(
        "--allow-placeholders",
        action="store_true",
        help="Permite campos entre colchetes ([...]) apenas para provas estruturais internas",
    )
    parser.add_argument(
        "--thumbnail",
        type=Path,
        default=None,
        help="Gera miniatura PNG (largura 480 px) para revisão de leitura reduzida",
    )
    parser.add_argument(
        "--webp-quality",
        type=int,
        default=92,
        help="Qualidade WEBP (1-100, padrão: 92)",
    )
    parser.add_argument(
        "--webp-lossless",
        action="store_true",
        help="Salva WEBP sem perdas (lossless)",
    )
    parser.add_argument(
        "--verify-env",
        action="store_true",
        help="Verifica motores de renderização e fontes disponíveis sem exportar arquivo",
    )

    args = parser.parse_args(argv)
    backends = detect_backends()

    if args.verify_env:
        fonts = sorted(p.relative_to(args.fonts_dir) for p in args.fonts_dir.rglob("*.ttf")) if args.fonts_dir.exists() else []
        print("Backends disponíveis:")
        for k, v in backends.items():
            print(f"  - {k}: {v or 'INDISPONÍVEL'}")
        print(f"Fontes locais em {args.fonts_dir}: {len(fonts)} arquivos TTF")
        for f in fonts:
            print(f"  - {f}")
        return 0 if any(backends.values()) and fonts else 1

    if not args.src or not args.dst:
        parser.error("Informe os caminhos de entrada (.svg) e saída (.png/.webp/.pdf), ou use --verify-env.")

    src: Path = args.src
    dst: Path = args.dst
    if not src.exists():
        raise SystemExit(f"Arquivo SVG não encontrado: {src}")

    doc = ET.parse(src).getroot()
    if not args.allow_placeholders:
        placeholders = check_placeholders(doc)
        if placeholders:
            raise SystemExit(f"Preencha os campos entre colchetes. Encontrados: {len(placeholders)}")

    expected_dims = get_svg_dimensions(doc)
    out_format = infer_format(dst, args.format)
    dst.parent.mkdir(parents=True, exist_ok=True)

    candidates = ("inkscape", "rsvg", "cairosvg") if out_format == "pdf" else ("inkscape", "rsvg", "chrome", "cairosvg")
    chosen: str | None = None
    if args.backend == "auto":
        for candidate in candidates:
            if backends[candidate]:
                chosen = candidate
                break
    else:
        if out_format == "pdf" and args.backend == "chrome":
            raise SystemExit("Exportação PDF vetorial requer backend inkscape, rsvg ou cairosvg.")
        if not backends[args.backend]:
            raise SystemExit(f"Backend solicitado indisponível neste ambiente: {args.backend}")
        chosen = args.backend

    if not chosen:
        raise SystemExit(
            f"Nenhum motor de renderização SVG disponível para {out_format.upper()} "
            f"(tentados: {', '.join(candidates)}). Entregue o SVG autocontido e informe a limitação."
        )

    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        env = build_fontconfig_env(args.fonts_dir, tmp_dir)

        if out_format == "pdf":
            if chosen == "inkscape":
                render_inkscape_pdf(src, dst, env, tmp_dir)
            elif chosen == "rsvg":
                render_rsvg_pdf(src, dst, env)
            else:
                render_cairosvg_pdf(src, dst, env)
            if not dst.exists() or dst.read_bytes()[:4] != b"%PDF":
                raise ValueError(f"Arquivo PDF inválido gerado em {dst}")
            size_kb = dst.stat().st_size / 1024
            msg = f"{dst} {expected_dims} [format=pdf, backend={chosen}, {size_kb:.1f} KB]"
            if args.thumbnail:
                tmp_png = tmp_dir / "thumb_src.png"
                if chosen == "inkscape":
                    render_inkscape_png(src, tmp_png, env, tmp_dir)
                elif chosen == "rsvg":
                    render_rsvg_png(src, tmp_png, expected_dims[0], expected_dims[1], env)
                else:
                    render_cairosvg_png(src, tmp_png, expected_dims[0], expected_dims[1], env)
                thumb_dims = generate_thumbnail(tmp_png, args.thumbnail)
                msg += f" [thumbnail={args.thumbnail} {thumb_dims}]"
            print(msg)
            return 0

        png_target = dst if out_format == "png" else (tmp_dir / "intermediate.png")
        if chosen == "inkscape":
            render_inkscape_png(src, png_target, env, tmp_dir)
        elif chosen == "rsvg":
            render_rsvg_png(src, png_target, expected_dims[0], expected_dims[1], env)
        elif chosen == "chrome":
            assert backends["chrome"] is not None
            render_chrome_png(src, png_target, expected_dims[0], expected_dims[1], args.fonts_dir, tmp_dir, backends["chrome"])
        elif chosen == "cairosvg":
            render_cairosvg_png(src, png_target, expected_dims[0], expected_dims[1], env)

        actual_dims = read_png_dimensions(png_target)
        if actual_dims != expected_dims:
            raise ValueError(f"Dimensão divergente: obtido {actual_dims}, esperado {expected_dims}")

        if out_format == "webp":
            webp_dims = convert_png_to_webp(png_target, dst, quality=args.webp_quality, lossless=args.webp_lossless)
            if webp_dims != expected_dims:
                raise ValueError(f"Dimensão WEBP divergente: {webp_dims} != {expected_dims}")
            size_kb = dst.stat().st_size / 1024
            msg = f"{dst} {webp_dims} [format=webp, backend={chosen}, {size_kb:.1f} KB]"
        else:
            msg = f"{dst} {actual_dims} [backend={chosen}]"

        if args.thumbnail:
            thumb_dims = generate_thumbnail(png_target, args.thumbnail)
            msg += f" [thumbnail={args.thumbnail} {thumb_dims}]"
        print(msg)
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
