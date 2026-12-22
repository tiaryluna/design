#!/usr/bin/env python3
"""Empacotador e validador da skill pessoal compacta Design (Antigravity).

Gera um diretório pronto para `update_skill` / `Customizations > Skills` a partir
da skill completa em `.agents/skills/design/`, excluindo apenas os binários pesados
(`assets/approved/*.png` e `assets/refs/*.webp`) que permanecem no repositório
privado e no backup do Google Drive.

Valida automaticamente todos os limites oficiais do Antigravity:
- Tamanho total do pacote <= 2 MiB (2.097.152 bytes)
- Quantidade total de arquivos <= 100
- Corpo de SKILL.md <= 24.000 bytes (alerta acima de 500 linhas)
- Frontmatter YAML válido: `name` (<= 64 chars) e `description` (<= 1.024 chars)
- Presença obrigatória das licenças OFL junto às fontes e dos scripts principais

Uso:
    python3 scripts/empacotar_skill.py --out /tmp/design-personal-skill
    python3 scripts/empacotar_skill.py --check-only
"""

from __future__ import annotations

import argparse
import re
import shutil
import tempfile
from pathlib import Path

MAX_BUNDLE_BYTES = 2 * 1024 * 1024  # 2 MiB
MAX_BUNDLE_FILES = 100
MAX_SKILL_BODY_BYTES = 24_000
RECOMMENDED_MAX_LINES = 500
MAX_NAME_CHARS = 64
MAX_DESC_CHARS = 1024

COMPACT_INCLUDE_GLOBS = [
    "SKILL.md",
    "references/*.md",
    "scripts/*.py",
    "assets/fonts/**/*.ttf",
    "assets/fonts/**/OFL.txt",
    "assets/templates/*.svg",
    "assets/templates/carrossel/*.svg",
    "assets/approved/M01.svg",
    "assets/brands/MANIFEST.json",
    "assets/products/MANIFEST.json",
    "assets/icon.svg",
]


def parse_frontmatter(skill_md: Path) -> tuple[dict[str, str], str]:
    text = skill_md.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.DOTALL)
    if not m:
        raise ValueError("SKILL.md não possui bloco YAML frontmatter válido (--- ... ---).")
    fm_raw, body = m.group(1), m.group(2)

    data: dict[str, str] = {}
    current_key: str | None = None
    buf: list[str] = []

    def flush() -> None:
        nonlocal current_key, buf
        if current_key is not None:
            val = " ".join(s.strip() for s in buf if s.strip())
            data[current_key] = val.strip().strip('"').strip("'")
        current_key = None
        buf = []

    for line in fm_raw.splitlines():
        km = re.match(r"^([a-zA-Z0-9_-]+):\s*(.*)$", line)
        if km and not line.startswith(" "):
            flush()
            current_key = km.group(1)
            rest = km.group(2).strip()
            if rest not in (">-", ">", "|", "|-", ""):
                buf.append(rest)
        elif current_key is not None:
            buf.append(line)
    flush()
    return data, body


