"""Testes da etapa 07 e da seção 7 (issue #112). Nenhum acessa a internet."""

import importlib.util
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

CAMINHO = Path(__file__).resolve().parents[1] / "etapas" / "07_impacto.py"
especificacao = importlib.util.spec_from_file_location("etapa_07_impacto", CAMINHO)
etapa = importlib.util.module_from_spec(especificacao)
especificacao.loader.exec_module(etapa)

T = pd.Timestamp


def incidente(plataforma: str, id_: str, inicio: str, minutos: float, categoria: str = "git") -> dict:
    return {
        "plataforma": plataforma, "id": id_, "componente_equivalente": categoria,
        "inicio_utc": T(inicio), "fim_utc": T(inicio) + pd.Timedelta(minutes=minutos),
        "duracao_min": minutos,
    }


@pytest.fixture
def amostra() -> tuple[pd.DataFrame, pd.DataFrame]:
    unicos = pd.DataFrame([
        incidente("github", "a", "2026-01-01T00:00Z", 60, "ci_cd"),
        incidente("github", "b", "2026-01-01T00:30Z", 60),        # sobrepõe "a" por 30 min
        incidente("github", "c", "2026-02-01T00:00Z", 120, "ci_cd"),
        incidente("gitlab", "x", "2026-03-01T00:00Z", 600, "ci_cd"),
    ])
    return unicos, unicos.copy()


def test_base_medida_conta_incidentes_e_une_janelas(amostra) -> None:
    base = etapa.base_medida(*amostra).set_index(["plataforma", "recorte"])

    gh = base.loc[("github", "equivalentes")]
    assert gh["n_incidentes"] == 3
    assert gh["incidentes_mes"] == pytest.approx(3 / 12)
    assert gh["mediana_min"] == pytest.approx(60)
    # 90 min (a ∪ b) + 120 min (c) = 210 min no ano
    assert gh["horas_unidas_mes"] == pytest.approx(210 / 60 / 12)
    assert base.loc[("github", "ci_cd"), "n_incidentes"] == 2


def test_horas_por_mes_segue_a_regra_do_cenario() -> None:
    base = pd.Series({"incidentes_mes": 10, "q1_min": 30, "mediana_min": 60, "horas_unidas_mes": 25})

    assert etapa.horas_por_mes(base, "otimista") == pytest.approx(5)
    assert etapa.horas_por_mes(base, "central") == pytest.approx(10)
    assert etapa.horas_por_mes(base, "pessimista") == pytest.approx(25)


def test_estimar_usa_numeros_publicos_e_marca_ci_do_gitlab_como_nao_estimavel(amostra) -> None:
    cenarios = etapa.estimar(etapa.base_medida(*amostra))

    def v(indicador, plataforma, cenario="central"):
        linha = cenarios[(cenarios.indicador == indicador) & (cenarios.plataforma == plataforma)
                         & (cenarios.cenario == cenario)]
        return float(linha["valor"].iloc[0])

    horas_gh = v("horas_incidente_por_organizacao_mes", "github")
    assert v("horas_organizacao_afetadas_mes", "github") == pytest.approx(4_000_000 * horas_gh * 0.28)
    horas_ci = v("horas_incidente_ci_por_organizacao_mes", "github")
    assert v("jobs_ci_afetados_mes", "github") == pytest.approx(45.4e9 / 8760 * horas_ci * 0.28)
    assert pd.isna(v("jobs_ci_afetados_mes", "gitlab"))
    assert set(cenarios["cenario"]) == {"otimista", "central", "pessimista"}


def test_fontes_tem_url_e_data_para_todo_numero_publico(amostra) -> None:
    fontes = etapa.tabela_fontes(etapa.base_medida(*amostra))
    publicos = fontes[fontes["tipo"] == "publico"]

    assert len(publicos) == len(etapa.NUMEROS_PUBLICOS)
    assert publicos["url"].str.startswith("https://").all()
    assert (publicos["acesso"] == "2026-11-19").all()
    assert {"publico", "medido", "suposicao"} == set(fontes["tipo"])


def test_secao_7_renderiza_com_os_resultados() -> None:
    app = AppTest.from_string("from secoes import secao_7_impacto as s\ns.render()\n", default_timeout=60).run()

    assert not app.exception
    assert not app.error
    assert app.header[0].value == "7. Impacto"
    assert any("Com" in item.value or "com **4 mi" in item.value for item in app.markdown)


def test_secao_7_sem_resultados_avisa_e_nao_quebra(tmp_path: Path) -> None:
    script = (
        "import dashboard_comum\n"
        "from pathlib import Path\n"
        f"dashboard_comum.PASTA_TABELAS = Path({str(tmp_path)!r})\n"
        "from secoes import secao_7_impacto as s\n"
        "s.render()\n"
    )
    app = AppTest.from_string(script, default_timeout=60).run()

    assert not app.exception
    assert app.header[0].value == "7. Impacto"
    assert app.info


def test_grande_abrevia_milhoes_e_bilhoes() -> None:
    from secoes.secao_7_impacto import grande

    assert grande(16_420_211) == "16,4 mi"
    assert grande(635_411) == "635,4 mil"
    assert grande(45.4e9) == "45,4 bi"
