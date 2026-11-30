"""Peças comuns às seções do dashboard: cores, caminhos e leitura dos dados.

Toda seção pode fazer ``from dashboard_comum import ...`` sem depender do
código de outra pessoa. Enquanto ``incidentes.csv`` não existir, os dados vêm de
``exemplo_incidentes.csv`` e a seção deve chamar ``avisar_se_exemplo``.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

PASTA_CODIGO = Path(__file__).resolve().parent
PASTA_DADOS = PASTA_CODIGO / "dados"
PASTA_RESULTADOS = PASTA_CODIGO / "resultados"
ARQUIVO_INCIDENTES = PASTA_DADOS / "processados" / "incidentes.csv"
ARQUIVO_EXEMPLO = PASTA_DADOS / "processados" / "exemplo_incidentes.csv"

JANELA_INICIO = "2025-11-01T00:00:00Z"
JANELA_FIM = "2026-10-31T23:59:59Z"

CORES = {"github": "#6e40c9", "gitlab": "#fc6d26"}
NOMES = {"github": "GitHub.com", "gitlab": "GitLab.com"}
COLUNAS = (
    "plataforma",
    "id",
    "titulo",
    "componentes_originais",
    "componente_equivalente",
    "impacto",
    "inicio_utc",
    "fim_utc",
    "duracao_min",
    "fonte",
    "url",
)


def carregar_incidentes(
    real: Path = ARQUIVO_INCIDENTES, exemplo: Path = ARQUIVO_EXEMPLO
) -> tuple[pd.DataFrame, bool]:
    """Lê os incidentes no formato comum.

    Devolve ``(tabela, eh_exemplo)``. Datas vêm como ``datetime`` em UTC.
    """
    eh_exemplo = not real.exists()
    tabela = pd.read_csv(exemplo if eh_exemplo else real, dtype={"id": str})
    faltando = [coluna for coluna in COLUNAS if coluna not in tabela.columns]
    if faltando:
        raise ValueError(f"Colunas ausentes no formato comum: {', '.join(faltando)}")
    for coluna in ("inicio_utc", "fim_utc"):
        tabela[coluna] = pd.to_datetime(tabela[coluna], utc=True, errors="coerce")
    return tabela, eh_exemplo


PASTA_TABELAS = PASTA_RESULTADOS / "tabelas"
ARQUIVO_RESUMO_COLETA = PASTA_DADOS / "brutos" / "resumo_coleta.json"


def ler_tabela(nome: str, pasta: Path | None = None) -> pd.DataFrame | None:
    """Lê ``resultados/tabelas/<nome>``; devolve ``None`` se o comando único ainda não o gerou."""
    caminho = (pasta or PASTA_TABELAS) / nome
    if not caminho.exists():
        return None
    return pd.read_csv(caminho, dtype={"id_status": str})


def ler_texto(nome: str, pasta: Path | None = None) -> str | None:
    caminho = (pasta or PASTA_TABELAS) / nome
    return caminho.read_text(encoding="utf-8") if caminho.exists() else None


def secao_markdown(texto: str, titulo: str) -> str:
    """Trecho de um markdown gerado entre ``## <titulo>`` e o próximo ``## ``."""
    marcador = f"## {titulo}"
    if marcador not in texto:
        return ""
    trecho = texto.split(marcador, 1)[1]
    return trecho.split("\n## ", 1)[0].strip()


def conclusao_testes(hipotese: str, pasta: Path | None = None) -> str | None:
    """Frase de conclusão de ``testes.md`` para ``H-F`` ou ``H-R``."""
    texto = ler_texto("testes.md", pasta)
    if texto is None:
        return None
    for linha in secao_markdown(texto, "Conclusões").splitlines():
        if f"({hipotese}):**" in linha:
            return linha.split(":**", 1)[1].strip()
    return None


def avisar_falta(nome: str) -> None:
    import streamlit as st

    st.info(f"`resultados/tabelas/{nome}` ainda não existe. Rode `python lab05/code/run_all.py`.")


def formatar(valor: float, casas: int = 2) -> str:
    """Número com vírgula decimal."""
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def avisar_se_exemplo(eh_exemplo: bool) -> None:
    """Mostra na seção que os números ainda são fictícios."""
    if eh_exemplo:
        import streamlit as st

        st.warning(
            "Dados de exemplo (fictícios). Os números desta seção só valem depois que "
            "`dados/processados/incidentes.csv` for gerado pelo comando único."
        )
