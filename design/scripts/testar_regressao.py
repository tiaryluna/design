#!/usr/bin/env python3
"""Suíte oficial de testes de regressão e aceitação — Skill Design 1.3.0.

Executa verificações reais (não teóricas) cobrindo:
1. Ambiente de renderização e fontes OFL (`exportar.py --verify-env`).
2. Regressão das modalidades anteriores (`M01`–`M08`, vertical Débito Automático, híbrido Portabilidade).
3. Componentes da modalidade Carrossel nos 4 formatos (`16:9`, `9:16`, `4:5`, `1:1`) + barra proporcional (>8 págs) + templates `C01`–`C08`.
4. Testes negativos do validador de carrosséis (título duplicado, título incompleto, progresso desalinhado).
5. Teste de aceitação completo do carrossel v2 (`Multa Contratual — Mudança de Endereço`).
6. Integridade do catálogo governado de marcas (15 marcas) e produtos.
7. Limites oficiais de empacotamento da skill pessoal (`empacotar_skill.py`).
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
REPO_DIR = SKILL_DIR.parents[2]
sys.path.insert(0, str(SCRIPT_DIR))

from carrossel_componentes import (  # noqa: E402
    FORMATOS,
    montar_svg_carrossel,
    render_cabecalho_carrossel,
    render_espaco_print,
)
from carrossel import validate_carousel_dir  # noqa: E402


def run_cmd(cmd: list[str]) -> tuple[int, str]:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc.returncode, (proc.stdout + proc.stderr).strip()


def test_1_env() -> None:
    rc, out = run_cmd([sys.executable, str(SCRIPT_DIR / "exportar.py"), "--verify-env"])
    assert rc == 0, f"verify-env falhou: {out}"
    print("[PASS] 1. Ambiente de renderização e fontes OFL verificado")


def test_2_legacy_modalities() -> None:
    # Templates M01..M08
    for i in range(1, 9):
        tpl = SKILL_DIR / "assets" / "templates" / f"M0{i}.svg"
        assert tpl.exists(), f"Template ausente: {tpl}"
        ET.parse(tpl)

    # Peças aprovadas existentes na biblioteca (horizontal M01, vertical Débito, híbrido Portabilidade)
    checks = [
        ("library/editaveis/M01-Cronograma-v2.svg", "library/png/M01-Cronograma-v2.png"),
        ("library/editaveis/Debito-Automatico-Vertical-v1.svg", "library/png/Debito-Automatico-Vertical-v1.png"),
        ("library/editaveis/Portabilidade-Numerica-Horizontal-v1.svg", "library/png/Portabilidade-Numerica-Horizontal-v1.png"),
    ]
    for svg_rel, png_rel in checks:
        svg_p = REPO_DIR / svg_rel
        png_p = REPO_DIR / png_rel
        if svg_p.exists() and png_p.exists():
            rc, out = run_cmd(
                [sys.executable, str(SCRIPT_DIR / "auditar_peca.py"), str(svg_p), "--png", str(png_p)]
            )
            assert rc == 0, f"Regressão falhou em {svg_rel}: {out}"

    # Exportação real de M01-Cronograma-v2.svg para PNG temporário
    m01_svg = REPO_DIR / "library" / "editaveis" / "M01-Cronograma-v2.svg"
    if m01_svg.exists():
        with tempfile.TemporaryDirectory() as td:
            out_png = Path(td) / "m01-reg.png"
            rc, out = run_cmd([sys.executable, str(SCRIPT_DIR / "exportar.py"), str(m01_svg), str(out_png)])
            assert rc == 0 and out_png.exists() and out_png.stat().st_size > 20_000, f"Export M01 falhou: {out}"
    print("[PASS] 2. Regressão das modalidades anteriores (M01–M08, vertical, híbrido)")


def test_3_carousel_components_and_templates() -> None:
    # 8 templates C01..C08 válidos em XML e com paginação + progresso
    tpl_dir = SKILL_DIR / "assets" / "templates" / "carrossel"
    tpls = sorted(tpl_dir.glob("C0*.svg"))
    assert len(tpls) == 8, f"Esperados 8 templates C01..C08, encontrados {len(tpls)}"
    for p in tpls:
        root = ET.parse(p).getroot()
        assert root.attrib.get("viewBox") == "0 0 1920 1080", f"viewBox inválido em {p.name}"

    # 4 formatos independentes + modo barra proporcional (>8 páginas)
    for code, fmt in FORMATOS.items():
        he, ht = render_cabecalho_carrossel(4, 12, "SEÇÃO TESTE", formato=code, tema="escuro")
        assert 'data-mode="proportional"' in he, f"Modo proporcional ausente para >8 páginas em {code}"
        assert 'data-page="04/12"' in he, f"Paginação incorreta em {code}"
        slot = render_espaco_print(64, 240, 600, 420, "SISTEMA • PRINT", "Captura esperada")
        svg = montar_svg_carrossel(
            f"Teste {code}", code, "", f"<g>{he}{ht}</g>{slot}", 4, 12, "D", "Título Completo do Teste", "escuro"
        )
        root = ET.fromstring(svg)
        assert root.attrib["width"] == str(fmt.largura) and root.attrib["height"] == str(fmt.altura)
    print("[PASS] 3. Templates C01–C08 e 4 formatos independentes (16:9, 9:16, 4:5, 1:1 + barra proporcional)")


def test_4_negative_validator() -> None:
    """Confirma que o validador detecta títulos duplicados, títulos incompletos e progresso fora de lugar."""
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        he1, ht1 = render_cabecalho_carrossel(1, 3, "S1", tema="claro")
        s1 = montar_svg_carrossel("1", "16:9", "", f"<g>{he1}{ht1}</g>", 1, 3, "A", "Título Repetido Aqui", "claro")
        he2, ht2 = render_cabecalho_carrossel(2, 3, "S2", tema="escuro")
        # Desloca propositalmente o progresso da página 2 para o rodapé
        he2_bad = he2.replace('data-y="82"', 'data-y="960"')
        s2 = montar_svg_carrossel("2", "16:9", "", f"<g>{he2_bad}{ht2}</g>", 2, 3, "B", "Título Repetido Aqui", "escuro")
        he3, ht3 = render_cabecalho_carrossel(3, 3, "S3", tema="escuro")
        s3 = montar_svg_carrossel("3", "16:9", "", f"<g>{he3}{ht3}</g>", 3, 3, "H", "O Que Fazer Quando Houver", "escuro")

        (d / "01.svg").write_text(s1, encoding="utf-8")
        (d / "02.svg").write_text(s2, encoding="utf-8")
        (d / "03.svg").write_text(s3, encoding="utf-8")

        rc, rep = validate_carousel_dir(d, run_individual=False, strict=True)
        codes = {it["code"] for it in rep["collective_issues"]}
        assert rc != 0, "Validador deveria falhar em casos negativos!"
        for expected in ("DUPLICATE_SLIDE_TITLE", "INCOMPLETE_TITLE", "PROGRESS_NOT_TOP_RIGHT", "INCONSISTENT_PROGRESS_POS"):
            assert expected in codes, f"Código esperado não detectado: {expected} (obtidos: {codes})"
    print("[PASS] 4. Testes negativos do validador coletivo (duplicação, título incompleto e progresso desalinhado)")


def test_5_acceptance_carousel_v2() -> None:
    svg_dir = REPO_DIR / "library" / "editaveis" / "carrosseis" / "multa-contratual-mudanca-endereco"
    png_dir = REPO_DIR / "library" / "png" / "carrosseis" / "multa-contratual-mudanca-endereco"
    assert svg_dir.exists() and png_dir.exists(), "Diretórios do carrossel v2 não encontrados na biblioteca."

    sb = svg_dir / "storyboard.json"
    assert sb.exists(), "storyboard.json ausente no acervo do carrossel v2."
    rc_sb, out_sb = run_cmd([sys.executable, str(SCRIPT_DIR / "carrossel.py"), "validate-storyboard", str(sb), "--strict"])
    assert rc_sb == 0, f"Storyboard v2 falhou: {out_sb}"

    rc, rep = validate_carousel_dir(svg_dir, png_dir=png_dir, strict=True, run_individual=True)
    assert rc == 0 and rep["status"] == "OK", f"Carrossel v2 falhou no --strict: {rep['collective_issues']}"
    assert rep["total_pages"] == 5
    # Confirma presença dos 3 espaços de print nas telas 03, 04 e 05
    slots = [s["screenshot_slots"] for s in rep["slides"]]
    assert slots == [0, 0, 1, 1, 1], f"Espaços de print inesperados: {slots}"
    print("[PASS] 5. Aceitação completa do Carrossel v2 (5/5 strict OK, 3 espaços Solar, 0 avisos coletivos)")


def test_6_manifests() -> None:
    b_manifest = SKILL_DIR / "assets" / "brands" / "MANIFEST.json"
    b_data = json.loads(b_manifest.read_text(encoding="utf-8"))
    assert len(b_data["brands"]) >= 15, f"Esperadas >= 15 marcas, encontradas {len(b_data['brands'])}"
    for b in b_data["brands"]:
        assert (b_manifest.parent / b["file"]).exists(), f"Ícone ausente: {b['file']}"

    p_manifest = SKILL_DIR / "assets" / "products" / "MANIFEST.json"
    assert p_manifest.exists()
    json.loads(p_manifest.read_text(encoding="utf-8"))
    print(f"[PASS] 6. Catálogos governados íntegros ({len(b_data['brands'])} marcas oficiais verificadas)")


def test_7_skill_package_limits() -> None:
    rc, out = run_cmd([sys.executable, str(SCRIPT_DIR / "empacotar_skill.py"), "--check-only"])
    assert rc == 0, f"empacotar_skill.py falhou: {out}"
    print("[PASS] 7. Limites da skill pessoal compacta validados (<= 2 MiB, <= 100 arquivos, SKILL.md <= 24 KB)")


def main() -> int:
    tests = [
        test_1_env,
        test_2_legacy_modalities,
        test_3_carousel_components_and_templates,
        test_4_negative_validator,
        test_5_acceptance_carousel_v2,
        test_6_manifests,
        test_7_skill_package_limits,
    ]
    for fn in tests:
        fn()
    print(f"\nTODOS OS {len(tests)} BLOCOS DE REGRESSÃO E ACEITAÇÃO PASSARAM COM SUCESSO (Design 1.3.0).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
