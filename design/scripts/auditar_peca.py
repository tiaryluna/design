#!/usr/bin/env python3
"""Auditor automático de qualidade gráfica para o projeto Design (v1.2.0).

Executa checagens objetivas alinhadas à rubrica de references/guia.md:
- Integridade SVG: XML válido, width/height, viewBox, referências url(#...) válidas.
- Conteúdo: ausência de placeholders [...] e termos proibidos de interface em PNG.
- Tipografia: uso das fontes OFL do projeto (Barlow Condensed, Roboto) e tamanhos mínimos.
- Imagens embutidas: integridade base64, resolução nativa e alerta de ampliação excessiva.
- Áreas seguras: verificação de corte/margens (96x64 em 1920x1080; 72x96 em 1080x1920).
- Contraste WCAG 2.1 real: amostragem dos pixels de fundo do PNG renderizado sob cada texto,
  avaliando o ponto menos favorável do degradê/textura.
- Prancha de revisão (--sheet): gera PNG combinando peça com guia de área segura,
  miniatura 480 px e resumo técnico para inspeção visual.

Uso:
    python3 scripts/auditar_peca.py peca.svg
    python3 scripts/auditar_peca.py peca.svg --png peca.png --sheet revisao.png
    python3 scripts/auditar_peca.py peca.svg --json
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import math
import re
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

from PIL import Image, ImageDraw, ImageFont

APPROVED_FONTS = {"barlow condensed", "roboto"}
UI_FORBIDDEN_RE = re.compile(
    r"\b(clique\s+aqui|clique\s+nos?\s+cards?|clique\s+nas?\s+vantagens|clique\s+e\s+veja|toque\s+aqui)\b",
    re.IGNORECASE,
)

NAMED_COLORS: dict[str, tuple[int, int, int]] = {
    "white": (255, 255, 255),
    "black": (0, 0, 0),
    "red": (255, 0, 0),
    "yellow": (255, 255, 0),
    "orange": (255, 165, 0),
    "gray": (128, 128, 128),
    "grey": (128, 128, 128),
    "transparent": (0, 0, 0),
}


@dataclass
class Issue:
    severity: str  # "error" | "warn" | "info"
    code: str
    message: str


@dataclass
class AuditResult:
    svg_path: str
    png_path: str | None
    width: int
    height: int
    svg_size_kb: float
    png_size_kb: float | None
    fonts_used: list[str] = field(default_factory=list)
    embedded_images: list[dict[str, Any]] = field(default_factory=list)
    text_elements_checked: int = 0
    min_contrast_ratio: float | None = None
    issues: list[Issue] = field(default_factory=list)

    @property
    def errors(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "error"]

    @property
    def warnings(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "warn"]


def parse_dim(val: str | None, fallback: float | None = None) -> int:
    if val:
        m = re.match(r"^\s*([0-9]+(?:\.[0-9]+)?)", val)
        if m:
            return int(round(float(m.group(1))))
    if fallback is not None:
        return int(round(fallback))
    raise ValueError(f"Dimensão inválida: {val!r}")


def parse_color(raw: str | None) -> tuple[int, int, int] | None:
    if not raw:
        return None
    s = raw.strip().lower()
    if s in ("none", "transparent") or s.startswith("url("):
        return None
    if s in NAMED_COLORS:
        return NAMED_COLORS[s]
    if s.startswith("#"):
        h = s[1:]
        if len(h) == 3:
            return tuple(int(c * 2, 16) for c in h)  # type: ignore[return-value]
        if len(h) in (6, 8):
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    m = re.match(r"rgba?\(\s*([0-9.]+)\s*,\s*([0-9.]+)\s*,\s*([0-9.]+)", s)
    if m:
        return (int(float(m.group(1))), int(float(m.group(2))), int(float(m.group(3))))
    return None


def rel_luminance(rgb: tuple[int, int, int]) -> float:
    def ch(v: int) -> float:
        c = v / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast_ratio(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    l1 = rel_luminance(c1)
    l2 = rel_luminance(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def color_dist(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(c1, c2)))


# 2D affine matrix (a, b, c, d, e, f) -> x' = a*x + c*y + e, y' = b*x + d*y + f
Matrix = tuple[float, float, float, float, float, float]
IDENTITY: Matrix = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def mat_mul(m1: Matrix, m2: Matrix) -> Matrix:
    a1, b1, c1, d1, e1, f1 = m1
    a2, b2, c2, d2, e2, f2 = m2
    return (
        a1 * a2 + c1 * b2,
        b1 * a2 + d1 * b2,
        a1 * c2 + c1 * d2,
        b1 * c2 + d1 * d2,
        a1 * e2 + c1 * f2 + e1,
        b1 * e2 + d1 * f2 + f1,
    )


def apply_mat(m: Matrix, x: float, y: float) -> tuple[float, float]:
    a, b, c, d, e, f = m
    return (a * x + c * y + e, b * x + d * y + f)


def parse_transform(attr: str | None) -> Matrix:
    if not attr:
        return IDENTITY
    m = IDENTITY
    for fn, args_str in re.findall(r"(translate|rotate|scale|matrix)\s*\(([^)]+)\)", attr):
        nums = [float(v) for v in re.split(r"[\s,]+", args_str.strip()) if v]
        if fn == "translate":
            tx = nums[0]
            ty = nums[1] if len(nums) > 1 else 0.0
            m = mat_mul(m, (1.0, 0.0, 0.0, 1.0, tx, ty))
        elif fn == "scale":
            sx = nums[0]
            sy = nums[1] if len(nums) > 1 else sx
            m = mat_mul(m, (sx, 0.0, 0.0, sy, 0.0, 0.0))
        elif fn == "rotate":
            rad = math.radians(nums[0])
            ca, sa = math.cos(rad), math.sin(rad)
            if len(nums) == 3:
                cx, cy = nums[1], nums[2]
                m = mat_mul(m, (1.0, 0.0, 0.0, 1.0, cx, cy))
                m = mat_mul(m, (ca, sa, -sa, ca, 0.0, 0.0))
                m = mat_mul(m, (1.0, 0.0, 0.0, 1.0, -cx, -cy))
            else:
                m = mat_mul(m, (ca, sa, -sa, ca, 0.0, 0.0))
        elif fn == "matrix" and len(nums) == 6:
            m = mat_mul(m, tuple(nums))  # type: ignore[arg-type]
    return m


def parse_style_dict(elem: ET.Element) -> dict[str, str]:
    out: dict[str, str] = {}
    style = elem.get("style", "")
    for part in style.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k.strip().lower()] = v.strip()
    for k in ("fill", "font-family", "font-size", "font-weight", "text-anchor", "opacity"):
        if elem.get(k) is not None:
            out[k] = elem.get(k, "")
    return out


def safe_margins_for(w: int, h: int) -> tuple[int, int]:
    if (w, h) == (1920, 1080):
        return (96, 64)
    if (w, h) == (1080, 1920):
        return (72, 96)
    return (int(round(w * 0.05)), int(round(h * 0.059)))


def audit_svg(
    svg_path: Path,
    png_path: Path | None = None,
    allow_placeholders: bool = False,
    allow_custom_fonts: bool = False,
    fonts_dir: Path | None = None,
    sheet_path: Path | None = None,
) -> AuditResult:
    raw_text = svg_path.read_text(encoding="utf-8")
    root = ET.fromstring(raw_text)

    vb_w = vb_h = None
    vb = root.get("viewBox")
    if vb:
        parts = [float(p) for p in re.split(r"[\s,]+", vb.strip()) if p]
        if len(parts) == 4:
            vb_w, vb_h = parts[2], parts[3]

    w = parse_dim(root.get("width"), vb_w)
    h = parse_dim(root.get("height"), vb_h)

    res = AuditResult(
        svg_path=str(svg_path),
        png_path=str(png_path) if png_path else None,
        width=w,
        height=h,
        svg_size_kb=round(svg_path.stat().st_size / 1024, 1),
        png_size_kb=round(png_path.stat().st_size / 1024, 1) if png_path and png_path.exists() else None,
    )

    # 1. viewBox check
    if not vb:
        res.issues.append(Issue("warn", "MISSING_VIEWBOX", "SVG sem atributo viewBox explícito (recomendado viewBox='0 0 W H')."))

    # 2. Undefined url(#...) check
    defined_ids = set(re.findall(r'\bid="([^"]+)"', raw_text))
    referenced_ids = set(re.findall(r'url\(#([^)]+)\)', raw_text))
    for missing in sorted(referenced_ids - defined_ids):
        res.issues.append(Issue("error", "BROKEN_URL_REF", f"Referência url(#{missing}) não possui definição id='{missing}' em <defs>."))

    # 3. Embedded images check
    for idx, elem in enumerate(root.iter()):
        tag = elem.tag.split("}")[-1]
        if tag != "image":
            continue
        href = (
            elem.get("{http://www.w3.org/1999/xlink}href")
            or elem.get("href")
            or ""
        )
        disp_w = float(re.match(r"([0-9.]+)", elem.get("width", "0")).group(1)) if elem.get("width") else 0.0  # type: ignore[union-attr]
        disp_h = float(re.match(r"([0-9.]+)", elem.get("height", "0")).group(1)) if elem.get("height") else 0.0  # type: ignore[union-attr]
        info: dict[str, Any] = {"index": idx, "rendered": [int(disp_w), int(disp_h)]}
        if href.startswith("data:image/"):
            try:
                header, b64data = href.split(",", 1)
                raw = base64.b64decode(b64data)
                with Image.open(io.BytesIO(raw)) as im:
                    nw, nh = im.size
                info["native"] = [nw, nh]
                info["kb"] = round(len(raw) / 1024, 1)
                if disp_w > 0 and nw > 0:
                    scale_x = disp_w / nw
                    scale_y = disp_h / nh if disp_h > 0 and nh > 0 else scale_x
                    max_scale = max(scale_x, scale_y)
                    info["upscale"] = round(max_scale, 2)
                    if max_scale > 1.6:
                        res.issues.append(
                            Issue(
                                "warn",
                                "IMAGE_UPSCALE",
                                f"Imagem embutida #{len(res.embedded_images) + 1} ampliada {max_scale:.2f}x "
                                f"(nativa {nw}x{nh} -> exibida {int(disp_w)}x{int(disp_h)}).",
                            )
                        )
            except Exception as exc:
                res.issues.append(Issue("error", "BROKEN_BASE64_IMAGE", f"Imagem base64 inválida: {exc}"))
        elif href:
            ext_path = (svg_path.parent / href).resolve()
            info["external"] = href
            if not ext_path.exists():
                res.issues.append(Issue("error", "MISSING_EXTERNAL_IMAGE", f"Imagem externa não encontrada: {href}"))
            else:
                res.issues.append(Issue("warn", "EXTERNAL_IMAGE_NOT_EMBEDDED", f"Imagem externa não embutida (portabilidade reduzida): {href}"))
        res.embedded_images.append(info)

    # 4. Walk tree collecting text elements with inherited style and transform
    text_items: list[dict[str, Any]] = []
    fonts_seen: set[str] = set()

    def walk(elem: ET.Element, cur_mat: Matrix, inherited: dict[str, str]) -> None:
        local_mat = mat_mul(cur_mat, parse_transform(elem.get("transform")))
        merged = dict(inherited)
        merged.update(parse_style_dict(elem))
        tag = elem.tag.split("}")[-1]

        if tag == "text":
            full_txt = "".join(elem.itertext()).strip()
            if full_txt:
                res.text_elements_checked += 1
                if not allow_placeholders and "[" in full_txt:
                    res.issues.append(Issue("error", "PLACEHOLDER_FOUND", f"Placeholder entre colchetes encontrado: {full_txt!r}"))
                if UI_FORBIDDEN_RE.search(full_txt):
                    res.issues.append(Issue("warn", "FORBIDDEN_UI_TEXT", f"Expressão de interface interativa em arte estática: {full_txt!r}"))

                ff = merged.get("font-family", "").strip().strip("'\"")
                primary_ff = ff.split(",")[0].strip().strip("'\"") if ff else ""
                if primary_ff:
                    fonts_seen.add(primary_ff)
                    if not allow_custom_fonts and primary_ff.lower() not in APPROVED_FONTS:
                        res.issues.append(
                            Issue("warn", "UNAPPROVED_FONT", f"Fonte '{primary_ff}' fora do par OFL padrão (Barlow Condensed / Roboto) em {full_txt[:30]!r}.")
                        )
                else:
                    res.issues.append(Issue("warn", "MISSING_FONT_FAMILY", f"Elemento <text> sem font-family explícito: {full_txt[:30]!r}."))

                fs_raw = merged.get("font-size", "44")
                fs = float(re.match(r"([0-9.]+)", fs_raw).group(1)) if re.match(r"([0-9.]+)", fs_raw) else 44.0  # type: ignore[union-attr]
                if w >= 1600 and fs < 20:
                    res.issues.append(Issue("warn", "TINY_FONT_SIZE", f"Texto muito pequeno ({fs:.0f} px) para leitura em 1920px: {full_txt[:30]!r}."))

                x = float(re.match(r"(-?[0-9.]+)", elem.get("x", "0")).group(1)) if elem.get("x") else 0.0  # type: ignore[union-attr]
                y = float(re.match(r"(-?[0-9.]+)", elem.get("y", "0")).group(1)) if elem.get("y") else 0.0  # type: ignore[union-attr]
                tx, ty = apply_mat(local_mat, x, y)

                # Approximate scale factor from matrix
                sx = math.hypot(local_mat[0], local_mat[1])
                sy = math.hypot(local_mat[2], local_mat[3])
                eff_fs = fs * sy
                condensed = "condensed" in primary_ff.lower()
                char_w = eff_fs * (0.42 if condensed else 0.52)
                est_w = max(eff_fs * 0.6, len(full_txt) * char_w * (sx / sy if sy else 1.0))
                anchor = merged.get("text-anchor", "start").lower()
                if anchor == "middle":
                    x0, x1 = tx - est_w / 2, tx + est_w / 2
                elif anchor == "end":
                    x0, x1 = tx - est_w, tx
                else:
                    x0, x1 = tx, tx + est_w
                y0, y1 = ty - eff_fs * 0.85, ty + eff_fs * 0.22

                fill_rgb = parse_color(merged.get("fill", "#000000"))
                weight = merged.get("font-weight", "400").lower()
                is_bold = weight in ("bold", "700", "800", "900")

                text_items.append({
                    "text": full_txt,
                    "bbox": (x0, y0, x1, y1),
                    "fill": fill_rgb,
                    "font_size": eff_fs,
                    "is_bold": is_bold,
                })
            return

        for child in elem:
            walk(child, local_mat, merged)

    walk(root, IDENTITY, {})
    res.fonts_used = sorted(fonts_seen)

    # 5. Safe-area & clipping checks
    mx, my = safe_margins_for(w, h)
    for item in text_items:
        x0, y0, x1, y1 = item["bbox"]
        label = item["text"][:36]
        if x0 < -4 or y0 < -4 or x1 > w + 4 or y1 > h + 4:
            res.issues.append(
                Issue("error", "TEXT_CLIPPED", f"Texto possivelmente cortado fora do quadro ({int(x0)},{int(y0)})-({int(x1)},{int(y1)}): {label!r}")
            )
        elif x0 < mx - 16 or x1 > w - mx + 16 or y0 < my - 16 or y1 > h - my + 16:
            res.issues.append(
                Issue("warn", "SAFE_AREA_MARGIN", f"Texto muito próximo da margem segura ({mx}x{my} px): {label!r}")
            )

    # 6. Render PNG if needed and run real pixel WCAG contrast checks + optional review sheet
    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        effective_png = png_path
        if effective_png is None or not effective_png.exists():
            effective_png = tmp_dir / "audit_render.png"
            exportar = Path(__file__).resolve().parent / "exportar.py"
            cmd = [sys.executable, str(exportar), str(svg_path), str(effective_png), "--allow-placeholders"]
            if fonts_dir:
                cmd.extend(["--fonts-dir", str(fonts_dir)])
            proc = subprocess.run(cmd, capture_output=True, text=True)
            if proc.returncode != 0 or not effective_png.exists():
                detail = (proc.stderr or proc.stdout).strip().splitlines()[-1] if (proc.stderr or proc.stdout).strip() else "erro desconhecido"
                res.issues.append(Issue("error", "RENDER_FAILED", f"Falha ao renderizar SVG para inspeção de pixels: {detail}"))
                return res
            res.png_size_kb = round(effective_png.stat().st_size / 1024, 1)

        with Image.open(effective_png) as im_raw:
            im = im_raw.convert("RGB")
            if im.size != (w, h):
                res.issues.append(Issue("error", "PNG_DIM_MISMATCH", f"PNG mede {im.size}, esperado {(w, h)}."))

            px = im.load()
            ratios: list[float] = []

            for item in text_items:
                fill = item["fill"]
                if fill is None:
                    continue
                x0, y0, x1, y1 = item["bbox"]
                # Sample interior grid of text box to capture the true immediate background
                # (handles tight badges, circular markers, and circled calendar numbers accurately)
                ix0 = max(0, int(x0))
                iy0 = max(0, int(y0))
                ix1 = min(im.width - 1, int(x1))
                iy1 = min(im.height - 1, int(y1))
                if ix1 <= ix0 or iy1 <= iy0:
                    continue

                samples: list[tuple[int, int, int]] = []
                nx = min(14, max(4, (ix1 - ix0) // 6))
                ny = min(6, max(3, (iy1 - iy0) // 6))
                for xi in range(nx):
                    sx = ix0 + int((ix1 - ix0) * (xi + 0.5) / nx)
                    for yi in range(ny):
                        sy = iy0 + int((iy1 - iy0) * (yi + 0.5) / ny)
                        samples.append(px[sx, sy])  # type: ignore[index]

                # Filter out glyph strokes and their anti-aliased fringe near fill color
                bg_samples = [c for c in samples if color_dist(c, fill) > 55.0]
                if len(bg_samples) < 3:
                    bg_samples = [c for c in samples if color_dist(c, fill) > 25.0]
                if not bg_samples:
                    continue

                sample_ratios = sorted(contrast_ratio(fill, bg) for bg in bg_samples)
                # 25th percentile captures worst-case gradient region while ignoring isolated 1-2px decorative strokes
                p25 = sample_ratios[max(0, int(len(sample_ratios) * 0.25))]
                ratios.append(p25)

                is_large = (item["font_size"] >= 36 and item["is_bold"]) or (item["font_size"] >= 48)
                target = 3.0 if is_large else 4.5
                if p25 < target:
                    res.issues.append(
                        Issue(
                            "warn",
                            "LOW_CONTRAST",
                            f"Contraste estimado {p25:.2f}:1 abaixo do alvo {target:.1f}:1 em {item['text'][:34]!r} (ponto menos favorável do fundo).",
                        )
                    )

            if ratios:
                res.min_contrast_ratio = round(min(ratios), 2)

            if sheet_path:
                build_review_sheet(im, res, mx, my, sheet_path, fonts_dir)

    return res


def _load_ui_font(fonts_dir: Path | None, bold: bool, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    base = fonts_dir or (Path(__file__).resolve().parents[1] / "assets" / "fonts")
    target = base / "roboto" / ("Roboto_700Bold.ttf" if bold else "Roboto_400Regular.ttf")
    if target.exists():
        return ImageFont.truetype(str(target), size=size)
    return ImageFont.load_default()


def build_review_sheet(
    im: Image.Image,
    res: AuditResult,
    mx: int,
    my: int,
    sheet_path: Path,
    fonts_dir: Path | None,
) -> None:
    """Gera prancha visual de revisão (peça com guia de área segura + miniatura 480px + resumo)."""
    w, h = im.size
    scale = min(1.0, 1440 / w)
    pw, ph = int(round(w * scale)), int(round(h * scale))
    main_view = im.resize((pw, ph), Image.Resampling.LANCZOS).copy()
    draw_main = ImageDraw.Draw(main_view)

    sx0, sy0 = int(round(mx * scale)), int(round(my * scale))
    sx1, sy1 = pw - sx0, ph - sy0
    dash = 14
    for x in range(sx0, sx1, dash * 2):
        draw_main.line([(x, sy0), (min(x + dash, sx1), sy0)], fill=(0, 210, 255), width=2)
        draw_main.line([(x, sy1), (min(x + dash, sx1), sy1)], fill=(0, 210, 255), width=2)
    for y in range(sy0, sy1, dash * 2):
        draw_main.line([(sx0, y), (sx0, min(y + dash, sy1))], fill=(0, 210, 255), width=2)
        draw_main.line([(sx1, y), (sx1, min(y + dash, sy1))], fill=(0, 210, 255), width=2)

    thumb_w = 480
    thumb_h = max(1, int(round(h * (thumb_w / w))))
    thumb = im.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)

    pad = 32
    header_h = 64
    footer_h = max(thumb_h + 64, 340)
    canvas_w = max(pw + pad * 2, thumb_w + 640 + pad * 3)
    canvas_h = header_h + ph + pad * 2 + footer_h

    sheet = Image.new("RGB", (canvas_w, canvas_h), (24, 16, 16))
    draw = ImageDraw.Draw(sheet)

    f_title = _load_ui_font(fonts_dir, bold=True, size=26)
    f_bold = _load_ui_font(fonts_dir, bold=True, size=20)
    f_reg = _load_ui_font(fonts_dir, bold=False, size=18)

    status_txt = "APROVADO" if not res.errors and not res.warnings else ("COM ALERTAS" if not res.errors else "BLOQUEADO")
    status_col = (72, 210, 120) if status_txt == "APROVADO" else ((250, 184, 3) if status_txt == "COM ALERTAS" else (240, 60, 60))
    status_label = f"STATUS: {status_txt}"
    status_w = int(math.ceil(draw.textlength(status_label, font=f_title)))

    draw.text((pad, 18), f"PRANCHA DE REVISÃO • {Path(res.svg_path).name}", fill=(250, 245, 240), font=f_title)
    draw.text((canvas_w - pad - status_w, 18), status_label, fill=status_col, font=f_title)

    sheet.paste(main_view, (pad, header_h))
    draw.rectangle([pad - 1, header_h - 1, pad + pw, header_h + ph], outline=(90, 70, 70), width=1)

    fy = header_h + ph + pad
    draw.text((pad, fy), f"Miniatura de leitura reduzida ({thumb_w}x{thumb_h})", fill=(210, 200, 195), font=f_bold)
    sheet.paste(thumb, (pad, fy + 32))
    draw.rectangle([pad - 1, fy + 31, pad + thumb_w, fy + 32 + thumb_h], outline=(90, 70, 70), width=1)

    rx = pad * 2 + thumb_w
    draw.text((rx, fy), "Resumo da Auditoria Técnica", fill=(250, 184, 3), font=f_bold)
    lines = [
        f"Dimensões: {res.width} x {res.height} px | Área segura: {mx}x{my} px (guia ciano)",
        f"Pesos: SVG {res.svg_size_kb} KB | PNG {res.png_size_kb or '-'} KB",
        f"Fontes: {', '.join(res.fonts_used) or 'nenhuma'} | Textos: {res.text_elements_checked}",
        f"Imagens embutidas: {len(res.embedded_images)} | Menor contraste WCAG: {res.min_contrast_ratio or '-'}:1",
        f"Erros bloqueantes: {len(res.errors)} | Alertas: {len(res.warnings)}",
    ]
    cy = fy + 36
    for ln in lines:
        draw.text((rx, cy), ln, fill=(240, 235, 230), font=f_reg)
        cy += 28

    if res.issues:
        cy += 10
        draw.text((rx, cy), "Ocorrências (até 6):", fill=(250, 184, 3), font=f_bold)
        cy += 28
        for iss in res.issues[:6]:
            col = (245, 90, 90) if iss.severity == "error" else (255, 196, 80)
            draw.text((rx, cy), f"[{iss.severity.upper()}] {iss.code}: {iss.message[:78]}", fill=col, font=f_reg)
            cy += 24

    sheet_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(sheet_path, format="PNG")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Auditoria automática de qualidade para peças SVG/PNG do projeto Design.")
    parser.add_argument("svg", type=Path, help="Arquivo SVG da peça")
    parser.add_argument("--png", type=Path, default=None, help="PNG já renderizado (opcional; se omitido, renderiza temporariamente)")
    parser.add_argument("--sheet", type=Path, default=None, help="Gera prancha visual de revisão (PNG) neste caminho")
    parser.add_argument("--fonts-dir", type=Path, default=None, help="Diretório de fontes OFL locais")
    parser.add_argument("--allow-placeholders", action="store_true", help="Não reprovar campos entre colchetes [...] (útil para templates)")
    parser.add_argument("--allow-custom-fonts", action="store_true", help="Não alertar para fontes fora do par Barlow Condensed / Roboto")
    parser.add_argument("--strict", action="store_true", help="Retorna código 2 se houver alertas (warnings)")
    parser.add_argument("--json", action="store_true", help="Imprime relatório em formato JSON")

    args = parser.parse_args(argv)
    if not args.svg.exists():
        raise SystemExit(f"Arquivo SVG não encontrado: {args.svg}")

    res = audit_svg(
        svg_path=args.svg,
        png_path=args.png,
        allow_placeholders=args.allow_placeholders,
        allow_custom_fonts=args.allow_custom_fonts,
        fonts_dir=args.fonts_dir,
        sheet_path=args.sheet,
    )

    if args.json:
        payload = asdict(res)
        payload["error_count"] = len(res.errors)
        payload["warning_count"] = len(res.warnings)
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        status = "OK" if not res.errors and not res.warnings else ("WARN" if not res.errors else "FAIL")
        print(f"[{status}] {Path(res.svg_path).name} ({res.width}x{res.height}) | SVG={res.svg_size_kb}KB PNG={res.png_size_kb}KB | min_contrast={res.min_contrast_ratio}:1 | fonts={res.fonts_used}")
        for iss in res.issues:
            print(f"  - [{iss.severity.upper()}] {iss.code}: {iss.message}")
        if args.sheet:
            print(f"  -> Prancha de revisão salva em: {args.sheet}")

    if res.errors:
        return 1
    if args.strict and res.warnings:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
