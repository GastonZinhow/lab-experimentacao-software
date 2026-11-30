"""Seção 3 do dashboard: fontes, janela, totais e resultado da validação (issue #110).

Só lê arquivos gerados pelo comando único: ``dados/brutos/resumo_coleta.json``,
``resultados/tabelas/descritiva.csv`` e ``resultados/tabelas/validacao.md``.
"""

from __future__ import annotations

import json

import streamlit as st

from dashboard_comum import (
    ARQUIVO_RESUMO_COLETA,
    CORES,
    JANELA_FIM,
    JANELA_INICIO,
    NOMES,
    avisar_falta,
    ler_tabela,
    ler_texto,
    secao_markdown,
)

FONTES = (
    "| | GitHub.com | GitLab.com |\n"
    "|---|---|---|\n"
    "| Página | [githubstatus.com](https://www.githubstatus.com) (Atlassian Statuspage) | "
    "[status.gitlab.com](https://status.gitlab.com) (status.io) |\n"
    "| O que foi coletado | `history.json` (lista) + `/incidents/<código>.json` (detalhe) | "
    "Feed iCalendar `all.ics` (todos os incidentes desde 2018) |\n"
    "| Como | Coletor automático, 1 req/s, permitido pelo robots.txt | "
    "Salvo à mão pelo navegador (robots.txt bloqueia `/pages/*` para robôs) |\n"
    "| Componente | Publicado; sem componente → regra pelo título | "
    "Não publicado → regra pelo título |\n"
    "| Impacto | Publicado (`minor`, `major`, `critical`, `none`) | **Não publicado** |\n"
)


def carregar_resumo_coleta() -> dict | None:
    if not ARQUIVO_RESUMO_COLETA.exists():
        return None
    return json.loads(ARQUIVO_RESUMO_COLETA.read_text(encoding="utf-8"))


def totais_comparaveis() -> dict[str, int]:
    descritiva = ler_tabela("descritiva.csv")
    if descritiva is None:
        return {}
    resumo = descritiva[descritiva["metrica"] == "frequencia_resumo"]
    return {linha.plataforma: int(linha.valor) for linha in resumo.itertuples()}


def render() -> None:
    st.header("3. Dados e coleta")
    st.markdown(
        f"Janela: **{JANELA_INICIO}** a **{JANELA_FIM}** (12 meses fechados, UTC). "
        "Os dados brutos ficam versionados sem nenhuma alteração; o processamento não acessa a internet."
    )
    st.markdown(FONTES)

    resumo = carregar_resumo_coleta()
    comparaveis = totais_comparaveis()
    if resumo is None:
        st.info("`dados/brutos/resumo_coleta.json` ainda não existe. Rode o comando único.")
    else:
        colunas = st.columns(2)
        for coluna, (plataforma, dados) in zip(colunas, resumo["plataformas"].items()):
            with coluna:
                st.markdown(
                    f"<h4 style='color:{CORES[plataforma]};margin-bottom:0'>{NOMES[plataforma]}</h4>",
                    unsafe_allow_html=True,
                )
                a, b = st.columns(2)
                a.metric("Incidentes na janela", dados["incidentes"])
                b.metric("Em componentes comparáveis", comparaveis.get(plataforma, "—"))
                coleta = dados["coleta"]
                st.caption(
                    f"Coleta: {coleta['primeira_resposta_utc']} a {coleta['ultima_resposta_utc']} · "
                    f"{coleta['respostas_salvas']} resposta(s) salva(s)"
                )

    st.subheader("Validação dos dados")
    validacao = ler_texto("validacao.md")
    if validacao is None:
        avisar_falta("validacao.md")
        return
    st.markdown(secao_markdown(validacao, "Resumo"))
    verificacoes = secao_markdown(validacao, "Verificações finais do `incidentes.csv`")
    if verificacoes:
        st.success(verificacoes.replace("\n\n", " "))
    st.caption(
        "Detalhes (retroativos, classificação pelo título, `sem_componente`) em "
        "`lab05/code/resultados/tabelas/validacao.md`."
    )
