"""Seção 6 do dashboard: concordância entre a página de status e os relatórios oficiais (issue #110).

Lê ``resultados/tabelas/triangulacao.csv`` (gerado por ``etapas/04_triangulacao.py``).
Os números são contados a partir das linhas da tabela; nada é recalculado dos dados brutos.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard_comum import CORES, avisar_falta, formatar, ler_tabela


def resumo_github(triangulacao: pd.DataFrame) -> dict[str, float]:
    gh = triangulacao[triangulacao["plataforma"] == "github"]
    pares = gh[gh["situacao"] == "ambas"]
    oficiais = gh[gh["situacao"].isin(("ambas", "somente_fonte_oficial"))]
    status = gh[gh["situacao"].isin(("ambas", "somente_status"))]
    batem = pares["horarios_batem_15min"].astype(str).str.lower() == "true"
    return {
        "oficiais": len(oficiais),
        "pares": len(pares),
        "status": len(status),
        "pareados_pct": 100 * len(pares) / len(oficiais) if len(oficiais) else float("nan"),
        "cobertura_pct": 100 * len(pares) / len(status) if len(status) else float("nan"),
        "batem": int(batem.sum()),
        "batem_pct": 100 * batem.mean() if len(pares) else float("nan"),
        "mediana_inicio": float(pares["diferenca_inicio_min"].abs().median()),
        "mediana_duracao": float(pares["diferenca_duracao_min"].abs().median()),
    }


def grafico_diferencas(triangulacao: pd.DataFrame) -> go.Figure:
    pares = triangulacao[(triangulacao["plataforma"] == "github") & (triangulacao["situacao"] == "ambas")]
    figura = go.Figure()
    figura.add_histogram(
        x=pares["diferenca_duracao_min"], name="GitHub", marker_color=CORES["github"], nbinsx=40,
    )
    figura.add_vrect(x0=-15, x1=15, fillcolor="#2e7d32", opacity=0.12, line_width=0,
                     annotation_text="±15 min", annotation_position="top left")
    figura.update_layout(
        title="Diferença de duração: página de status − relatório mensal (incidentes pareados)",
        xaxis_title="Diferença de duração (minutos)", yaxis_title="Incidentes (contagem)",
        legend_title="Plataforma", showlegend=True, height=400,
    )
    return figura


def render() -> None:
    st.header("6. Triangulação")
    st.markdown(
        "A página de status foi conferida contra uma segunda fonte oficial: os 12 **relatórios "
        "mensais de disponibilidade** do GitHub e uma **issue de produção** do GitLab. Pareamento "
        "por proximidade temporal (≤ 12 h), duração e assunto; \"bate\" = início **e** duração "
        "com diferença ≤ 15 min."
    )
    triangulacao = ler_tabela("triangulacao.csv")
    if triangulacao is None:
        avisar_falta("triangulacao.csv")
        return

    r = resumo_github(triangulacao)
    a, b, c = st.columns(3)
    a.metric("Ocorrências dos relatórios com par no status", f"{r['pares']} de {r['oficiais']}",
             f"{formatar(r['pareados_pct'], 1)}%", delta_color="off")
    b.metric("Incidentes do status cobertos pelos relatórios", f"{r['pares']} de {r['status']}",
             f"{formatar(r['cobertura_pct'], 1)}%", delta_color="off")
    c.metric("Pares com horários que batem (±15 min)", f"{r['batem']} de {r['pares']}",
             f"{formatar(r['batem_pct'], 1)}%", delta_color="off")
    st.caption(
        f"Diferença absoluta mediana: {formatar(r['mediana_inicio'])} min no início e "
        f"{formatar(r['mediana_duracao'])} min na duração."
    )
    st.plotly_chart(grafico_diferencas(triangulacao), width="stretch")
    st.markdown(
        "**Leitura:** quando o GitHub relata um incidente, ele quase sempre está na página de status "
        "com os mesmos horários. Mas o relatório mensal é **editorial**: cobre só uma parte dos "
        "incidentes do status. Ele confirma os horários, mas não substitui o histórico."
    )

    gitlab = triangulacao[triangulacao["plataforma"] == "gitlab"]
    if not gitlab.empty:
        st.subheader("GitLab (amostra de 1 issue de produção)")
        st.dataframe(
            gitlab[["id_status", "incidente_status", "inicio_status", "duracao_status_min",
                    "inicio_oficial", "duracao_oficial_min", "diferenca_inicio_min",
                    "diferenca_duracao_min", "link_oficial"]],
            hide_index=True, width="stretch",
        )
        st.warning(
            "Com n = 1, o caso do GitLab é evidência qualitativa: o status começou bem depois "
            "da janela de impacto descrita na issue. Isso mostra que \"duração\" pode medir "
            "comunicação, não impacto (ameaça de construto)."
        )
    st.caption("Método completo em `lab05/docs/triangulacao.md`.")