def validate_skill_md(skill_dir: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return [f"SKILL.md não encontrado em {skill_dir}"], warnings

    try:
        fm, body = parse_frontmatter(skill_md)
    except ValueError as exc:
        return [str(exc)], warnings

    name = fm.get("name", "")
    desc = fm.get("description", "")
    if not name:
        errors.append("Frontmatter sem campo 'name'.")
    elif len(name) > MAX_NAME_CHARS:
        errors.append(f"Campo 'name' excede {MAX_NAME_CHARS} caracteres ({len(name)}).")

    if not desc:
        errors.append("Frontmatter sem campo 'description'.")
    elif len(desc) > MAX_DESC_CHARS:
        errors.append(f"Campo 'description' excede {MAX_DESC_CHARS} caracteres ({len(desc)}).")

    body_bytes = len(body.encode("utf-8"))
    total_lines = len(skill_md.read_text(encoding="utf-8").splitlines())
    if body_bytes > MAX_SKILL_BODY_BYTES:
        errors.append(f"Corpo de SKILL.md ({body_bytes} B) excede o limite de {MAX_SKILL_BODY_BYTES} B.")
    if total_lines > RECOMMENDED_MAX_LINES:
        warnings.append(f"SKILL.md tem {total_lines} linhas (recomendado <= {RECOMMENDED_MAX_LINES}).")

    # Verify relative file references mentioned in backticks exist in the full skill directory
    for ref in sorted(set(re.findall(r"`((?:references|scripts|assets)/[A-Za-z0-9_./-]+)`", body))):
        if "*" in ref:
            continue
        if not (skill_dir / ref).exists():
            errors.append(f"Referência relativa em SKILL.md não existe no repositório: {ref}")

    return errors, warnings


def collect_compact_files(skill_dir: Path) -> list[Path]:
    collected: set[Path] = set()
    for pattern in COMPACT_INCLUDE_GLOBS:
        for p in skill_dir.glob(pattern):
            if p.is_file() and "__pycache__" not in p.parts:
                collected.add(p)
    return sorted(collected)


def package_skill(skill_dir: Path, out_dir: Path | None, check_only: bool = False) -> int:
    errors, warnings = validate_skill_md(skill_dir)
    files = collect_compact_files(skill_dir)

    if not any(f.name == "OFL.txt" for f in files):
        errors.append("Nenhuma licença OFL.txt encontrada para as fontes incluídas.")
    if not any(f.name == "exportar.py" for f in files):
        errors.append("Script scripts/exportar.py não encontrado no pacote.")

    total_bytes = sum(f.stat().st_size for f in files)
    total_files = len(files)

    if total_bytes > MAX_BUNDLE_BYTES:
        errors.append(f"Pacote compacto ({total_bytes} B) excede o limite de 2 MiB ({MAX_BUNDLE_BYTES} B).")
    if total_files > MAX_BUNDLE_FILES:
        errors.append(f"Pacote compacto ({total_files} arquivos) excede o limite de {MAX_BUNDLE_FILES} arquivos.")

    skill_md_bytes = (skill_dir / "SKILL.md").stat().st_size if (skill_dir / "SKILL.md").exists() else 0
    skill_md_lines = len((skill_dir / "SKILL.md").read_text(encoding="utf-8").splitlines()) if (skill_dir / "SKILL.md").exists() else 0

    print(f"Origem: {skill_dir}")
    print(
        f"Pacote compacto: {total_bytes:,} bytes ({total_bytes / MAX_BUNDLE_BYTES * 100:.1f}% de 2 MiB) | "
        f"{total_files} arquivos ({total_files}/{MAX_BUNDLE_FILES})"
    )
    print(f"SKILL.md: {skill_md_bytes:,} bytes (limite 24.000 B) | {skill_md_lines} linhas (recomendado <= 500)")

    for w in warnings:
        print(f"  [WARN] {w}")
    for e in errors:
        print(f"  [ERROR] {e}")

    if errors:
        return 1

    if not check_only:
        assert out_dir is not None
        if out_dir.exists():
            shutil.rmtree(out_dir)
        for src in files:
            rel = src.relative_to(skill_dir)
            dst = out_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        print(f"Pacote gravado em: {out_dir} ({total_files} arquivos, {total_bytes / 1024:.1f} KB)")

    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Empacota e valida a skill pessoal compacta Design.")
    parser.add_argument(
        "--skill-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Diretório da skill completa (padrão: pasta raiz desta skill)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Diretório de destino para o pacote compacto (ex.: /tmp/design-personal-skill)",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Apenas valida limites e integridade sem gravar arquivos",
    )

    args = parser.parse_args(argv)
    if not args.check_only and args.out is None:
        args.out = Path(tempfile.gettempdir()) / "design-personal-skill"

    return package_skill(args.skill_dir.resolve(), args.out, check_only=args.check_only)


if __name__ == "__main__":
    raise SystemExit(main())
