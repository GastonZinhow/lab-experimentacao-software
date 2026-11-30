"""Etapa 06: disponibilidade calculada × disponibilidade oficial (issue #111).

Mostra que "disponibilidade" depende de quem mede e de como mede. Para cada mês
da janela e cada definição:

    disponibilidade = 1 − minutos_com_incidente / minutos_do_mês

com os intervalos ``[inicio_utc, fim_utc]`` **unidos** (incidentes sobrepostos
não contam duas vezes) e cortados nas bordas do mês. Incidentes sem horário de
fim (retroativos) não entram, porque a duração deles não é conhecida.

Definições calculadas a partir do ``incidentes.csv``:

* ``qualquer_incidente``: qualquer incidente, de qualquer componente (é a
  definição do projeto independente *The Missing GitHub Status Page*: tempo
  sem manutenção com janelas unidas, na plataforma inteira);
* ``componentes_equivalentes``: só categorias comparáveis entre as plataformas;
* ``major_critical``: só incidentes ``major``/``critical`` (só GitHub; o GitLab
  não publica impacto);
* ``git`` e ``ci_cd``: um componente só.

Fontes externas, lado a lado:

* ``oficial_componente``: uptime mensal oficial de cada componente do GitHub
  (``coleta/uptime_github.py``; ``1 − (major + 0,3·partial) / segundos do mês``);
* ``independente_the_register``: valores do projeto independente citados pelo
  The Register em 12/06/2026 (abril, maio e "junho até agora").

Saídas: ``resultados/tabelas/disponibilidade.csv`` e
``resultados/figuras/disponibilidade.html``. A etapa só lê ``dados/``: não
acessa a internet.
"""

from __future__ import annotations

import calendar
import importlib.util
import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

PASTA_CODIGO = Path(__file__).resolve().parents[1]
if str(PASTA_CODIGO) not in sys.path:
    sys.path.insert(0, str(PASTA_CODIGO))

from coleta.uptime_github import PASTA_BRUTOS, ClienteSoCache, coletar_uptime  # noqa: E402

ARQUIVO_TABELA = PASTA_CODIGO / "resultados" / "tabelas" / "disponibilidade.csv"
ARQUIVO_FIGURA = PASTA_CODIGO / "resultados" / "figuras" / "disponibilidade.html"
CORES = {"github": "#6e40c9", "gitlab": "#fc6d26"}
NOMES = {"github": "GitHub.com", "gitlab": "GitLab.com"}

# The Register, "Holy git! Microsoft code-sharing site suffers downtime, despite
# move to Azure", Thomas Claburn, 12/06/2026. "June so far": mês parcial.
URL_THE_REGISTER = "https://assets.theregister.com/2026/06/12/202615/"
URL_INDEPENDENTE = "https://mrshu.github.io/github-statuses/"
INDEPENDENTE = {"2026-04": 0.7833, "2026-05": 0.9386, "2026-06": 0.8839}
CORTE_JUNHO = "2026-06-12T20:12:00Z"

COLUNAS = (
    "plataforma", "definicao", "mes", "disponibilidade", "minutos_indisponivel",
    "minutos_mes", "n_incidentes", "fonte", "observacao",
)


def _carregar_descritiva():
    caminho = PASTA_CODIGO / "etapas" / "03_descritiva.py"
    especificacao = importlib.util.spec_from_file_location("lab05_etapa_03_disp", caminho)
    modulo = importlib.util.module_from_spec(especificacao)
    especificacao.loader.exec_module(modulo)
    return modulo


descritiva = _carregar_descritiva()
MESES = descritiva.MESES


# --------------------------------------------------------------------------- #
# Cálculo
# --------------------------------------------------------------------------- #


def limites_do_mes(mes: str) -> tuple[pd.Timestamp, pd.Timestamp]:
    inicio = pd.Timestamp(f"{mes}-01T00:00:00Z")
    ano, numero = map(int, mes.split("-"))
    return inicio, inicio + pd.Timedelta(days=calendar.monthrange(ano, numero)[1])


def minutos_unidos(intervalos: list[tuple[pd.Timestamp, pd.Timestamp]]) -> float:
    """Soma dos minutos da união dos intervalos (sobreposição conta uma vez)."""
    total, fim_atual, inicio_atual = 0.0, None, None
    for inicio, fim in sorted(intervalos):
        if fim_atual is None or inicio > fim_atual:
            if fim_atual is not None:
                total += (fim_atual - inicio_atual).total_seconds() / 60
            inicio_atual, fim_atual = inicio, fim
        else:
            fim_atual = max(fim_atual, fim)
    if fim_atual is not None:
        total += (fim_atual - inicio_atual).total_seconds() / 60
    return total


