"""Seção 2 do dashboard (issue #113): pergunta, método e as 7 categorias finais."""

from streamlit.testing.v1 import AppTest

from secoes import secao_2_metodo


def test_secao_2_renderiza_com_a_tabela_das_categorias() -> None:
    app = AppTest.from_string(
        "from secoes import secao_2_metodo as s\ns.render()\n", default_timeout=60
    ).run()

    assert not app.exception
    assert not app.error
    assert app.header[0].value == "2. Pergunta e método"
    assert len(app.dataframe) == 1


def test_sete_categorias_em_ordem_e_com_justificativa() -> None:
    categorias = secao_2_metodo.CATEGORIAS

    assert [nome.split(". ", 1)[1] for nome in categorias["Categoria"]] == [
        "Natureza", "Objetivos", "Abordagem", "Procedimentos", "Tempo", "Controle",
        "Nível de evidência",
    ]
    assert categorias["Justificativa"].str.len().min() > 80
