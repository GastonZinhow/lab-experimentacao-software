"""Seção 2 do dashboard: pergunta, hipóteses, método e as 7 categorias (issue #113).

Fonte do texto: ``lab05/docs/categorias.md`` (versão final, S03), ``gqm.md`` e
``plano_analise.md``. Os números citados vêm das tabelas versionadas
(``testes.md``, ``triangulacao.csv``, ``impacto_cenarios.csv``) e estão
copiados aqui como texto, como na seção 1.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard_comum import JANELA_FIM, JANELA_INICIO

PERGUNTA = (
    "**O GitHub.com e o GitLab.com diferem na frequência de incidentes e no tempo de "
    "recuperação, considerando apenas componentes equivalentes, nos últimos 12 meses?**"
)

HIPOTESES = (
    "| Hipótese | H₀ | Teste principal | Tamanho do efeito |\n"
    "|---|---|---|---|\n"
    "| **H-F** (frequência) | A mediana das diferenças mensais pareadas é zero | Wilcoxon pareado por mês (n = 12) | Razão de taxas com IC 95% por bootstrap |\n"
    "| **H-R** (recuperação) | A distribuição das durações é igual | Mann-Whitney U | Cliff's δ e diferença de medianas com IC 95% |\n"
)

METODO = (
    "1. **Coleta** dos incidentes publicados: GitHub pelo histórico JSON do githubstatus.com "
    "(coletor automático, 1 req/s); GitLab pelo iCalendar do status.gitlab.com, salvo à mão "
    "(o robots.txt bloqueia robôs em `/pages/*`).\n"
    "2. **Normalização** no formato comum e classificação em **componentes equivalentes** "
    "(git, API, web, CI/CD, pacotes, Pages); o GitLab não publica componente, então 95% dos "
    "incidentes dele foram classificados por regras escritas sobre o título.\n"
    "3. **Análise**: descritiva, testes, tamanho do efeito, Holm e sensibilidades "
    "(semente 42, comando único reproduzível).\n"
    "4. **Triangulação** com relatórios mensais do GitHub, uma issue de produção do GitLab "
    "e a medição independente citada pelo The Register.\n"
    "5. **Impacto**: horas por mês com incidente, com números públicos e três cenários."
)

CATEGORIAS = pd.DataFrame(
    [
        ("1. Natureza", "Aplicada",
         "Pergunta prática de quem escolhe ou opera uma plataforma; o resultado virou horas por mês "
         "com incidente para uma organização (14,7 h no GitHub × 22,7 h no GitLab, cenário central)."),
        ("2. Objetivos", "Descritiva, com parte exploratória",
         "Descreve e compara frequência e duração. Exploratória: descobrimos que o iCal do GitLab "
         "não tem componente nem impacto e que a \"disponibilidade\" vai de 81% a 100% conforme a "
         "definição. Não é explicativa: não sabemos a causa."),
        ("3. Abordagem", "Quantitativa, com apoio qualitativo",
         "Contagens e durações com testes e efeito. O qualitativo (ler títulos e relatórios) só "
         "classificou e conferiu os dados, e virou regra escrita."),
        ("4. Procedimentos", "Documental / dados de operação (ex post facto), com triangulação",
         "Registros públicos das próprias empresas, sobre incidentes que já aconteceram. Triangulação "
         "executada com 3 tipos de fonte. Não é survey, experimento nem mineração de repositório."),
        ("5. Tempo", "Longitudinal retrospectivo",
         "12 meses analisados como série, com meses pareados no teste de frequência; dados já "
         "publicados. As durações foram comparadas como uma amostra do período (corte transversal)."),
        ("6. Controle", "Observacional",
         "Nada foi manipulado, sem grupo de controle nem sorteio. Só controlamos a régua: mesmos "
         "componentes, mesma janela, mesmas regras e sensibilidades."),
        ("7. Nível de evidência", "Baixo a moderado (associação, não causa)",
         "Moderado para H-R: efeito médio e robusto, horários do GitHub confirmados (73,4% batem "
         "±15 min). Baixo a moderado para H-F: n = 12 meses e ninguém confirma a contagem (relatórios "
         "cobrem 22,1%); pode ser política de publicação."),
    ],
    columns=["Categoria", "Classificação final", "Justificativa"],
)

TRIANGULACAO_E_EVIDENCIA = (
    "| Achado da triangulação | Efeito no nível de evidência |\n"
    "|---|---|\n"
    "| GitHub: 64 de 65 ocorrências dos relatórios (98,5%) estão no status; 73,4% dos pares batem ±15 min | **Fortalece**: horários confiáveis |\n"
    "| GitHub: relatórios cobrem só 64 de 290 incidentes do status (22,1%) | **Enfraquece** a frequência: a contagem não é confirmada |\n"
    "| GitLab (#20878, n = 1): status começou 517 min depois do impacto | **Enfraquece** a duração como medida de impacto, mas aponta para subestimação do GitLab |\n"
    "| Nossa reconstrução fica a 1–3 pontos da medição independente | **Fortalece**: o pipeline reproduz terceiros |\n"
)

COMO_LER = (
    "Por isso escrevemos \"o GitHub **publicou** mais incidentes\" e \"os incidentes **publicados** "
    "do GitLab duram mais\", e não \"o GitHub **é** menos confiável\". As conclusões valem só para "
    "GitHub.com e GitLab.com (SaaS), nos componentes equivalentes, nesta janela."
)


def render() -> None:
    st.header("2. Pergunta e método")
    st.markdown(PERGUNTA)
    st.caption(
        f"Janela: {JANELA_INICIO} a {JANELA_FIM} (UTC) · objeto: o serviço em operação, "
        "visto pelas páginas de status públicas"
    )

    st.subheader("Hipóteses confirmatórias")
    st.markdown(HIPOTESES)
    st.caption("α = 0,05 bilateral; Holm entre H-F e H-R. Plano escrito antes da coleta completa.")

    st.subheader("O que foi feito")
    st.markdown(METODO)

    st.subheader("As 7 categorias da pesquisa (versão final)")
    st.dataframe(CATEGORIAS, hide_index=True, width="stretch")

    with st.expander("Como a triangulação definiu o nível de evidência"):
        st.markdown(TRIANGULACAO_E_EVIDENCIA)

    st.info(COMO_LER)
    st.caption("Justificativa completa de cada categoria em `lab05/docs/categorias.md`.")
