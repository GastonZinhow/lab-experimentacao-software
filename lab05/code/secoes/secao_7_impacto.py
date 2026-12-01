"""Seção 7 do dashboard: o que a diferença significa para quem usa (issue #112).

Lê ``resultados/tabelas/impacto_cenarios.csv`` e ``impacto_fontes.csv``
(gerados por ``etapas/07_impacto.py``). Nenhum número é recalculado aqui: a
seção só monta as frases, a tabela de cenários e o gráfico.
Texto completo, suposições e limites em ``lab05/docs/impacto.md``.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard_comum import CORES, NOMES, avisar_falta, formatar, ler_tabela

CENARIOS = ("otimista", "central", "pessimista")

SUPOSICOES = (
    "| Cenário | Horas de incidente por mês | Fração de quem é afetado |\n"
    "|---|---|---|\n"
    "| **Otimista** | incidentes/mês × **Q1** da duração | **5%** (suposição do grupo, sem fonte) |\n"
    "| **Central** | incidentes/mês × **mediana** da duração | **28%** (média de workflows afetados no incidente de Actions de 09/11/2026) |\n"
    "| **Pessimista** | **todas as horas** com incidente aberto (janelas unidas, com as caudas) | **65%** (pico do mesmo incidente) |\n"
)

NAO_E_POSSIVEL_AFIRMAR = (
    "- **Não são horas de trabalho perdidas.** São horas de *exposição*: um serviço que a organização "
    "usa estava em incidente. Muita gente faz outra coisa, tenta de novo ou nem percebe.\n"
    "- **Não é custo em dinheiro** nem perda de receita: não há dado público de quanto vale uma hora "
    "de cada organização.\n"
    "- **Os números de usuários são do próprio fornecedor** e medem coisas diferentes: \"desenvolvedores\" "
    "(GitHub) × \"usuários registrados\" (GitLab) × \"organizações\". Conta registrada ≠ pessoa ativa. "
    "As 100 mil organizações do GitLab incluem *self-managed*, que não aparece no status do GitLab.com.\n"
    "- **A fração afetada vem de um único incidente do GitHub Actions** e foi aplicada às duas plataformas.\n"
    "- **CI do GitLab não é estimável:** o GitLab não publica quantos pipelines/jobs roda no GitLab.com.\n"
    "- **A duração mede comunicação, não impacto** (ameaça C3): no caso #20878 o status do GitLab começou "
    "8,6 h depois do impacto; incidentes deixados em *monitoring* (C4) puxam o cenário pessimista para cima.\n"
    "- **Validade externa:** vale para GitHub.com e GitLab.com (SaaS), componentes equivalentes, "
    "nov/2025 a out/2026. Não vale para GitHub Enterprise Server, GitLab self-managed/Dedicated, "
    "outros anos (2026 foi atípico para o GitHub) nem para outras plataformas.\n"
    "- **Sem causa:** o estudo é observacional; \"o GitHub publicou mais incidentes\" não é "
    "\"o GitHub falha mais\"."
)


def grande(valor: float) -> str:
    """Número grande por extenso curto: 16,4 mi; 635,4 mil; 1,3 bi."""
    for limite, sufixo in ((1e9, "bi"), (1e6, "mi"), (1e3, "mil")):
        if abs(valor) >= limite:
            return f"{formatar(valor / limite, 1)} {sufixo}"
    return formatar(valor, 0)


def quantidade(valor: float, nome: str) -> str:
    """"16,4 mi de horas", mas "635,4 mil horas" (com "mil" não vai "de")."""
    texto = grande(valor)
    return f"{texto} de {nome}" if texto.endswith(("mi", "bi")) else f"{texto} {nome}"


def valor(cenarios: pd.DataFrame, indicador: str, plataforma: str, cenario: str = "central") -> float:
    linha = cenarios[
        (cenarios["indicador"] == indicador)
        & (cenarios["plataforma"] == plataforma)
        & (cenarios["cenario"] == cenario)
    ]
    return float(linha["valor"].iloc[0]) if not linha.empty else float("nan")


def publico(fontes: pd.DataFrame, chave: str, plataforma: str) -> pd.Series:
    linha = fontes[(fontes["tipo"] == "publico") & (fontes["chave"] == chave) & (fontes["plataforma"] == plataforma)]
    return linha.iloc[0]


def medido(fontes: pd.DataFrame, chave: str, plataforma: str, recorte: str = "equivalentes") -> float:
    linha = fontes[(fontes["tipo"] == "medido") & (fontes["chave"] == chave)
                   & (fontes["plataforma"] == plataforma) & (fontes["recorte"] == recorte)]
    return float(linha["valor"].iloc[0])


def _link(fontes: pd.DataFrame, chave: str, plataforma: str) -> str:
    linha = publico(fontes, chave, plataforma)
    return f"[{linha['fonte']}]({linha['url']})"


def frases(cenarios: pd.DataFrame, fontes: pd.DataFrame) -> list[str]:
    """Frases no formato do enunciado ("Com X usuários, isso equivale a Y horas…"), cenário central."""
    h_gh = valor(cenarios, "horas_incidente_por_organizacao_mes", "github")
    h_gl = valor(cenarios, "horas_incidente_por_organizacao_mes", "gitlab")
    extra_freq = valor(cenarios, "horas_extras_por_frequencia_github", "github")
    extra_dur = valor(cenarios, "horas_extras_por_duracao_gitlab", "gitlab")
    return [
        (
            f"**Por organização:** quem usa os componentes equivalentes do GitHub.com teve, em média, "
            f"{formatar(medido(fontes, 'incidentes_mes', 'github'), 1)} incidentes por mês, que somam "
            f"**{formatar(h_gh, 1)} h/mês** com incidente aberto; no GitLab.com foram "
            f"{formatar(medido(fontes, 'incidentes_mes', 'gitlab'), 1)} incidentes, mas que somam "
            f"**{formatar(h_gl, 1)} h/mês**. Os incidentes a mais do GitHub (H-F) custam "
            f"{formatar(extra_freq, 1)} h/mês; os incidentes mais longos do GitLab (H-R) custam "
            f"{formatar(extra_dur, 1)} h/mês. Fonte: `incidentes.csv`."
        ),
        (
            f"**GitHub:** com **4 mi de organizações** ({_link(fontes, 'organizacoes', 'github')}, acesso em 19/11/2026) "
            f"e 28% delas afetadas em cada incidente ([GitHub Status]({publico(fontes, 'fracao_media_actions', 'github')['url']})), "
            f"isso equivale a **{quantidade(valor(cenarios, 'horas_organizacao_afetadas_mes', 'github'), 'horas-organização')} "
            f"por mês** com algum serviço usado em incidente."
        ),
        (
            f"**GitHub Actions:** com **45,4 bi de jobs por ano** ({_link(fontes, 'jobs_actions_ano', 'github')}, acesso em 19/11/2026), "
            f"cerca de {grande(45.4e9 / 8760)} por hora, as {formatar(valor(cenarios, 'horas_incidente_ci_por_organizacao_mes', 'github'), 1)} h/mês "
            f"de incidente de CI/CD equivalem a **{quantidade(valor(cenarios, 'jobs_ci_afetados_mes', 'github'), 'jobs')} "
            f"potencialmente afetados por mês** "
            f"({formatar(valor(cenarios, 'jobs_ci_afetados_pct_mes', 'github'), 2)}% dos jobs do mês)."
        ),
        (
            f"**GitLab:** com **100 mil organizações** ({_link(fontes, 'organizacoes', 'gitlab')}, acesso em 19/11/2026) "
            f"e a mesma fração de 28% afetada, isso equivale a "
            f"**{quantidade(valor(cenarios, 'horas_organizacao_afetadas_mes', 'gitlab'), 'horas-organização')} por mês**. "
            f"As {formatar(valor(cenarios, 'diferenca_horas_por_organizacao_mes', 'gitlab-github'), 1)} h/mês a mais "
            f"por organização em relação ao GitHub somam "
            f"**{quantidade(valor(cenarios, 'diferenca_horas_organizacao_gitlab_mes', 'gitlab'), 'horas-organização')} por mês**."
        ),
    ]


def tabela_cenarios(cenarios: pd.DataFrame) -> pd.DataFrame:
    indicadores = {
        "horas_incidente_por_organizacao_mes": "Horas/mês com incidente, por organização",
        "horas_incidente_ci_por_organizacao_mes": "Horas/mês com incidente de CI/CD, por organização",
        "horas_organizacao_afetadas_mes": "Horas-organização afetadas por mês",
        "jobs_ci_afetados_mes": "Jobs de CI potencialmente afetados por mês",
    }
    linhas = []
    for indicador, rotulo in indicadores.items():
        for plataforma in ("github", "gitlab"):
            linha = {"Indicador": rotulo, "Plataforma": NOMES[plataforma]}
            for cenario in CENARIOS:
                numero = valor(cenarios, indicador, plataforma, cenario)
                if pd.isna(numero):
                    texto = "não estimável"
                elif indicador.startswith("horas_incidente"):
                    texto = f"{formatar(numero, 1)} h"
                else:
                    texto = grande(numero)
                linha[cenario.capitalize()] = texto
            linhas.append(linha)
    return pd.DataFrame(linhas)


def grafico(cenarios: pd.DataFrame) -> go.Figure:
    figura = go.Figure()
    for plataforma in ("github", "gitlab"):
        y = [valor(cenarios, "horas_incidente_por_organizacao_mes", plataforma, c) for c in CENARIOS]
        figura.add_bar(
            x=[c.capitalize() for c in CENARIOS], y=y, name=NOMES[plataforma],
            marker_color=CORES[plataforma], text=[f"{formatar(v, 1)} h" for v in y],
            textposition="outside",
        )
    figura.update_layout(
        title="Horas por mês com incidente aberto, para uma organização (componentes equivalentes)",
        xaxis_title="Cenário", yaxis_title="Horas com incidente aberto (h/mês)",
        legend_title="Plataforma", barmode="group", height=420,
    )
    return figura


def render() -> None:
    st.header("7. Impacto")
    st.markdown(
        "O que a diferença de **frequência** (H-F) e de **tempo de recuperação** (H-R) significa para "
        "quem usa cada plataforma. Cada estimativa é `base medida × número público × suposição`, "
        "em três cenários."
    )
    cenarios = ler_tabela("impacto_cenarios.csv")
    fontes = ler_tabela("impacto_fontes.csv")
    if cenarios is None or fontes is None:
        avisar_falta("impacto_cenarios.csv")
        return

    a, b, c = st.columns(3)
    h_gh = valor(cenarios, "horas_incidente_por_organizacao_mes", "github")
    h_gl = valor(cenarios, "horas_incidente_por_organizacao_mes", "gitlab")
    a.metric("GitHub.com: horas/mês com incidente (central)", f"{formatar(h_gh, 1)} h")
    b.metric("GitLab.com: horas/mês com incidente (central)", f"{formatar(h_gl, 1)} h")
    c.metric("Diferença GitLab − GitHub", f"{formatar(h_gl - h_gh, 1)} h/mês")

    st.subheader("Em uma frase (cenário central)")
    for frase in frases(cenarios, fontes):
        st.markdown(f"- {frase}")

    st.plotly_chart(grafico(cenarios), width="stretch")

    st.subheader("Cenários")
    st.markdown(SUPOSICOES)
    st.dataframe(tabela_cenarios(cenarios), hide_index=True, width="stretch")

    with st.expander("Números públicos usados (fonte e data de acesso)"):
        publicos = fontes[fontes["tipo"] == "publico"][["plataforma", "descricao", "valor", "unidade", "fonte", "url", "acesso"]]
        st.dataframe(publicos, hide_index=True, width="stretch")

    st.subheader("O que não é possível afirmar")
    st.markdown(NAO_E_POSSIVEL_AFIRMAR)
    st.caption("Método, suposições e limites em `lab05/docs/impacto.md`.")
