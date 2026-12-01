"""Etapa 07: estimativa de impacto para usuários e empresas (issue #112).

Traduz H-F (frequência) e H-R (tempo de recuperação) em horas e em jobs de CI.
A conta é sempre ``base medida × número público × suposição``:

* **base medida** (dos nossos dados, componentes equivalentes): incidentes por
  mês, Q1/mediana da duração e horas do ano com incidente aberto (janelas
  unidas, mesma regra da etapa 06);
* **números públicos** (``lab05/docs/criterios.md``, acesso em 19/11/2026):
  organizações de cada plataforma e jobs do GitHub Actions por ano;
* **suposições** em três cenários:

  ============  =============================  ===========================
  cenário       horas de incidente por mês      fração de quem é afetado
  ============  =============================  ===========================
  otimista      incidentes/mês × Q1 da duração  5% (suposição do grupo)
  central       incidentes/mês × mediana        28% (média no incidente de
                                                Actions de 09/11/2026)
  pessimista    horas unidas medidas (inclui    65% (pico no mesmo
                caudas e incidentes longos)     incidente)
  ============  =============================  ===========================

Saídas: ``resultados/tabelas/impacto_cenarios.csv``,
``resultados/tabelas/impacto_fontes.csv`` e ``resultados/figuras/impacto.html``.
A etapa só lê ``dados/`` e não acessa a internet.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

PASTA_CODIGO = Path(__file__).resolve().parents[1]
if str(PASTA_CODIGO) not in sys.path:
    sys.path.insert(0, str(PASTA_CODIGO))

PASTA_TABELAS = PASTA_CODIGO / "resultados" / "tabelas"
ARQUIVO_CENARIOS = PASTA_TABELAS / "impacto_cenarios.csv"
ARQUIVO_FONTES = PASTA_TABELAS / "impacto_fontes.csv"
ARQUIVO_FIGURA = PASTA_CODIGO / "resultados" / "figuras" / "impacto.html"

PLATAFORMAS = ("github", "gitlab")
CORES = {"github": "#6e40c9", "gitlab": "#fc6d26"}
NOMES = {"github": "GitHub.com", "gitlab": "GitLab.com"}
MESES_JANELA = 12
HORAS_ANO = 365 * 24
INICIO_JANELA = pd.Timestamp("2025-11-01T00:00:00Z")
FIM_JANELA = pd.Timestamp("2026-11-01T00:00:00Z")
DATA_ACESSO = "2026-11-19"

URL_INCIDENTE_ACTIONS = "https://www.githubstatus.com/incidents/tp8cghg7tlc4"
URL_OCTOVERSE = (
    "https://github.blog/news-insights/octoverse/"
    "octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/"
)

# Números públicos: todos estão em lab05/docs/criterios.md (acesso em 19/11/2026).
NUMEROS_PUBLICOS = (
    {
        "chave": "organizacoes", "plataforma": "github", "valor": 4_000_000,
        "unidade": "organizações", "descricao": "Organizações no GitHub (\"4 mi+\", piso declarado)",
        "fonte": "About GitHub", "url": "https://github.com/about",
    },
    {
        "chave": "desenvolvedores", "plataforma": "github", "valor": 225_000_000,
        "unidade": "desenvolvedores", "descricao": "Desenvolvedores no GitHub (\"225 mi+\", contas, não ativos)",
        "fonte": "About GitHub", "url": "https://github.com/about",
    },
    {
        "chave": "jobs_actions_ano", "plataforma": "github", "valor": 45_400_000_000,
        "unidade": "jobs/ano", "descricao": "Jobs do GitHub Actions de 01/10/2025 a 30/09/2026",
        "fonte": "Octoverse 2026", "url": URL_OCTOVERSE,
    },
    {
        "chave": "organizacoes", "plataforma": "gitlab", "valor": 100_000,
        "unidade": "organizações", "descricao": "Organizações que usam GitLab (\"100 mil+\", inclui self-managed)",
        "fonte": "GitLab by the numbers", "url": "https://about.gitlab.com/jobs/",
    },
    {
        "chave": "usuarios", "plataforma": "gitlab", "valor": 50_000_000,
        "unidade": "usuários", "descricao": "Usuários registrados no GitLab (\"50 mi+\", jun/2026)",
        "fonte": "About GitLab", "url": "https://about.gitlab.com/company/",
    },
    {
        "chave": "fracao_media_actions", "plataforma": "github", "valor": 0.28,
        "unidade": "fração", "descricao": "Workflows afetados em média no incidente de Actions de 09/11/2026",
        "fonte": "GitHub Status", "url": URL_INCIDENTE_ACTIONS,
    },
    {
        "chave": "fracao_pico_actions", "plataforma": "github", "valor": 0.65,
        "unidade": "fração", "descricao": "Pico de workflows afetados no mesmo incidente",
        "fonte": "GitHub Status", "url": URL_INCIDENTE_ACTIONS,
    },
)

CENARIOS = {
    "otimista": {
        "duracao": "q1", "fracao": 0.05,
        "explicacao": "incidentes/mês × Q1 da duração; 5% afetados (suposição do grupo, sem fonte)",
    },
    "central": {
        "duracao": "mediana", "fracao": 0.28,
        "explicacao": "incidentes/mês × mediana da duração; 28% afetados (média do incidente de 09/11/2026)",
    },
    "pessimista": {
        "duracao": "horas_unidas", "fracao": 0.65,
        "explicacao": "horas unidas medidas (todo o tempo com incidente aberto); 65% afetados (pico do incidente de 09/11/2026)",
    },
}

COLUNAS_CENARIOS = ("indicador", "plataforma", "cenario", "valor", "unidade", "calculo", "observacao")
COLUNAS_FONTES = ("tipo", "chave", "plataforma", "recorte", "valor", "unidade", "descricao", "fonte", "url", "acesso")


def _carregar(nome: str, arquivo: str):
    caminho = PASTA_CODIGO / "etapas" / arquivo
    especificacao = importlib.util.spec_from_file_location(nome, caminho)
    modulo = importlib.util.module_from_spec(especificacao)
    especificacao.loader.exec_module(modulo)
    return modulo


descritiva = _carregar("lab05_etapa_03_impacto", "03_descritiva.py")
disponibilidade = _carregar("lab05_etapa_06_impacto", "06_disponibilidade.py")


# --------------------------------------------------------------------------- #
# Base medida
# --------------------------------------------------------------------------- #


def base_medida(unicos: pd.DataFrame, explodida: pd.DataFrame) -> pd.DataFrame:
    """Incidentes/mês, Q1, mediana e horas unidas por plataforma e recorte."""
    linhas = []
    for plataforma in PLATAFORMAS:
        recortes = {
            "equivalentes": unicos[unicos["plataforma"] == plataforma],
            "ci_cd": explodida[
                (explodida["plataforma"] == plataforma)
                & (explodida["componente_equivalente"] == "ci_cd")
            ],
        }
        for recorte, tabela in recortes.items():
            duracoes = tabela["duracao_min"].dropna()
            _, minutos, _, _ = disponibilidade.disponibilidade_periodo(tabela, INICIO_JANELA, FIM_JANELA)
            linhas.append({
                "plataforma": plataforma, "recorte": recorte,
                "n_incidentes": len(tabela),
                "incidentes_mes": len(tabela) / MESES_JANELA,
                "q1_min": float(duracoes.quantile(0.25)) if len(duracoes) else float("nan"),
                "mediana_min": float(duracoes.median()) if len(duracoes) else float("nan"),
                "horas_unidas_mes": minutos / 60 / MESES_JANELA,
            })
    return pd.DataFrame(linhas)


def horas_por_mes(base: pd.Series, cenario: str) -> float:
    """Horas por mês com incidente aberto, segundo a regra de duração do cenário."""
    regra = CENARIOS[cenario]["duracao"]
    if regra == "horas_unidas":
        return float(base["horas_unidas_mes"])
    coluna = "q1_min" if regra == "q1" else "mediana_min"
    return float(base["incidentes_mes"] * base[coluna] / 60)


def publico(chave: str, plataforma: str) -> float:
    for numero in NUMEROS_PUBLICOS:
        if numero["chave"] == chave and numero["plataforma"] == plataforma:
            return float(numero["valor"])
    raise KeyError(f"{plataforma}/{chave}")


# --------------------------------------------------------------------------- #
# Estimativas
# --------------------------------------------------------------------------- #


def br(valor: float, casas: int = 2) -> str:
    """Número com vírgula decimal e ponto de milhar."""
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _linha(indicador, plataforma, cenario, valor, unidade, calculo, observacao="") -> dict:
    return dict(zip(COLUNAS_CENARIOS, (indicador, plataforma, cenario, valor, unidade, calculo, observacao)))


def estimar(base: pd.DataFrame) -> pd.DataFrame:
    indice = base.set_index(["plataforma", "recorte"])
    jobs_por_hora = publico("jobs_actions_ano", "github") / HORAS_ANO
    jobs_por_mes = publico("jobs_actions_ano", "github") / 12
    linhas: list[dict] = []

    for cenario, regra in CENARIOS.items():
        fracao = regra["fracao"]
        horas = {p: horas_por_mes(indice.loc[(p, "equivalentes")], cenario) for p in PLATAFORMAS}
        horas_ci = {p: horas_por_mes(indice.loc[(p, "ci_cd")], cenario) for p in PLATAFORMAS}

        for p in PLATAFORMAS:
            linhas.append(_linha(
                "horas_incidente_por_organizacao_mes", p, cenario, horas[p], "h/mês",
                regra["explicacao"].split(";")[0],
                "uma organização que usa todos os componentes equivalentes",
            ))
            linhas.append(_linha(
                "horas_incidente_ci_por_organizacao_mes", p, cenario, horas_ci[p], "h/mês",
                regra["explicacao"].split(";")[0], "só a categoria ci_cd",
            ))
            orgs = publico("organizacoes", p)
            linhas.append(_linha(
                "horas_organizacao_afetadas_mes", p, cenario, orgs * horas[p] * fracao,
                "horas-organização/mês",
                f"{br(orgs, 0)} organizações × {br(horas[p])} h/mês × {fracao:.0%} afetadas",
                "exposição: horas em que a organização tinha um serviço usado em incidente, não horas de trabalho perdidas",
            ))

        afetados = jobs_por_hora * horas_ci["github"] * fracao
        linhas.append(_linha(
            "jobs_ci_afetados_mes", "github", cenario, afetados, "jobs/mês",
            f"{br(jobs_por_hora, 0)} jobs/h × {br(horas_ci['github'])} h/mês de incidente de CI × {fracao:.0%}",
            "supõe jobs distribuídos por igual ao longo do ano (Octoverse: out/25 a set/26)",
        ))
        linhas.append(_linha(
            "jobs_ci_afetados_pct_mes", "github", cenario, 100 * afetados / jobs_por_mes, "% dos jobs do mês",
            "jobs afetados / (45,4 bi / 12)",
        ))
        linhas.append(_linha(
            "jobs_ci_afetados_mes", "gitlab", cenario, float("nan"), "jobs/mês", "",
            "não estimável: o GitLab não publica nº de pipelines/jobs do GitLab.com (ver criterios.md)",
        ))

        diferenca = horas["gitlab"] - horas["github"]
        linhas.append(_linha(
            "diferenca_horas_por_organizacao_mes", "gitlab-github", cenario, diferenca, "h/mês",
            f"{br(horas['gitlab'])} − {br(horas['github'])}",
            "positivo: uma organização no GitLab passa mais horas por mês com incidente aberto",
        ))
        linhas.append(_linha(
            "diferenca_horas_organizacao_gitlab_mes", "gitlab", cenario,
            diferenca * publico("organizacoes", "gitlab") * fracao, "horas-organização/mês",
            f"{br(diferenca)} h/mês × {br(publico('organizacoes', 'gitlab'), 0)} organizações × {fracao:.0%}",
            "horas a mais em relação ao que seria com os números do GitHub",
        ))

    # Decomposição da diferença (cenário central), ligada a H-F e H-R.
    gh, gl = indice.loc[("github", "equivalentes")], indice.loc[("gitlab", "equivalentes")]
    extra_freq = (gh["incidentes_mes"] - gl["incidentes_mes"]) * gh["mediana_min"] / 60
    extra_dur = gl["incidentes_mes"] * (gl["mediana_min"] - gh["mediana_min"]) / 60
    linhas.append(_linha(
        "horas_extras_por_frequencia_github", "github", "central", extra_freq, "h/mês",
        f"({br(gh['incidentes_mes'])} − {br(gl['incidentes_mes'])}) incidentes/mês × {br(gh['mediana_min'], 1)} min",
        "H-F: custo, por organização, dos incidentes a mais publicados pelo GitHub",
    ))
    linhas.append(_linha(
        "horas_extras_por_duracao_gitlab", "gitlab", "central", extra_dur, "h/mês",
        f"{br(gl['incidentes_mes'])} incidentes/mês × ({br(gl['mediana_min'], 1)} − {br(gh['mediana_min'], 1)}) min",
        "H-R: custo, por organização, de os incidentes do GitLab durarem mais",
    ))
    return pd.DataFrame(linhas, columns=COLUNAS_CENARIOS)


def tabela_fontes(base: pd.DataFrame) -> pd.DataFrame:
    linhas = [
        {"tipo": "publico", "recorte": "", "acesso": DATA_ACESSO, **numero}
        for numero in NUMEROS_PUBLICOS
    ]
    medidas = {
        "n_incidentes": ("incidentes no ano", "Incidentes publicados (comparáveis)"),
        "incidentes_mes": ("incidentes/mês", "Média de incidentes por mês"),
        "q1_min": ("min", "Q1 da duração"),
        "mediana_min": ("min", "Mediana da duração"),
        "horas_unidas_mes": ("h/mês", "Horas com incidente aberto por mês (janelas unidas)"),
    }
    for linha in base.itertuples():
        for coluna, (unidade, descricao) in medidas.items():
            linhas.append({
                "tipo": "medido", "chave": coluna, "plataforma": linha.plataforma,
                "recorte": linha.recorte, "valor": getattr(linha, coluna), "unidade": unidade,
                "descricao": descricao, "fonte": "incidentes.csv (etapa 02)", "url": "", "acesso": "",
            })
    for cenario, regra in CENARIOS.items():
        linhas.append({
            "tipo": "suposicao", "chave": f"fracao_{cenario}", "plataforma": "ambas", "recorte": cenario,
            "valor": regra["fracao"], "unidade": "fração", "descricao": regra["explicacao"],
            "fonte": "GitHub Status" if cenario != "otimista" else "suposição do grupo",
            "url": URL_INCIDENTE_ACTIONS if cenario != "otimista" else "", "acesso": DATA_ACESSO,
        })
    return pd.DataFrame(linhas, columns=COLUNAS_FONTES)


# --------------------------------------------------------------------------- #
# Gráfico
# --------------------------------------------------------------------------- #


def grafico(cenarios: pd.DataFrame) -> go.Figure:
    horas = cenarios[cenarios["indicador"] == "horas_incidente_por_organizacao_mes"]
    figura = go.Figure()
    for plataforma in PLATAFORMAS:
        dados = horas[horas["plataforma"] == plataforma]
        figura.add_bar(
            x=dados["cenario"], y=dados["valor"], name=NOMES[plataforma],
            marker_color=CORES[plataforma],
            text=[f"{valor:.1f} h" for valor in dados["valor"]], textposition="outside",
        )
    figura.update_layout(
        title="Horas por mês com incidente aberto, para uma organização (componentes equivalentes)",
        xaxis_title="Cenário", yaxis_title="Horas com incidente aberto (h/mês)",
        legend_title="Plataforma", barmode="group", template="plotly_white", height=450,
    )
    return figura


def salvar_figura(figura: go.Figure, caminho: Path = ARQUIVO_FIGURA) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(
        figura.to_html(
            full_html=True, include_plotlyjs="cdn", div_id="impacto",
            config={"displaylogo": False, "responsive": True},
        ),
        encoding="utf-8", newline="\n",
    )


def main() -> None:
    dados = descritiva.carregar_incidentes()
    unicos, explodida = descritiva.preparar_amostra(dados, descritiva.categorias_comparaveis())
    base = base_medida(unicos, explodida)
    cenarios = estimar(base)

    PASTA_TABELAS.mkdir(parents=True, exist_ok=True)
    cenarios.to_csv(ARQUIVO_CENARIOS, index=False, lineterminator="\n", float_format="%.6f")
    tabela_fontes(base).to_csv(ARQUIVO_FONTES, index=False, lineterminator="\n", float_format="%.6f")
    salvar_figura(grafico(cenarios))

    central = cenarios[(cenarios["cenario"] == "central")
                       & (cenarios["indicador"] == "horas_incidente_por_organizacao_mes")]
    valores = dict(zip(central["plataforma"], central["valor"]))
    print(
        f"Impacto (central): {valores['github']:.1f} h/mes por organizacao no GitHub x "
        f"{valores['gitlab']:.1f} h/mes no GitLab"
    )


if __name__ == "__main__":
    main()
