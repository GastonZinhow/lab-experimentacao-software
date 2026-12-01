"""Seção 8 do dashboard: ameaças, conclusão e próximos passos (issue #114)."""

from __future__ import annotations

import streamlit as st


RESPOSTA = (
    "Entre novembro de 2025 e outubro de 2026, nos componentes equivalentes, "
    "o GitHub publicou **1,56 vez mais incidentes** que o GitLab (134 × 86; IC 95% "
    "1,24–2,05), porém os incidentes do GitLab foram mais longos (medianas de "
    "**190,0 × 78,8 min**; Cliff's δ = −0,46, efeito médio)."
)

LIMITACOES = (
    "- **Construto:** página de status mede incidentes publicados, não todas as falhas nem todo o "
    "período de impacto; critérios de publicação podem diferir entre empresas.\n"
    "- **Interna:** escala, arquitetura, equipes e a migração do GitHub para Azure não foram "
    "controladas; o desenho observacional não permite atribuir causa.\n"
    "- **Conclusão:** a frequência tem somente 12 meses pareados; incidentes do mesmo evento "
    "podem ser dependentes. Holm, testes de postos, intervalos de confiança e sensibilidades "
    "reduzem, mas não eliminam, esses riscos.\n"
    "- **Externa:** os resultados valem apenas para GitHub.com e GitLab.com (SaaS), componentes "
    "comuns e a janela estudada — não para versões self-managed, outros anos ou plataformas."
)


def render() -> None:
    st.header("8. Ameaças e conclusão")
    st.subheader("O que o estudo mostrou?")
    st.markdown(RESPOSTA)

    col_f, col_r = st.columns(2)
    with col_f:
        st.markdown("#### H-F · frequência")
        st.success(
            "Rejeitamos H₀-F (Wilcoxon pareado, p = 0,006 após Holm): o GitHub publicou "
            "mais incidentes nos componentes equivalentes."
        )
    with col_r:
        st.markdown("#### H-R · recuperação")
        st.success(
            "Rejeitamos H₀-R (Mann-Whitney, p < 0,001 após Holm): os incidentes do "
            "GitLab tendem a durar mais."
        )

    st.subheader("O que isso significa para quem usa?")
    st.info(
        "No cenário central, uma organização que usa todos os componentes equivalentes teve "
        "**14,7 h/mês** com incidente aberto no GitHub e **22,7 h/mês** no GitLab. "
        "São horas de exposição do serviço, não horas de trabalho perdidas nem custo financeiro."
    )

    st.subheader("Até onde a conclusão vale?")
    st.markdown(LIMITACOES)

    st.subheader("Próximos estudos")
    st.markdown(
        "1. Medir disponibilidade e latência externamente, como usuário comum, por 12 meses, "
        "com no máximo **1 requisição por segundo** e sem teste de carga.\n"
        "2. Aplicar um survey com usuários para medir percepção, interrupção do trabalho, "
        "estratégias de contorno e custo percebido.\n"
        "3. Repetir a análise em outras janelas e usar bootstrap em blocos por dia ou semana.\n"
        "4. Ampliar a triangulação com telemetria independente e mais incidentes de produção."
    )

    st.caption(
        "Conclusão causal não é possível: o estudo compara o que as duas plataformas publicaram. "
        "Detalhes e evidências: docs/conclusao.md e docs/ameacas.md."
    )