def disponibilidade_mensal(incidentes: pd.DataFrame, mes: str) -> tuple[float, float, int, float]:
    """(disponibilidade, minutos indisponíveis, nº de incidentes que tocam o mês, minutos do mês)."""
    return disponibilidade_periodo(incidentes, *limites_do_mes(mes))


def disponibilidade_periodo(
    incidentes: pd.DataFrame, inicio_mes: pd.Timestamp, fim_mes: pd.Timestamp
) -> tuple[float, float, int, float]:
    """Mesmo cálculo para um período qualquer ``[inicio, fim)``."""
    minutos_mes = (fim_mes - inicio_mes).total_seconds() / 60
    com_fim = incidentes.dropna(subset=["inicio_utc", "fim_utc"])
    tocam = com_fim[(com_fim["inicio_utc"] < fim_mes) & (com_fim["fim_utc"] > inicio_mes)]
    intervalos = [
        (max(linha.inicio_utc, inicio_mes), min(linha.fim_utc, fim_mes))
        for linha in tocam.itertuples()
    ]
    indisponivel = minutos_unidos(intervalos)
    return 1 - indisponivel / minutos_mes, indisponivel, len(tocam), minutos_mes


def tem_categoria(serie: pd.Series, categorias: set[str]) -> pd.Series:
    return serie.fillna("").str.split(";").apply(lambda partes: bool(set(partes) & categorias))


def definicoes(dados: pd.DataFrame, comparaveis: list[str]) -> dict[str, tuple[pd.DataFrame, str]]:
    graves = dados["impacto"].fillna("").isin(("major", "critical"))
    return {
        "qualquer_incidente": (dados, "qualquer incidente, qualquer componente, janelas unidas"),
        "componentes_equivalentes": (
            dados[tem_categoria(dados["componente_equivalente"], set(comparaveis))],
            "só categorias que existem nas duas plataformas",
        ),
        "major_critical": (dados[graves], "só incidentes major/critical"),
        "git": (dados[tem_categoria(dados["componente_equivalente"], {"git"})], "só a categoria git"),
        "ci_cd": (dados[tem_categoria(dados["componente_equivalente"], {"ci_cd"})], "só a categoria ci_cd"),
    }


def calcular(dados: pd.DataFrame, comparaveis: list[str], uptime: list[dict]) -> pd.DataFrame:
    linhas: list[dict] = []
    for plataforma in ("github", "gitlab"):
        da_plataforma = dados[dados["plataforma"] == plataforma]
        for definicao, (recorte, explicacao) in definicoes(da_plataforma, comparaveis).items():
            if definicao == "major_critical" and da_plataforma["impacto"].fillna("").eq("").all():
                continue  # o GitLab não publica impacto
            for mes in MESES:
                valor, minutos, n, minutos_mes = disponibilidade_mensal(recorte, mes)
                linhas.append({
                    "plataforma": plataforma, "definicao": definicao, "mes": mes,
                    "disponibilidade": valor, "minutos_indisponivel": minutos,
                    "minutos_mes": minutos_mes, "n_incidentes": n,
                    "fonte": "incidentes.csv", "observacao": explicacao,
                })

    # Recorte igual ao "June so far" do projeto independente (matéria de 12/06/2026 20:12 UTC).
    github = dados[dados["plataforma"] == "github"]
    valor, minutos, n, minutos_mes = disponibilidade_periodo(
        github, pd.Timestamp("2026-06-01T00:00:00Z"), pd.Timestamp(CORTE_JUNHO)
    )
    linhas.append({
        "plataforma": "github", "definicao": "qualquer_incidente_ate_12_06", "mes": "2026-06",
        "disponibilidade": valor, "minutos_indisponivel": minutos, "minutos_mes": minutos_mes,
        "n_incidentes": n, "fonte": "incidentes.csv",
        "observacao": f"qualquer incidente, de 2026-06-01 até {CORTE_JUNHO} (data da matéria do The Register)",
    })

    oficiais = pd.DataFrame(uptime)
    oficiais = oficiais[oficiais["mes"].isin(MESES)].dropna(subset=["uptime_oficial"])
    for linha in oficiais.itertuples():
        ano, numero = map(int, linha.mes.split("-"))
        minutos_mes = calendar.monthrange(ano, numero)[1] * 1440
        linhas.append({
            "plataforma": "github", "definicao": f"oficial:{linha.componente}", "mes": linha.mes,
            "disponibilidade": linha.uptime_oficial,
            "minutos_indisponivel": (linha.major_outage_s + 0.3 * linha.partial_outage_s) / 60,
            "minutos_mes": minutos_mes, "n_incidentes": "",
            "fonte": "githubstatus.com/uptime",
            "observacao": "uptime oficial do componente: 1 − (major + 0,3·partial)/tempo do mês",
        })
    for mes, valor in oficiais.groupby("mes")["uptime_oficial"].median().items():
        linhas.append({
            "plataforma": "github", "definicao": "oficial_mediana_componentes", "mes": mes,
            "disponibilidade": float(valor), "minutos_indisponivel": "", "minutos_mes": "",
            "n_incidentes": "", "fonte": "githubstatus.com/uptime",
            "observacao": "mediana do uptime oficial entre os componentes do mês",
        })
    for mes, valor in INDEPENDENTE.items():
        linhas.append({
            "plataforma": "github", "definicao": "independente_the_register", "mes": mes,
            "disponibilidade": valor, "minutos_indisponivel": "", "minutos_mes": "",
            "n_incidentes": "", "fonte": URL_THE_REGISTER,
            "observacao": "The Missing GitHub Status Page, citado pelo The Register em 12/06/2026"
            + (" (junho até 12/06, mês parcial)" if mes == "2026-06" else ""),
        })
    return pd.DataFrame(linhas, columns=list(COLUNAS))


