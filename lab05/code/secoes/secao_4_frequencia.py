"""Seção 4 do dashboard: série mensal, teste e razão de taxas (issue #110).

Lê ``resultados/tabelas/descritiva.csv`` e ``resultados/tabelas/testes.csv``/``testes.md``.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard_comum import CORES, NOMES, avisar_falta, conclusao_testes, formatar, ler_tabela


def serie_mensal(descritiva: pd.DataFrame) -> pd.DataFrame:
    serie = descritiva[descritiva["metrica"] == "frequencia_mensal"]
    return serie.pivot(index="mes", columns="plataforma", values="valor").sort_index()


def grafico(serie: pd.DataFrame) -> go.Figure:
    figura = go.Figure()
    for plataforma in ("github", "gitlab"):
        if plataforma in serie:
            figura.add_bar(
                x=serie.index, y=serie[plataforma], name=NOMES[plataforma],
                marker_color=CORES[plataforma],
            )
    figura.update_layout(
        title="Incidentes por mês nos componentes equivalentes",
        xaxis_title="Mês de início (UTC)", yaxis_title="Incidentes (contagem)",
        barmode="group", legend_title="Plataforma", height=420,
    )
    return figura


def tabela_testes(testes: pd.DataFrame, familia: str) -> pd.DataFrame:
    selecao = testes[(testes["familia"] == familia) & (testes["hipotese"].astype(str).str.contains("H-F"))]
    colunas = ["recorte", "componente_equivalente", "teste", "n_github", "n_gitlab", "p_valor",
               "p_holm", "valor_efeito", "ic95_inf", "ic95_sup", "decisao", "observacao"]
    return selecao[[c for c in colunas if c in selecao]].rename(
        columns={"valor_efeito": "razão de taxas", "n_github": "n GitHub", "n_gitlab": "n GitLab"}
    )


def render() -> None:
    st.header("4. Frequência")
    st.markdown(
        "**Q1:** GitHub.com e GitLab.com diferem no número de incidentes por mês, considerando "
        "só componentes equivalentes? Um incidente que afeta vários componentes conta uma vez."
    )

    descritiva = ler_tabela("descritiva.csv")
    if descritiva is None:
        avisar_falta("descritiva.csv")
        return
    serie = serie_mensal(descritiva)
    st.plotly_chart(grafico(serie), width="stretch")

    resumo = descritiva[descritiva["metrica"] == "frequencia_resumo"].set_index("plataforma")
    colunas = st.columns(len(resumo))
    for coluna, (plataforma, linha) in zip(colunas, resumo.iterrows()):
        coluna.metric(f"{NOMES[plataforma]}: total no ano", int(linha["valor"]))
        coluna.caption(
            f"Mediana {formatar(linha['mediana'], 1)} incidentes/mês (IQR {formatar(linha['q1'], 1)}–"
            f"{formatar(linha['q3'], 1)}) · variância/média {formatar(linha['dispersao'])}"
        )

    testes = ler_tabela("testes.csv")
    if testes is None:
        avisar_falta("testes.csv")
        return
    st.subheader("Teste de hipótese")
    conclusao = conclusao_testes("H-F")
    if conclusao:
        st.info(conclusao)
    st.markdown(
        "Teste principal: **Wilcoxon pareado** pelos 12 meses (não supõe Poisson). "
        "Complementar: **teste exato de Poisson**, otimista quando há sobredispersão "
        "(variância/média > 1). Efeito: **razão de taxas** GitHub ÷ GitLab, IC 95% por bootstrap."
    )
    st.dataframe(tabela_testes(testes, "principal"), hide_index=True, width="stretch")
    with st.expander("Por componente equivalente (Holm) e sensibilidades"):
        st.dataframe(tabela_testes(testes, "por_componente"), hide_index=True, width="stretch")
        st.dataframe(tabela_testes(testes, "sensibilidade"), hide_index=True, width="stretch")
