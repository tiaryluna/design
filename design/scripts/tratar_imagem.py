#!/usr/bin/env python3
"""Utilitário de tratamento e inspeção de imagens para o projeto Design (v1.2.0).

Subcomandos disponíveis:
- inspect        Verifica dimensões, modo de cor, transparência e alerta de baixa resolução.
- prepare-bg     Ajusta fundo gerado para WxH exato (LANCZOS) com granulação opcional controlada.
- app-icon       Prepara ícone oficial de aplicativo (crop opcional de borda + retina PNG + cantos).
- clean-cutout   Remove halos claros/escuros de borda em recortes PNG com transparência.
- fetch-app-icon Baixa ícone oficial 512x512 da App Store (Brasil) com metadados de origem.

Exemplos:
    python3 scripts/tratar_imagem.py inspect library/originais/Soundbox.webp --min-width 800
    python3 scripts/tratar_imagem.py prepare-bg fundo.jpg fundo-1080x608.jpg --size 1080x608 --grain 3
    python3 scripts/tratar_imagem.py app-icon bb.jpg bb-192.png --size 192 --crop-pct 0.065
    python3 scripts/tratar_imagem.py fetch-app-icon "Banco do Brasil" /tmp/bb.jpg
"""

from __future__ import annotations

import argparse
import json
import random
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps


def cmd_inspect(args: argparse.Namespace) -> int:
    path: Path = args.src
    if not path.exists():
        raise SystemExit(f"Arquivo não encontrado: {path}")
    with Image.open(path) as im:
        w, h = im.size
        has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        kb = path.stat().st_size / 1024
        ratio = round(w / h, 3) if h else 0.0
        status = "OK" if w >= args.min_width else "LOW_RES"
        print(
            f"[{status}] {path.name}: {w}x{h} px (ratio {ratio}) | mode={im.mode} | "
            f"alpha={has_alpha} | size={kb:.1f} KB"
        )
        if w < args.min_width:
            print(
                f"  [WARN] Largura ({w} px) abaixo do mínimo recomendado ({args.min_width} px). "
                "Evite ampliação excessiva ou solicite original em maior resolução."
            )
            return 2 if args.strict else 0
    return 0


def apply_subtle_grain(im: Image.Image, strength: int, seed: int = 42) -> Image.Image:
    if strength <= 0:
        return im
    rgb = im.convert("RGB")
    w, h = rgb.size
    rng = random.Random(seed)
    # Build tiled 256x256 monochrome noise patch for fast, natural film grain
    tw, th = min(256, w), min(256, h)
    noise_vals = [max(0, min(255, 128 + int(rng.gauss(0, strength * 2.2)))) for _ in range(tw * th)]
    tile = Image.new("L", (tw, th))
    tile.putdata(noise_vals)

    full_noise = Image.new("L", (w, h))
    for y in range(0, h, th):
        for x in range(0, w, tw):
            full_noise.paste(tile, (x, y))

    # Overlay centered around 128 onto RGB channels
    r, g, b = rgb.split()
    def blend_ch(ch: Image.Image) -> Image.Image:
        return Image.eval(
            Image.blend(ch, full_noise, alpha=min(0.22, strength * 0.015)),
            lambda v: v,
        )
    return Image.merge("RGB", (blend_ch(r), blend_ch(g), blend_ch(b)))


def cmd_prepare_bg(args: argparse.Namespace) -> int:
    try:
        tw, th = (int(x) for x in args.size.lower().split("x", 1))
    except Exception:
        raise SystemExit(f"Formato --size inválido: {args.size!r} (use LARGURAxALTURA, ex.: 1080x608)")

    with Image.open(args.src) as im:
        fitted = ImageOps.fit(im.convert("RGB"), (tw, th), method=Image.Resampling.LANCZOS)
        if args.grain > 0:
            fitted = apply_subtle_grain(fitted, args.grain)
        args.dst.parent.mkdir(parents=True, exist_ok=True)
        ext = args.dst.suffix.lower()
        if ext == ".png":
            fitted.save(args.dst, format="PNG", optimize=True)
        elif ext == ".webp":
            fitted.save(args.dst, format="WEBP", quality=args.quality, method=6)
        else:
            fitted.save(args.dst, format="JPEG", quality=args.quality, optimize=True)

    print(f"{args.dst}: {tw}x{th} px (grain={args.grain}, {args.dst.stat().st_size / 1024:.1f} KB)")
    return 0


def cmd_app_icon(args: argparse.Namespace) -> int:
    with Image.open(args.src) as im:
        im = im.convert("RGBA")
        w, h = im.size
        if args.crop_pct > 0:
            dx = int(round(w * args.crop_pct))
            dy = int(round(h * args.crop_pct))
            im = im.crop((dx, dy, w - dx, h - dy))
        side = args.size
        im = ImageOps.fit(im, (side, side), method=Image.Resampling.LANCZOS)

        if args.radius > 0:
            # 4x supersampled rounded mask for smooth edges
            ss = 4
            mask = Image.new("L", (side * ss, side * ss), 0)
            draw = ImageDraw.Draw(mask)
            draw.rounded_rectangle([0, 0, side * ss - 1, side * ss - 1], radius=args.radius * ss, fill=255)
            mask = mask.resize((side, side), Image.Resampling.LANCZOS)
            out = Image.new("RGBA", (side, side), (0, 0, 0, 0))
            out.paste(im, (0, 0), mask)
            im = out

        args.dst.parent.mkdir(parents=True, exist_ok=True)
        im.save(args.dst, format="PNG", optimize=True)

    print(
        f"{args.dst}: {side}x{side} px (crop={args.crop_pct}, radius={args.radius}, "
        f"{args.dst.stat().st_size / 1024:.1f} KB)"
    )
    return 0


