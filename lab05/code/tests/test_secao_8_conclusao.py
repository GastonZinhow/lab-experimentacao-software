"""Contrato da seção 8 do dashboard (issue #114)."""

from streamlit.testing.v1 import AppTest


def test_secao_8_renderiza_resposta_hipoteses_e_limites() -> None:
    app = AppTest.from_string(
        "from secoes import secao_8_conclusao\nsecao_8_conclusao.render()\n",
        default_timeout=60,
    ).run()

    assert not app.exception
    assert not app.error
    assert app.header[0].value == "8. Ameaças e conclusão"
    texto = " ".join(elemento.value for elemento in app.markdown)
    assert "1,56 vez mais incidentes" in texto
    assert "190,0" in texto and "78,8" in texto
    assert "1 requisição por segundo" in texto
