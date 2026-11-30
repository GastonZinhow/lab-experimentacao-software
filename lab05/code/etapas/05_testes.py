"""Etapa 05: testes de hipótese e tamanho do efeito (issue #108).

Segue o plano de análise (``lab05/docs/plano_analise.md``), definido antes de
ver os dados completos:

* **H-F, frequência:** Wilcoxon signed-rank pareado pelos 12 meses (principal)
  e teste exato de razão de taxas de Poisson (complementar). Efeito: razão de
  taxas GitHub ÷ GitLab com IC 95% por bootstrap pareado por mês.
* **H-R, recuperação:** Mann-Whitney U (principal) e Welch t no log da duração
  (sensibilidade). Efeitos: Cliff's δ e diferença das medianas, com IC 95% por
  bootstrap.
* α = 0,05 bilateral; Holm entre as duas hipóteses e dentro de cada família de
  comparações por componente.

A amostra é a mesma da etapa 03 (``categorias_comparaveis`` e
``preparar_amostra``): só categorias de componente que existem nas duas
plataformas; um incidente multicomponente conta uma vez no total e uma vez em
cada categoria.

Saídas: ``resultados/tabelas/testes.csv`` (uma linha por teste ou efeito) e
``resultados/tabelas/testes.md`` (interpretação gerada a partir dos números).
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pandas as pd
from scipy import stats

PASTA_CODIGO = Path(__file__).resolve().parents[1]
PASTA_TABELAS = PASTA_CODIGO / "resultados" / "tabelas"
ARQUIVO_CSV = PASTA_TABELAS / "testes.csv"
ARQUIVO_MD = PASTA_TABELAS / "testes.md"

ALFA = 0.05
B = 10_000
SEMENTE = 42
N_MINIMO_DURACAO = 5  # por plataforma, para testar a duração de uma categoria
PLATAFORMAS = ("github", "gitlab")

COLUNAS = (
    "familia", "hipotese", "recorte", "componente_equivalente", "teste",
    "n_github", "n_gitlab", "resumo_github", "resumo_gitlab", "unidade_resumo",
    "estatistica", "p_valor", "p_holm", "efeito", "valor_efeito",
    "ic95_inf", "ic95_sup", "magnitude", "decisao", "observacao",
)


def _carregar_descritiva():
    caminho = PASTA_CODIGO / "etapas" / "03_descritiva.py"
    especificacao = importlib.util.spec_from_file_location("lab05_etapa_03", caminho)
    modulo = importlib.util.module_from_spec(especificacao)
    especificacao.loader.exec_module(modulo)
    return modulo


descritiva = _carregar_descritiva()
MESES = descritiva.MESES


# --------------------------------------------------------------------------- #
# Estatística
# --------------------------------------------------------------------------- #


def holm(p_valores: list[float]) -> list[float]:
    """Ajuste de Holm-Bonferroni (ignora valores ausentes)."""
    indices = [i for i, p in enumerate(p_valores) if p is not None and not np.isnan(p)]
    ordem = sorted(indices, key=lambda i: p_valores[i])
    ajustados: list[float] = [float("nan")] * len(p_valores)
    maior = 0.0
    for posicao, i in enumerate(ordem):
        valor = min(1.0, (len(ordem) - posicao) * p_valores[i])
        maior = max(maior, valor)
        ajustados[i] = maior
    return ajustados


def magnitude_cliff(delta: float) -> str:
    """Limiares de Romano et al. (2006)."""
    absoluto = abs(delta)
    if absoluto < 0.147:
        return "desprezível"
    if absoluto < 0.33:
        return "pequeno"
    if absoluto < 0.474:
        return "médio"
    return "grande"


def u_de_mann_whitney(x: np.ndarray, y_ordenado: np.ndarray) -> float:
    """U da amostra ``x`` (pares x > y, empates valem 1/2)."""
    menores = np.searchsorted(y_ordenado, x, side="left")
    menores_ou_iguais = np.searchsorted(y_ordenado, x, side="right")
    return float(np.sum(menores + 0.5 * (menores_ou_iguais - menores)))


def cliff_delta(x: np.ndarray, y: np.ndarray) -> float:
    """δ = P(X > Y) − P(X < Y) = 2U/(n·m) − 1."""
    return 2 * u_de_mann_whitney(x, np.sort(y)) / (len(x) * len(y)) - 1


def ic_percentil(valores: np.ndarray) -> tuple[float, float]:
    valores = valores[np.isfinite(valores)]
    if valores.size == 0:
        return float("nan"), float("nan")
    return float(np.percentile(valores, 2.5)), float(np.percentile(valores, 97.5))


class ResultadoFrequencia(NamedTuple):
    github: np.ndarray
    gitlab: np.ndarray
    wilcoxon_w: float
    wilcoxon_p: float
    poisson_p: float
    razao_taxas: float
    razao_ic: tuple[float, float]
    mediana_diferencas: float
    dispersao: dict[str, float]


def testar_frequencia(github: np.ndarray, gitlab: np.ndarray, rng: np.random.Generator) -> ResultadoFrequencia:
    github, gitlab = np.asarray(github, float), np.asarray(gitlab, float)
    diferencas = github - gitlab
    if np.all(diferencas == 0):
        w, p = 0.0, 1.0
    else:
        teste = stats.wilcoxon(github, gitlab, zero_method="wilcox", alternative="two-sided")
        w, p = float(teste.statistic), float(teste.pvalue)

    total_gh, total_gl = int(github.sum()), int(gitlab.sum())
    poisson_p = (
        float(stats.binomtest(total_gh, total_gh + total_gl, 0.5).pvalue)
        if total_gh + total_gl
        else float("nan")
    )
    razao = total_gh / total_gl if total_gl else float("nan")

    indices = rng.integers(0, len(github), size=(B, len(github)))
    somas_gh, somas_gl = github[indices].sum(axis=1), gitlab[indices].sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        razoes = np.where(somas_gl > 0, somas_gh / somas_gl, np.nan)

    def _dispersao(serie: np.ndarray) -> float:
        media = serie.mean()
        return float(serie.var(ddof=1) / media) if media else float("nan")

    return ResultadoFrequencia(
        github, gitlab, w, p, poisson_p, razao, ic_percentil(razoes),
        float(np.median(diferencas)),
        {"github": _dispersao(github), "gitlab": _dispersao(gitlab)},
    )


class ResultadoDuracao(NamedTuple):
    github: np.ndarray
    gitlab: np.ndarray
    u: float
    p: float
    delta: float
    delta_ic: tuple[float, float]
    diferenca_medianas: float
    diferenca_ic: tuple[float, float]
    welch_t: float
    welch_p: float


def bootstrap_duracao(
    x: np.ndarray, y: np.ndarray, rng: np.random.Generator, lote: int = 1000
) -> tuple[np.ndarray, np.ndarray]:
    """B reamostragens independentes de cada plataforma: Cliff's δ e diferença das medianas.

    Vetorizado: com ``S[i, j] = sinal(x_i − y_j)`` fixo, o δ de uma reamostragem é
    ``wx · S · wy / (n·m)``, onde ``wx`` e ``wy`` contam quantas vezes cada valor foi sorteado.
    """
    sinais = np.sign(x[:, None] - y[None, :])
    deltas, diferencas = np.empty(B), np.empty(B)
    for inicio in range(0, B, lote):
        fim = min(B, inicio + lote)
        ix = rng.integers(0, len(x), size=(fim - inicio, len(x)))
        iy = rng.integers(0, len(y), size=(fim - inicio, len(y)))
        linhas = np.arange(fim - inicio)[:, None]
        wx = np.zeros((fim - inicio, len(x)))
        wy = np.zeros((fim - inicio, len(y)))
        np.add.at(wx, (linhas, ix), 1)
        np.add.at(wy, (linhas, iy), 1)
        deltas[inicio:fim] = ((wx @ sinais) * wy).sum(axis=1) / (len(x) * len(y))
        diferencas[inicio:fim] = np.median(x[ix], axis=1) - np.median(y[iy], axis=1)
    return deltas, diferencas


def testar_duracao(github: np.ndarray, gitlab: np.ndarray, rng: np.random.Generator) -> ResultadoDuracao:
    github, gitlab = np.asarray(github, float), np.asarray(gitlab, float)
    teste = stats.mannwhitneyu(github, gitlab, alternative="two-sided", method="auto")
    delta = 2 * float(teste.statistic) / (len(github) * len(gitlab)) - 1

    deltas, diferencas = bootstrap_duracao(github, gitlab, rng)

    positivos_gh, positivos_gl = github[github > 0], gitlab[gitlab > 0]
    welch = stats.ttest_ind(np.log(positivos_gh), np.log(positivos_gl), equal_var=False)
    return ResultadoDuracao(
        github, gitlab, float(teste.statistic), float(teste.pvalue), delta,
        ic_percentil(deltas), float(np.median(github) - np.median(gitlab)),
        ic_percentil(diferencas), float(welch.statistic), float(welch.pvalue),
    )


# --------------------------------------------------------------------------- #
# Amostras
# --------------------------------------------------------------------------- #


def contagens_mensais(tabela: pd.DataFrame) -> dict[str, np.ndarray]:
    """Incidentes distintos por mês e plataforma, com zero nos meses sem incidente."""
    contagem = tabela.groupby(["plataforma", "mes"])["id"].nunique()
    return {
        plataforma: np.array([int(contagem.get((plataforma, mes), 0)) for mes in MESES])
        for plataforma in PLATAFORMAS
    }


def duracoes(tabela: pd.DataFrame) -> dict[str, np.ndarray]:
    return {
        plataforma: tabela.loc[tabela["plataforma"] == plataforma, "duracao_min"]
        .dropna()
        .to_numpy(dtype=float)
        for plataforma in PLATAFORMAS
    }


def sem_maior_incidente(tabela: pd.DataFrame) -> pd.DataFrame:
    """Remove, em cada plataforma, o incidente de maior duração."""
    maiores = (
        tabela.dropna(subset=["duracao_min"])
        .sort_values(["duracao_min", "id"], ascending=[False, True])
        .groupby("plataforma")
        .head(1)
    )
    chaves = set(zip(maiores["plataforma"], maiores["id"]))
    return tabela[[(p, i) not in chaves for p, i in zip(tabela["plataforma"], tabela["id"])]]


def _como_bool(serie: pd.Series) -> pd.Series:
    return serie.astype(str).str.lower().isin(("true", "1", "sim"))


# --------------------------------------------------------------------------- #
# Linhas da tabela
# --------------------------------------------------------------------------- #


def _linha(**valores: object) -> dict[str, object]:
    linha = {coluna: "" for coluna in COLUNAS}
    linha.update(valores)
    return linha


def _decisao(p: float) -> str:
    if p is None or np.isnan(p):
        return ""
    return "rejeita H0" if p < ALFA else "não rejeita H0"


def linhas_frequencia(r: ResultadoFrequencia, familia: str, recorte: str, componente: str = "") -> list[dict]:
    base = dict(
        familia=familia, hipotese="H-F", recorte=recorte, componente_equivalente=componente,
        n_github=int(r.github.sum()), n_gitlab=int(r.gitlab.sum()),
        resumo_github=float(np.median(r.github)), resumo_gitlab=float(np.median(r.gitlab)),
        unidade_resumo="mediana de incidentes/mês",
    )
    return [
        _linha(
            **base, teste="wilcoxon_pareado_mes", estatistica=r.wilcoxon_w, p_valor=r.wilcoxon_p,
            efeito="razao_taxas_github_gitlab", valor_efeito=r.razao_taxas,
            ic95_inf=r.razao_ic[0], ic95_sup=r.razao_ic[1], decisao=_decisao(r.wilcoxon_p),
            observacao=f"12 meses pareados; mediana das diferenças mensais = {r.mediana_diferencas:g}; "
            "IC da razão por bootstrap pareado por mês",
        ),
        _linha(
            **base, teste="poisson_exato_razao_taxas", p_valor=r.poisson_p,
            efeito="razao_taxas_github_gitlab", valor_efeito=r.razao_taxas,
            decisao=_decisao(r.poisson_p),
            observacao="complementar; supõe Poisson (variância = média); dispersão variância/média: "
            f"GitHub {r.dispersao['github']:.2f}, GitLab {r.dispersao['gitlab']:.2f}",
        ),
    ]


def linhas_duracao(r: ResultadoDuracao, familia: str, recorte: str, componente: str = "") -> list[dict]:
    base = dict(
        familia=familia, hipotese="H-R", recorte=recorte, componente_equivalente=componente,
        n_github=len(r.github), n_gitlab=len(r.gitlab),
        resumo_github=float(np.median(r.github)), resumo_gitlab=float(np.median(r.gitlab)),
        unidade_resumo="mediana da duração (min)",
    )
    return [
        _linha(
            **base, teste="mann_whitney", estatistica=r.u, p_valor=r.p,
            efeito="cliff_delta", valor_efeito=r.delta, ic95_inf=r.delta_ic[0],
            ic95_sup=r.delta_ic[1], magnitude=magnitude_cliff(r.delta), decisao=_decisao(r.p),
            observacao="δ < 0: incidentes do GitLab tendem a durar mais; δ > 0: os do GitHub; IC por bootstrap",
        ),
        _linha(
            **base, teste="bootstrap_mediana", efeito="diferenca_medianas_min",
            valor_efeito=r.diferenca_medianas, ic95_inf=r.diferenca_ic[0], ic95_sup=r.diferenca_ic[1],
            observacao="mediana GitHub − mediana GitLab (minutos)",
        ),
        _linha(
            **base, teste="welch_t_log", estatistica=r.welch_t, p_valor=r.welch_p,
            decisao=_decisao(r.welch_p), observacao="sensibilidade paramétrica no log da duração",
        ),
    ]


def nao_executavel(familia: str, hipotese: str, recorte: str, motivo: str, n_gh: int, n_gl: int) -> dict:
    return _linha(
        familia=familia, hipotese=hipotese, recorte=recorte, teste="nao_executado",
        n_github=n_gh, n_gitlab=n_gl, observacao=motivo,
    )


# --------------------------------------------------------------------------- #
# Análise completa
# --------------------------------------------------------------------------- #


def analisar(unicos: pd.DataFrame, explodida: pd.DataFrame, categorias: list[str]) -> pd.DataFrame:
    rng = np.random.default_rng(SEMENTE)
    linhas: list[dict] = []

    # 1. Hipóteses principais -------------------------------------------------
    contagens = contagens_mensais(unicos)
    freq = testar_frequencia(contagens["github"], contagens["gitlab"], rng)
    dur_dados = duracoes(unicos)
    dur = testar_duracao(dur_dados["github"], dur_dados["gitlab"], rng)
    principais = linhas_frequencia(freq, "principal", "amostra_comparavel") + linhas_duracao(
        dur, "principal", "amostra_comparavel"
    )
    confirmatorios = [l for l in principais if l["teste"] in ("wilcoxon_pareado_mes", "mann_whitney")]
    for linha, ajustado in zip(confirmatorios, holm([l["p_valor"] for l in confirmatorios])):
        linha["p_holm"] = ajustado
    linhas += principais

    # 2. Por componente equivalente (Holm dentro de cada família) ------------
    por_freq, por_dur = [], []
    for categoria in categorias:
        recorte = explodida[explodida["componente_equivalente"] == categoria]
        c = contagens_mensais(recorte)
        if c["github"].sum() + c["gitlab"].sum() == 0:
            continue
        por_freq += [
            l for l in linhas_frequencia(testar_frequencia(c["github"], c["gitlab"], rng),
                                         "por_componente", "categoria", categoria)
            if l["teste"] == "wilcoxon_pareado_mes"
        ]
        d = duracoes(recorte)
        if min(len(d["github"]), len(d["gitlab"])) >= N_MINIMO_DURACAO:
            por_dur += [
                l for l in linhas_duracao(testar_duracao(d["github"], d["gitlab"], rng),
                                          "por_componente", "categoria", categoria)
                if l["teste"] == "mann_whitney"
            ]
        else:
            linha = nao_executavel(
                "por_componente", "H-R", "categoria",
                f"menos de {N_MINIMO_DURACAO} incidentes com duração em alguma plataforma",
                len(d["github"]), len(d["gitlab"]),
            )
            linha["componente_equivalente"] = categoria
            por_dur.append(linha)
    for familia in (por_freq, por_dur):
        testados = [l for l in familia if l["teste"] != "nao_executado"]
        for linha, ajustado in zip(testados, holm([l["p_valor"] for l in testados])):
            linha["p_holm"] = ajustado
            linha["decisao"] = _decisao(ajustado) + " (Holm)"
    linhas += por_freq + por_dur

    # 3. Sensibilidades -------------------------------------------------------
    n = {p: int((unicos["plataforma"] == p).sum()) for p in PLATAFORMAS}

    sem_retro = unicos[~_como_bool(unicos.get("retroativo", pd.Series(False, index=unicos.index)))]
    c = contagens_mensais(sem_retro)
    linhas += [l for l in linhas_frequencia(testar_frequencia(c["github"], c["gitlab"], rng),
                                            "sensibilidade", "sem_retroativos")
               if l["teste"] == "wilcoxon_pareado_mes"]

    sem_maior = sem_maior_incidente(unicos)
    c, d = contagens_mensais(sem_maior), duracoes(sem_maior)
    linhas += [l for l in linhas_frequencia(testar_frequencia(c["github"], c["gitlab"], rng),
                                            "sensibilidade", "sem_maior_incidente")
               if l["teste"] == "wilcoxon_pareado_mes"]
    linhas += [l for l in linhas_duracao(testar_duracao(d["github"], d["gitlab"], rng),
                                         "sensibilidade", "sem_maior_incidente")
               if l["teste"] in ("mann_whitney", "bootstrap_mediana")]

    if "origem_componente" in unicos.columns:
        publicado = unicos[unicos["origem_componente"] == "publicado"]
        n_pub = {p: int((publicado["plataforma"] == p).sum()) for p in PLATAFORMAS}
        if min(n_pub.values()) >= N_MINIMO_DURACAO:
            c, d = contagens_mensais(publicado), duracoes(publicado)
            linhas += [l for l in linhas_frequencia(testar_frequencia(c["github"], c["gitlab"], rng),
                                                    "sensibilidade", "so_componente_publicado")
                       if l["teste"] == "wilcoxon_pareado_mes"]
            linhas += [l for l in linhas_duracao(testar_duracao(d["github"], d["gitlab"], rng),
                                                 "sensibilidade", "so_componente_publicado")
                       if l["teste"] == "mann_whitney"]
        else:
            linhas.append(nao_executavel(
                "sensibilidade", "H-F e H-R", "so_componente_publicado",
                "o iCal do GitLab não publica componente: todos os incidentes do GitLab foram "
                "classificados pelo título, então não sobra amostra do GitLab",
                n_pub["github"], n_pub["gitlab"],
            ))

    graves = unicos[unicos["impacto"].fillna("").isin(("major", "critical"))]
    n_graves = {p: int((graves["plataforma"] == p).sum()) for p in PLATAFORMAS}
    if min(n_graves.values()) >= N_MINIMO_DURACAO:
        c, d = contagens_mensais(graves), duracoes(graves)
        linhas += [l for l in linhas_frequencia(testar_frequencia(c["github"], c["gitlab"], rng),
                                                "sensibilidade", "so_major_critical")
                   if l["teste"] == "wilcoxon_pareado_mes"]
        linhas += [l for l in linhas_duracao(testar_duracao(d["github"], d["gitlab"], rng),
                                             "sensibilidade", "so_major_critical")
                   if l["teste"] == "mann_whitney"]
    else:
        linhas.append(nao_executavel(
            "sensibilidade", "H-F e H-R", "so_major_critical",
            "o iCal do GitLab não publica impacto: não há como selecionar major/critical no GitLab",
            n_graves["github"], n_graves["gitlab"],
        ))

    tabela = pd.DataFrame(linhas, columns=list(COLUNAS))
    tabela.attrs["n"] = n
    return tabela


# --------------------------------------------------------------------------- #
# Interpretação em texto
# --------------------------------------------------------------------------- #


def _num(valor: float, casas: int = 2) -> str:
    return f"{valor:.{casas}f}".replace(".", ",")


def _p(valor: float) -> str:
    """Texto ``p = 0,012`` ou ``p < 0,001``, sem o prefixo ``p``."""
    return "< 0,001" if valor < 0.001 else "= " + _num(valor, 3)


def _uma(tabela: pd.DataFrame, **filtro: str) -> pd.Series:
    selecao = tabela
    for coluna, valor in filtro.items():
        selecao = selecao[selecao[coluna] == valor]
    return selecao.iloc[0]


def conclusao_frequencia(tabela: pd.DataFrame) -> str:
    w = _uma(tabela, familia="principal", teste="wilcoxon_pareado_mes")
    rr = float(w["valor_efeito"])
    mais, menos, vezes = ("GitHub", "GitLab", rr) if rr >= 1 else ("GitLab", "GitHub", 1 / rr)
    inf, sup = sorted((float(w["ic95_inf"]), float(w["ic95_sup"])))
    if rr < 1:
        inf, sup = 1 / sup, 1 / inf
    verbo = "Rejeitamos" if float(w["p_valor"]) < ALFA else "Não rejeitamos"
    return (
        f"{verbo} H₀-F (Wilcoxon pareado, W = {_num(float(w['estatistica']), 1)}, "
        f"p {_p(float(w['p_valor']))}; Holm {_p(float(w['p_holm']))}): nos componentes "
        f"equivalentes, o {mais} publicou {_num(vezes)} vezes mais incidentes que o {menos} "
        f"no ano (IC 95% {_num(inf)} a {_num(sup)})."
    )


def conclusao_duracao(tabela: pd.DataFrame) -> str:
    mw = _uma(tabela, familia="principal", teste="mann_whitney")
    md = _uma(tabela, familia="principal", teste="bootstrap_mediana")
    delta = float(mw["valor_efeito"])
    verbo = "Rejeitamos" if float(mw["p_valor"]) < ALFA else "Não rejeitamos"
    lado = "do GitHub" if delta > 0 else "do GitLab"
    return (
        f"{verbo} H₀-R (Mann-Whitney, U = {_num(float(mw['estatistica']), 0)}, "
        f"p {_p(float(mw['p_valor']))}; Holm {_p(float(mw['p_holm']))}): os incidentes "
        f"{lado} tendem a durar mais, com efeito {mw['magnitude']} "
        f"(Cliff's δ = {_num(delta)}, IC 95% {_num(float(mw['ic95_inf']))} a "
        f"{_num(float(mw['ic95_sup']))}); a mediana do GitHub é {_num(float(md['resumo_github']), 1)} min "
        f"e a do GitLab {_num(float(md['resumo_gitlab']), 1)} min (diferença "
        f"{_num(float(md['valor_efeito']), 1)} min, IC 95% {_num(float(md['ic95_inf']), 1)} a "
        f"{_num(float(md['ic95_sup']), 1)})."
    )


def _tabela_md(tabela: pd.DataFrame, colunas: list[str]) -> str:
    def formatar(valor: object) -> str:
        if isinstance(valor, float):
            return "" if np.isnan(valor) else f"{valor:.4g}".replace(".", ",")
        return str(valor)

    linhas = ["| " + " | ".join(colunas) + " |", "|" + "---|" * len(colunas)]
    for _, linha in tabela[colunas].iterrows():
        linhas.append("| " + " | ".join(formatar(linha[c]) for c in colunas) + " |")
    return "\n".join(linhas)


def gerar_markdown(tabela: pd.DataFrame) -> str:
    n = tabela.attrs.get("n", {})
    principal = tabela[tabela["familia"] == "principal"]
    componente = tabela[tabela["familia"] == "por_componente"]
    sensibilidade = tabela[tabela["familia"] == "sensibilidade"]
    colunas = ["hipotese", "teste", "n_github", "n_gitlab", "estatistica", "p_valor", "p_holm",
               "efeito", "valor_efeito", "ic95_inf", "ic95_sup", "magnitude", "decisao"]
    return "\n".join([
        "# Testes de hipótese e tamanho do efeito",
        "",
        "> Gerado por `etapas/05_testes.py` (issue #108). Não edite à mão: rode o comando único.",
        "",
        f"Amostra: incidentes das categorias comparáveis (mesma da etapa 03): GitHub "
        f"{n.get('github', '?')}, GitLab {n.get('gitlab', '?')}. α = 0,05 bilateral; "
        f"bootstrap com B = {B} e `numpy.random.default_rng({SEMENTE})`.",
        "",
        "## Conclusões",
        "",
        f"- **Frequência (H-F):** {conclusao_frequencia(tabela)}",
        f"- **Tempo de recuperação (H-R):** {conclusao_duracao(tabela)}",
        "",
        "Estudo observacional: as diferenças são de **incidentes publicados** nas páginas de "
        "status e não permitem atribuir causa. Ver ameaças em `lab05/docs/ameacas.md`.",
        "",
        "## Testes principais",
        "",
        _tabela_md(principal, colunas),
        "",
        "## Por componente equivalente (Holm dentro de cada hipótese)",
        "",
        _tabela_md(componente, ["hipotese", "componente_equivalente"] + colunas[1:]),
        "",
        "## Sensibilidades",
        "",
        _tabela_md(sensibilidade, ["recorte"] + colunas + ["observacao"]),
        "",
    ])


def main() -> None:
    categorias = descritiva.categorias_comparaveis()
    unicos, explodida = descritiva.preparar_amostra(descritiva.carregar_incidentes(), categorias)
    tabela = analisar(unicos, explodida, categorias)

    PASTA_TABELAS.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(ARQUIVO_CSV, index=False, lineterminator="\n", float_format="%.6g")
    ARQUIVO_MD.write_text(gerar_markdown(tabela), encoding="utf-8", newline="\n")
    # Só caracteres que existem no console do Windows (cp1252): nada de "H₀" ou "δ" aqui.
    w = _uma(tabela, familia="principal", teste="wilcoxon_pareado_mes")
    mw = _uma(tabela, familia="principal", teste="mann_whitney")
    print(
        f"Testes: frequência razão de taxas {float(w['valor_efeito']):.2f} "
        f"(Wilcoxon p={float(w['p_valor']):.3g}); duração Cliff delta {float(mw['valor_efeito']):.2f} "
        f"(Mann-Whitney p={float(mw['p_valor']):.3g}). Detalhes em resultados/tabelas/testes.md"
    )


if __name__ == "__main__":
    main()