def cmd_clean_cutout(args: argparse.Namespace) -> int:
    with Image.open(args.src) as im:
        rgba = im.convert("RGBA")
        r, g, b, a = rgba.split()
        if args.erode > 0:
            # MinFilter trims 1-2px of harsh white/black fringe on alpha boundary
            ksize = args.erode * 2 + 1
            a = a.filter(ImageFilter.MinFilter(size=ksize))
        if args.feather > 0:
            a = a.filter(ImageFilter.GaussianBlur(radius=args.feather))
        cleaned = Image.merge("RGBA", (r, g, b, a))
        args.dst.parent.mkdir(parents=True, exist_ok=True)
        cleaned.save(args.dst, format="PNG", optimize=True)
    print(f"{args.dst}: recorte limpo (erode={args.erode}, feather={args.feather}, {args.dst.stat().st_size / 1024:.1f} KB)")
    return 0


def cmd_fetch_app_icon(args: argparse.Namespace) -> int:
    url = (
        f"https://itunes.apple.com/search?term={urllib.parse.quote(args.term)}"
        f"&country={urllib.parse.quote(args.country)}&entity=software&limit=8"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "DesignSkill/1.2"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.loads(r.read().decode("utf-8"))

    results = data.get("results", [])
    if not results:
        raise SystemExit(f"Nenhum aplicativo encontrado na App Store ({args.country}) para: {args.term!r}")

    chosen = None
    skip_words = ("empresas", "pj", "corporate", "token", "maquininha", "corretora", "funci", "consignado")
    for item in results:
        tname = item.get("trackName", "").lower()
        if not any(w in tname for w in skip_words):
            chosen = item
            break
    chosen = chosen or results[0]

    icon_url = chosen.get("artworkUrl512") or chosen.get("artworkUrl100")
    if not icon_url:
        raise SystemExit("Resultado sem URL de ícone disponível.")

    args.dst.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(icon_url, args.dst)
    meta = {
        "term": args.term,
        "trackName": chosen.get("trackName"),
        "artistName": chosen.get("artistName"),
        "trackId": chosen.get("trackId"),
        "sourceUrl": icon_url,
        "savedTo": str(args.dst),
    }
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Tratamento e inspeção de imagens para o projeto Design.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ins = sub.add_parser("inspect", help="Inspeciona resolução, modo e transparência de uma imagem")
    p_ins.add_argument("src", type=Path)
    p_ins.add_argument("--min-width", type=int, default=800)
    p_ins.add_argument("--strict", action="store_true")
    p_ins.set_defaults(func=cmd_inspect)

    p_bg = sub.add_parser("prepare-bg", help="Redimensiona/enquadra fundo com granulação opcional")
    p_bg.add_argument("src", type=Path)
    p_bg.add_argument("dst", type=Path)
    p_bg.add_argument("--size", required=True, help="Dimensão alvo LARGURAxALTURA (ex.: 1080x608)")
    p_bg.add_argument("--grain", type=int, default=0, help="Intensidade de granulação sutil (0-12)")
    p_bg.add_argument("--quality", type=int, default=92)
    p_bg.set_defaults(func=cmd_prepare_bg)

    p_ico = sub.add_parser("app-icon", help="Prepara ícone oficial de aplicativo em PNG retina")
    p_ico.add_argument("src", type=Path)
    p_ico.add_argument("dst", type=Path)
    p_ico.add_argument("--size", type=int, default=192)
    p_ico.add_argument("--crop-pct", type=float, default=0.0, help="Recorte percentual nas bordas (ex.: 0.065)")
    p_ico.add_argument("--radius", type=int, default=0, help="Raio opcional dos cantos arredondados em px")
    p_ico.set_defaults(func=cmd_app_icon)

    p_cut = sub.add_parser("clean-cutout", help="Limpa halos na borda de recortes PNG transparentes")
    p_cut.add_argument("src", type=Path)
    p_cut.add_argument("dst", type=Path)
    p_cut.add_argument("--erode", type=int, default=1)
    p_cut.add_argument("--feather", type=float, default=0.6)
    p_cut.set_defaults(func=cmd_clean_cutout)

    p_fetch = sub.add_parser("fetch-app-icon", help="Obtém ícone oficial 512x512 da App Store (BR)")
    p_fetch.add_argument("term", type=str)
    p_fetch.add_argument("dst", type=Path)
    p_fetch.add_argument("--country", type=str, default="br")
    p_fetch.set_defaults(func=cmd_fetch_app_icon)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
