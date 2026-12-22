#!/usr/bin/env python3
"""Embute fontes OFL (@font-face base64) usadas em um SVG editável do projeto Design.

Resolve a substituição de fontes em visualizadores web (como o preview de SVG do
Antigravity Web ou navegadores sem Barlow Condensed / Roboto instalados), mantendo
todos os elementos <text> 100% editáveis no Inkscape e outros editores vetoriais.

Uso:
    python3 scripts/embutir_fontes.py entrada.svg [saida.svg]
    (se saida.svg for omitido, atualiza entrada.svg no local)
"""

from __future__ import annotations

import argparse
import base64
import re
from pathlib import Path
from xml.etree import ElementTree as ET

FONT_CATALOG = [
    ("Barlow Condensed", "400", "normal", "barlow-condensed/BarlowCondensed_400Regular.ttf"),
    ("Barlow Condensed", "400", "italic", "barlow-condensed/BarlowCondensed_400Regular_Italic.ttf"),
    ("Barlow Condensed", "700", "normal", "barlow-condensed/BarlowCondensed_700Bold.ttf"),
    ("Barlow Condensed", "700", "italic", "barlow-condensed/BarlowCondensed_700Bold_Italic.ttf"),
    ("Roboto", "400", "normal", "roboto/Roboto_400Regular.ttf"),
    ("Roboto", "400", "italic", "roboto/Roboto_400Regular_Italic.ttf"),
    ("Roboto", "700", "normal", "roboto/Roboto_700Bold.ttf"),
    ("Roboto", "700", "italic", "roboto/Roboto_700Bold_Italic.ttf"),
]


def detect_used_faces(svg_text: str) -> set[tuple[str, str, str]]:
    root = ET.fromstring(svg_text)
    used: set[tuple[str, str, str]] = set()

    def parse_style(elem: ET.Element) -> dict[str, str]:
        d: dict[str, str] = {}
        for part in elem.get("style", "").split(";"):
            if ":" in part:
                k, v = part.split(":", 1)
                d[k.strip().lower()] = v.strip()
        for k in ("font-family", "font-weight", "font-style"):
            if elem.get(k) is not None:
                d[k] = elem.get(k, "")
        return d

    def walk(elem: ET.Element, inherited: dict[str, str]) -> None:
        merged = dict(inherited)
        merged.update(parse_style(elem))
        tag = elem.tag.split("}")[-1]
        if tag in ("text", "tspan"):
            ff_raw = merged.get("font-family", "")
            primary = ff_raw.split(",")[0].strip().strip("'\"").lower()
            if primary in ("barlow condensed", "roboto"):
                fam = "Barlow Condensed" if primary == "barlow condensed" else "Roboto"
                fw_raw = merged.get("font-weight", "400").lower()
                fw = "700" if fw_raw in ("bold", "700", "800", "900") else "400"
                fs_raw = merged.get("font-style", "normal").lower()
                fs = "italic" if fs_raw in ("italic", "oblique") else "normal"
                used.add((fam, fw, fs))
        for child in elem:
            walk(child, merged)

    walk(root, {})
    return used


def embed_fonts(src: Path, dst: Path, fonts_dir: Path, embed_all: bool = False) -> tuple[int, float]:
    svg_text = src.read_text(encoding="utf-8")
    used = {(f, w, s) for f, w, s, _ in FONT_CATALOG} if embed_all else detect_used_faces(svg_text)

    rules: list[str] = []
    embedded = 0
    for family, weight, style, rel_path in FONT_CATALOG:
        if (family, weight, style) not in used:
            continue
        ttf = fonts_dir / rel_path
        if not ttf.exists():
            continue
        b64 = base64.b64encode(ttf.read_bytes()).decode("ascii")
        rules.append(
            f"      @font-face {{ font-family: '{family}'; font-weight: {weight}; font-style: {style}; "
            f"src: url('data:font/ttf;base64,{b64}') format('truetype'); }}"
        )
        embedded += 1

    if not rules:
        dst.write_text(svg_text, encoding="utf-8")
        return 0, dst.stat().st_size / 1024

    # Remove previously embedded @font-face style block marked by this script (or exact match)
    svg_text = re.sub(
        r"\s*<style[^>]*data-design-fonts=[\"']1[\"'][^>]*>.*?</style>\n?",
        "",
        svg_text,
        flags=re.DOTALL,
    )
    style_block = (
        '    <style type="text/css" data-design-fonts="1"><![CDATA[\n'
        + "\n".join(rules)
        + "\n    ]]></style>\n"
    )

    if "<defs>" in svg_text:
        svg_text = svg_text.replace("<defs>\n", "<defs>\n" + style_block, 1)
        if 'data-design-fonts="1"' not in svg_text:
            svg_text = svg_text.replace("<defs>", "<defs>\n" + style_block, 1)
    else:
        svg_text = re.sub(r"(<svg\b[^>]*>)", r"\1\n  <defs>\n" + style_block + "  </defs>", svg_text, count=1)

    dst.write_text(svg_text, encoding="utf-8")
    return embedded, dst.stat().st_size / 1024


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Embute fontes OFL (@font-face) em SVGs do projeto Design.")
    parser.add_argument("src", type=Path, help="Arquivo SVG de entrada")
    parser.add_argument("dst", nargs="?", type=Path, default=None, help="Arquivo SVG de saída (padrão: sobrescreve entrada)")
    parser.add_argument(
        "--fonts-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "assets" / "fonts",
        help="Diretório de fontes OFL (padrão: ../assets/fonts)",
    )
    parser.add_argument("--all", action="store_true", help="Embute todos os 8 arquivos TTF (padrão: apenas pesos usados)")
    args = parser.parse_args(argv)

    dst = args.dst or args.src
    count, kb = embed_fonts(args.src, dst, args.fonts_dir, embed_all=args.all)
    print(f"{dst}: {count} fontes OFL embutidas ({kb:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
