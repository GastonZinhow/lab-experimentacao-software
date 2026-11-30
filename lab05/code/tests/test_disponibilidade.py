"""Testes da etapa 06 e do coletor de uptime oficial (issue #111). Nenhum acessa a internet."""

import calendar
import importlib.util
import shutil
from pathlib import Path

import pandas as pd
import pytest

from coleta import uptime_github
from coleta._http import ErroColeta

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "github" / "uptime"
CAMINHO = Path(__file__).resolve().parents[1] / "etapas" / "06_disponibilidade.py"
especificacao = importlib.util.spec_from_file_location("etapa_06_disponibilidade", CAMINHO)
etapa = importlib.util.module_from_spec(especificacao)
especificacao.loader.exec_module(etapa)

T = pd.Timestamp


def incidente(inicio: str, fim: str | None, **extra) -> dict:
    return {
        "plataforma": "github", "inicio_utc": T(inicio),
        "fim_utc": T(fim) if fim else pd.NaT, "impacto": "minor",
        "componente_equivalente": "git", **extra,
    }


def test_uniao_nao_conta_sobreposicao_duas_vezes() -> None:
    intervalos = [
        (T("2026-04-01T10:00Z"), T("2026-04-01T11:00Z")),
        (T("2026-04-01T10:30Z"), T("2026-04-01T12:00Z")),  # sobrepõe o primeiro
        (T("2026-04-01T13:00Z"), T("2026-04-01T13:15Z")),
    ]

    assert etapa.minutos_unidos(intervalos) == pytest.approx(135)
    assert etapa.minutos_unidos([]) == 0


def test_disponibilidade_corta_na_borda_do_mes_e_ignora_sem_fim() -> None:
    dados = pd.DataFrame([
        incidente("2026-03-31T23:00Z", "2026-04-01T01:00Z"),  # só 60 min caem em abril
        incidente("2026-04-10T00:00Z", None),                 # retroativo: sem fim, não entra
    ])

    valor, minutos, n, minutos_mes = etapa.disponibilidade_mensal(dados, "2026-04")

    assert minutos == pytest.approx(60)
    assert n == 1
    assert minutos_mes == 30 * 1440
    assert valor == pytest.approx(1 - 60 / (30 * 1440))


def test_calcular_tem_as_definicoes_e_pula_major_critical_sem_impacto() -> None:
    dados = pd.DataFrame([
        incidente("2026-04-05T00:00Z", "2026-04-05T06:00Z", impacto="critical"),
        incidente("2026-04-06T00:00Z", "2026-04-06T01:00Z", componente_equivalente="fora_do_escopo"),
        {**incidente("2026-04-07T00:00Z", "2026-04-07T02:00Z"), "plataforma": "gitlab", "impacto": ""},
    ])
    uptime = [{"componente": "Git Operations", "mes": "2026-04", "uptime_oficial": 1.0,
               "major_outage_s": 0, "partial_outage_s": 0}]

    tabela = etapa.calcular(dados, ["git"], uptime)
    abril = tabela[tabela["mes"] == "2026-04"].set_index(["plataforma", "definicao"])

    # Qualquer incidente: 6 h + 1 h; componentes equivalentes: só as 6 h do git.
    assert abril.loc[("github", "qualquer_incidente"), "minutos_indisponivel"] == pytest.approx(420)
    assert abril.loc[("github", "componentes_equivalentes"), "minutos_indisponivel"] == pytest.approx(360)
    assert abril.loc[("github", "major_critical"), "minutos_indisponivel"] == pytest.approx(360)
    assert ("gitlab", "major_critical") not in abril.index
    assert abril.loc[("github", "oficial:Git Operations"), "disponibilidade"] == 1.0
    assert abril.loc[("github", "independente_the_register"), "disponibilidade"] == pytest.approx(0.7833)
    assert list(tabela.columns) == list(etapa.COLUNAS)


def test_uptime_oficial_lido_de_pagina_real_salva(tmp_path: Path) -> None:
    pasta = tmp_path / "github"
    shutil.copytree(FIXTURES, pasta / "uptime")
    cliente = uptime_github.ClienteSoCache(pasta)

    assert uptime_github.componentes(cliente)["Git Operations"] == "8l4ygp009s5s"
    props = uptime_github.ler_props(cliente.obter("x", "uptime/8l4ygp009s5s_pagina_01.html"))
    linhas = {linha["mes"]: linha for linha in uptime_github.linhas_da_pagina(props)}

    outubro = linhas["2026-10"]
    assert outubro["componente"] == "Git Operations"
    assert outubro["major_outage_s"] == 411  # 07/10/2026
    # Fórmula do Statuspage: 1 − (major + 0,3·partial) / segundos do mês.
    segundos = calendar.monthrange(2026, 10)[1] * 86400
    assert outubro["uptime_oficial"] == pytest.approx(
        1 - (outubro["major_outage_s"] + 0.3 * outubro["partial_outage_s"]) / segundos
    )


def test_so_cache_nao_acessa_a_internet(tmp_path: Path) -> None:
    with pytest.raises(ErroColeta, match="Modo só cache"):
        uptime_github.ClienteSoCache(tmp_path).obter("https://www.githubstatus.com/uptime", "uptime/uptime.html")
