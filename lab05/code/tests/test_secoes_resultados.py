"""Seções 3 a 6 do dashboard (issue #110): abrem com os resultados versionados e não quebram sem eles."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import dashboard_comum

SECOES = {
    "secao_3_dados": "3. Dados e coleta",
    "secao_4_frequencia": "4. Frequência",
    "secao_5_recuperacao": "5. Tempo de recuperação",
    "secao_6_triangulacao": "6. Triangulação",
}


@pytest.mark.parametrize(("modulo", "titulo"), SECOES.items())
def test_secao_renderiza_com_os_resultados(modulo: str, titulo: str) -> None:
    app = AppTest.from_string(
        f"from secoes import {modulo}\n{modulo}.render()\n", default_timeout=60
    ).run()

    assert not app.exception
    assert not app.error
    assert app.header[0].value == titulo


@pytest.mark.parametrize(("modulo", "titulo"), SECOES.items())
def test_secao_sem_resultados_avisa_e_nao_quebra(modulo: str, titulo: str, tmp_path: Path) -> None:
    script = (
        "import dashboard_comum\n"
        "from pathlib import Path\n"
        f"dashboard_comum.PASTA_TABELAS = Path({str(tmp_path)!r})\n"
        f"from secoes import {modulo} as s\n"
        f"s.ARQUIVO_RESUMO_COLETA = Path({str(tmp_path / 'nao_existe.json')!r})\n"
        "s.render()\n"
    )

    app = AppTest.from_string(script, default_timeout=60).run()

    assert not app.exception
    assert app.header[0].value == titulo
    assert app.info, "a seção deve explicar que falta rodar o comando único"


def test_secao_markdown_e_conclusao(tmp_path: Path) -> None:
    (tmp_path / "testes.md").write_text(
        "# T\n\n## Conclusões\n\n- **Frequência (H-F):** frase F.\n"
        "- **Tempo de recuperação (H-R):** frase R.\n\n## Outra\n\nx\n",
        encoding="utf-8",
    )

    assert dashboard_comum.conclusao_testes("H-F", tmp_path) == "frase F."
    assert dashboard_comum.conclusao_testes("H-R", tmp_path) == "frase R."
    assert dashboard_comum.secao_markdown("## A\n\num\n## B\n\ndois", "B") == "dois"
    assert dashboard_comum.conclusao_testes("H-F", tmp_path / "nada") is None


def test_formatar_usa_virgula_decimal() -> None:
    assert dashboard_comum.formatar(1234.5, 1) == "1.234,5"
