"""Testes da etapa 05 (testes de hipótese e tamanho do efeito)."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy import stats

CAMINHO = Path(__file__).resolve().parents[1] / "etapas" / "05_testes.py"
especificacao = importlib.util.spec_from_file_location("etapa_05_testes", CAMINHO)
etapa = importlib.util.module_from_spec(especificacao)
especificacao.loader.exec_module(etapa)


def amostra_sintetica(fator_gitlab_duracao: float = 3.0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """GitHub com mais incidentes por mês; GitLab com incidentes mais longos."""
    rng = np.random.default_rng(0)
    linhas = []
    for plataforma, por_mes, escala, impacto in (
        ("github", 12, 80.0, "minor"),
        ("gitlab", 6, 80.0 * fator_gitlab_duracao, ""),
    ):
        for indice_mes, mes in enumerate(etapa.MESES):
            for k in range(por_mes + indice_mes % 3):
                linhas.append({
                    "plataforma": plataforma, "id": f"{plataforma}-{mes}-{k}", "mes": mes,
                    "duracao_min": float(rng.lognormal(np.log(escala), 0.8)),
                    "componente_equivalente": "ci_cd" if k % 2 else "git",
                    "impacto": impacto, "origem_componente": "publicado" if plataforma == "github" else "titulo",
                    "retroativo": "true" if (plataforma == "github" and k == 0) else "false",
                })
    unicos = pd.DataFrame(linhas)
    unicos.loc[unicos["retroativo"] == "true", "duracao_min"] = np.nan
    return unicos, unicos.copy()


def test_holm_conhecido() -> None:
    assert etapa.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert etapa.holm([0.5, float("nan")])[0] == pytest.approx(0.5)


@pytest.mark.parametrize(
    ("delta", "esperado"),
    [(0.1, "desprezível"), (-0.2, "pequeno"), (0.4, "médio"), (-0.6, "grande")],
)
def test_magnitude_cliff(delta: float, esperado: str) -> None:
    assert etapa.magnitude_cliff(delta) == esperado


def test_cliff_delta_bate_com_o_u_do_scipy() -> None:
    rng = np.random.default_rng(1)
    x, y = rng.integers(0, 10, 40).astype(float), rng.integers(0, 10, 30).astype(float)

    u = stats.mannwhitneyu(x, y).statistic

    assert etapa.cliff_delta(x, y) == pytest.approx(2 * u / (40 * 30) - 1)
    assert etapa.cliff_delta(np.array([5.0, 6.0]), np.array([1.0, 2.0])) == 1.0
    assert etapa.cliff_delta(np.array([1.0, 2.0]), np.array([1.0, 2.0])) == 0.0


def test_frequencia_igual_nao_rejeita_e_razao_um() -> None:
    serie = np.array([3, 5, 2, 7, 4, 4, 6, 3, 5, 2, 4, 6])

    r = etapa.testar_frequencia(serie, serie, np.random.default_rng(42))

    assert r.wilcoxon_p == 1.0
    assert r.razao_taxas == pytest.approx(1.0)
    assert r.razao_ic == pytest.approx((1.0, 1.0))


def test_duracao_separada_tem_delta_grande() -> None:
    r = etapa.testar_duracao(np.arange(100, 130.0), np.arange(1, 31.0), np.random.default_rng(42))

    assert r.p < 0.001
    assert r.delta == 1.0
    assert r.delta_ic[0] <= 1.0 <= r.delta_ic[1]
    assert r.diferenca_medianas == pytest.approx(99.0)


def test_analisar_produz_principais_componentes_e_sensibilidades() -> None:
    unicos, explodida = amostra_sintetica()

    tabela = etapa.analisar(unicos, explodida, ["ci_cd", "git"])

    principal = tabela[tabela["familia"] == "principal"].set_index("teste")
    assert principal.loc["wilcoxon_pareado_mes", "valor_efeito"] > 1  # GitHub tem mais incidentes
    assert principal.loc["mann_whitney", "valor_efeito"] < 0  # GitLab dura mais
    assert principal.loc["mann_whitney", "decisao"] == "rejeita H0"
    assert principal.loc[["wilcoxon_pareado_mes", "mann_whitney"], "p_holm"].notna().all()
    assert set(tabela.loc[tabela["familia"] == "por_componente", "componente_equivalente"]) == {"ci_cd", "git"}
    recortes = tabela.loc[tabela["familia"] == "sensibilidade"].set_index("recorte")
    assert {"sem_retroativos", "sem_maior_incidente", "so_componente_publicado", "so_major_critical"} <= set(recortes.index)
    # O GitLab não publica impacto nem componente: sensibilidades declaradas como não executadas.
    assert recortes.loc["so_major_critical", "teste"] == "nao_executado"
    assert recortes.loc["so_componente_publicado", "teste"] == "nao_executado"


def test_analisar_e_reprodutivel() -> None:
    unicos, explodida = amostra_sintetica()

    primeira = etapa.analisar(unicos, explodida, ["ci_cd", "git"])
    segunda = etapa.analisar(unicos, explodida, ["ci_cd", "git"])

    pd.testing.assert_frame_equal(primeira, segunda)


def test_sem_maior_incidente_remove_um_por_plataforma() -> None:
    unicos, _ = amostra_sintetica()

    reduzido = etapa.sem_maior_incidente(unicos)

    assert len(reduzido) == len(unicos) - 2
    for plataforma in ("github", "gitlab"):
        maior = unicos.loc[unicos["plataforma"] == plataforma, "duracao_min"].max()
        assert reduzido.loc[reduzido["plataforma"] == plataforma, "duracao_min"].max() < maior


def test_markdown_tem_uma_conclusao_por_hipotese() -> None:
    unicos, explodida = amostra_sintetica()
    tabela = etapa.analisar(unicos, explodida, ["ci_cd", "git"])

    texto = etapa.gerar_markdown(tabela)

    assert "- **Frequência (H-F):** Rejeitamos H₀-F" in texto
    assert "- **Tempo de recuperação (H-R):** Rejeitamos H₀-R" in texto
    assert "do GitLab tendem a durar mais" in texto