# --------------------------------------------------------------------------- #
# Figura
# --------------------------------------------------------------------------- #

ESTILO = {
    "oficial_mediana_componentes": ("Oficial (mediana dos componentes)", "#2e7d32", "solid", "circle"),
    "oficial:Git Operations": ("Oficial: Git Operations", "#81c784", "dot", "circle-open"),
    "git": ("Calculado: só git", "#6e40c9", "dot", "diamond-open"),
    "componentes_equivalentes": ("Calculado: componentes equivalentes", "#9575cd", "dash", "square"),
    "major_critical": ("Calculado: só major/critical", "#b39ddb", "dashdot", "triangle-up"),
    "qualquer_incidente": ("Calculado: qualquer incidente", "#311b92", "solid", "x"),
    "qualquer_incidente_ate_12_06": ("Calculado: qualquer incidente, 1–12/06", "#311b92", "solid", "star-open"),
    "independente_the_register": ("Independente (The Register)", "#d32f2f", "solid", "star"),
}


def grafico(tabela: pd.DataFrame) -> go.Figure:
    figura = go.Figure()
    github = tabela[tabela["plataforma"] == "github"]
    for definicao, (rotulo, cor, traco, marcador) in ESTILO.items():
        serie = github[github["definicao"] == definicao].sort_values("mes")
        if serie.empty:
            continue
        figura.add_scatter(
            x=serie["mes"], y=100 * serie["disponibilidade"].astype(float), name=rotulo,
            mode="lines+markers", line={"color": cor, "dash": traco},
            marker={"symbol": marcador, "size": 12 if definicao == "independente_the_register" else 8},
            hovertemplate="%{x}: %{y:.2f}%<extra>" + rotulo + "</extra>",
        )
    figura.update_layout(
        title="GitHub.com: a mesma operação, várias \"disponibilidades\" (nov/2025 a out/2026)",
        xaxis_title="Mês (UTC)", yaxis_title="Disponibilidade (%)",
        legend_title="Definição", height=560, template="plotly_white",
        yaxis={"range": [75, 100.5]},
    )
    return figura


def salvar_figura(figura: go.Figure, caminho: Path = ARQUIVO_FIGURA) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(
        figura.to_html(
            full_html=True, include_plotlyjs="cdn", div_id="disponibilidade",
            config={"displaylogo": False, "responsive": True},
        ),
        encoding="utf-8", newline="\n",
    )


def main() -> None:
    comparaveis = descritiva.categorias_comparaveis()
    dados = descritiva.carregar_incidentes()
    uptime = coletar_uptime(ClienteSoCache(PASTA_BRUTOS))
    tabela = calcular(dados, comparaveis, uptime)

    ARQUIVO_TABELA.parent.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(ARQUIVO_TABELA, index=False, lineterminator="\n", float_format="%.6f")
    salvar_figura(grafico(tabela))
    abril = tabela[(tabela["mes"] == "2026-04") & (tabela["plataforma"] == "github")].set_index("definicao")
    print(
        "Disponibilidade GitHub abr/2026: qualquer incidente "
        f"{100 * abril.loc['qualquer_incidente', 'disponibilidade']:.2f}%, oficial (mediana) "
        f"{100 * abril.loc['oficial_mediana_componentes', 'disponibilidade']:.2f}%, independente 78.33%"
    )


if __name__ == "__main__":
    main()
