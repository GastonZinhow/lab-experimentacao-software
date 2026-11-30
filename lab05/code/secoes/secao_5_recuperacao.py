"""Seção 5 do dashboard: distribuição da duração, teste e Cliff's delta (issue #110).

Lê ``resultados/tabelas/descritiva.csv`` e ``resultados/tabelas/testes.csv``/``testes.md``.
O boxplot é desenhado com os quartis já calculados pela etapa 03 (nada é recalculado).
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard_comum import CORES, NOMES, avisar_falta, conclusao_testes, formatar, ler_tabela


def grafico_caixas(descritiva: pd.DataFrame) -> go.Figure:
    duracao = descritiva[descritiva["metrica"] == "duracao"].set_index("plataforma")
    figura = go.Figure()
    for plataforma, linha in duracao.iterrows():
        figura.add_trace(go.Box(
            name=NOMES[plataforma], x=[NOMES[plataforma]],
            q1=[linha["q1"]], median=[linha["mediana"]], q3=[linha["q3"]],
            lowerfence=[linha["minimo"]], upperfence=[linha["maximo"]], mean=[linha["media"]],
            marker_color=CORES[plataforma], boxmean=True,
        ))
    figura.update_layout(
        title="Duração dos incidentes (mínimo, quartis, máximo e média)",
        xaxis_title="Plataforma", yaxis_title="Duração (minutos, escala log)",
        yaxis_type="log", legend_title="Plataforma", height=440,
    )
    return figura


def tabela_testes(testes: pd.DataFrame, familia: str) -> pd.DataFrame:
    selecao = testes[(testes["familia"] == familia) & (testes["hipotese"].astype(str).str.contains("H-R"))]
    colunas = ["recorte", "componente_equivalente", "teste", "n_github", "n_gitlab", "resumo_github",
               "resumo_gitlab", "estatistica", "p_valor", "p_holm", "efeito", "valor_efeito",
               "ic95_inf", "ic95_sup", "magnitude", "decisao", "observacao"]
    return selecao[[c for c in colunas if c in selecao]].rename(
        columns={"resumo_github": "mediana GitHub (min)", "resumo_gitlab": "mediana GitLab (min)"}
    )


def render() -> None:
    st.header("5. Tempo de recuperação")
    st.markdown(
        "**Q2:** as plataformas diferem na duração dos incidentes? A duração (do primeiro registro "
        "público até a resolução) é a proxy do tempo de recuperação. Incidentes sem horário de fim "
        "(retroativos) ficam de fora; nenhuma duração é imputada."
    )
    descritiva = ler_tabela("descritiva.csv")
    if descritiva is None:
        avisar_falta("descritiva.csv")
        return
    st.plotly_chart(grafico_caixas(descritiva), width="stretch")

    duracao = descritiva[descritiva["metrica"] == "duracao"].set_index("plataforma")
    colunas = st.columns(len(duracao))
    for coluna, (plataforma, linha) in zip(colunas, duracao.iterrows()):
        coluna.metric(f"{NOMES[plataforma]}: mediana", f"{formatar(linha['mediana'], 1)} min")
        coluna.caption(
            f"n = {int(linha['n'])} · IQR {formatar(linha['q1'], 1)}–{formatar(linha['q3'], 1)} min · "
            f"MTTR (média) {formatar(linha['media'], 1)} min · p90 {formatar(linha['p90'], 1)} min"
        )
    st.caption("A média fica muito acima da mediana: poucos incidentes longos puxam o MTTR.")

    testes = ler_tabela("testes.csv")
    if testes is None:
        avisar_falta("testes.csv")
        return
    st.subheader("Teste de hipótese")
    conclusao = conclusao_testes("H-R")
    if conclusao:
        st.info(conclusao)
    st.markdown(
        "Teste principal: **Mann-Whitney U** (postos; a duração é muito assimétrica). Efeitos: "
        "**Cliff's δ** (|δ| < 0,147 desprezível; < 0,33 pequeno; < 0,474 médio; acima, grande) e "
        "**diferença das medianas**, com IC 95% por bootstrap. Sensibilidade: **Welch t no log** da duração."
    )
    st.dataframe(tabela_testes(testes, "principal"), hide_index=True, width="stretch")
    with st.expander("Por componente equivalente (Holm) e sensibilidades"):
        st.dataframe(tabela_testes(testes, "por_componente"), hide_index=True, width="stretch")
        st.dataframe(tabela_testes(testes, "sensibilidade"), hide_index=True, width="stretch")

    mtbf = descritiva[(descritiva["metrica"] == "mtbf_proxy") & (descritiva["componente_equivalente"] == "todos")]
    if not mtbf.empty:
        st.subheader("Tempo entre incidentes (proxy de MTBF, exploratório)")
        colunas = st.columns(len(mtbf))
        for coluna, linha in zip(colunas, mtbf.itertuples()):
            coluna.metric(
                f"{NOMES[linha.plataforma]}: mediana", f"{formatar(linha.mediana / 60 / 24, 1)} dias"
            )
            coluna.caption(f"n = {int(linha.n)} intervalos · IQR {formatar(linha.q1 / 1440, 1)}–"
                           f"{formatar(linha.q3 / 1440, 1)} dias")
