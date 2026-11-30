"""Uptime mensal **oficial** de cada componente do GitHub Status (issue #111).

Fonte: ``https://www.githubstatus.com/uptime/<id_componente>?page=N``, a página
"Uptime History" do Statuspage (permitida pelo robots.txt, que só bloqueia
``/api/`` e ``/embed/``). Cada página traz três meses no atributo
``data-react-props``, com:

* ``uptime_percentage`` do mês (o número oficial, entre 0 e 1);
* por dia, ``m`` (segundos em *major outage*) e ``p`` (segundos em *partial
  outage*) e os incidentes do dia.

Conferido nos dados coletados em 2026-11-30 (UTC): o Statuspage calcula
``uptime = 1 − (m + 0,3·p) / segundos_do_mês``, por componente. *Degraded
performance* não reduz o uptime, e o que conta é o **estado do componente**
marcado pela equipe, não a duração do incidente.

Uso (a partir de ``lab05/code``; a única execução que acessa a internet)::

    python -m coleta.uptime_github --baixar
"""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path

from coleta._http import ClienteEducado, ErroColeta

BASE = "https://www.githubstatus.com"
URL_UPTIME = BASE + "/uptime/{componente}?page={pagina}"
URL_UPTIME_INICIAL = BASE + "/uptime"
PASTA_BRUTOS = Path(__file__).resolve().parents[1] / "dados" / "brutos" / "github"
PRIMEIRO_MES = "2025-11"
MAXIMO_PAGINAS = 8
MESES_EN = {
    nome: numero
    for numero, nome in enumerate(
        ["January", "February", "March", "April", "May", "June", "July",
         "August", "September", "October", "November", "December"],
        start=1,
    )
}


class ClienteSoCache(ClienteEducado):
    """Lê só ``dados/brutos/``; usado pelo comando único, que não acessa a internet."""

    def obter(self, url: str, arquivo: str) -> bytes:
        destino = self.pasta / arquivo
        if not destino.exists():
            raise ErroColeta(
                f"Modo só cache: falta {arquivo} ({url}). "
                "Rode 'python -m coleta.uptime_github --baixar' com internet."
            )
        return destino.read_bytes()


def ler_props(conteudo: bytes) -> dict:
    """Extrai o JSON de ``data-react-props`` da página de uptime."""
    achados = re.findall(r'data-react-props="([^"]*)"', conteudo.decode("utf-8"))
    if not achados:
        raise ErroColeta("Página de uptime sem data-react-props: o formato do Statuspage mudou?")
    return json.loads(html.unescape(achados[0]))


def componentes(cliente: ClienteEducado) -> dict[str, str]:
    """Nome → id dos componentes listados na página de uptime."""
    props = ler_props(cliente.obter(URL_UPTIME_INICIAL, "uptime/uptime.html"))
    return {item["name"]: item["value"] for item in props["component_select_list"]}


def linhas_da_pagina(props: dict) -> list[dict]:
    nome = props["component"]["name"]
    linhas = []
    for mes in props["months"]:
        major = sum(int(dia.get("m") or 0) for dia in mes["days"])
        parcial = sum(int(dia.get("p") or 0) for dia in mes["days"])
        linhas.append({
            "componente": nome,
            "mes": f"{mes['year']}-{MESES_EN[mes['name']]:02d}",
            # null quando o componente ainda não existia no mês: fica ausente, sem imputação.
            "uptime_oficial": None if mes["uptime_percentage"] is None else float(mes["uptime_percentage"]),
            "major_outage_s": major,
            "partial_outage_s": parcial,
        })
    return linhas


def coletar_uptime(cliente: ClienteEducado, primeiro_mes: str = PRIMEIRO_MES) -> list[dict]:
    """Uptime oficial mensal de todos os componentes, do mês corrente até ``primeiro_mes``."""
    linhas: list[dict] = []
    for nome, identificador in sorted(componentes(cliente).items()):
        for pagina in range(1, MAXIMO_PAGINAS + 1):
            props = ler_props(cliente.obter(
                URL_UPTIME.format(componente=identificador, pagina=pagina),
                f"uptime/{identificador}_pagina_{pagina:02d}.html",
            ))
            if props["component"]["name"] != nome:
                raise ErroColeta(f"Esperava {nome}, a página trouxe {props['component']['name']}")
            novas = linhas_da_pagina(props)
            linhas += novas
            if min(linha["mes"] for linha in novas) <= primeiro_mes:
                break
    vistos: set[tuple[str, str]] = set()
    unicas = []
    for linha in sorted(linhas, key=lambda l: (l["componente"], l["mes"])):
        chave = (linha["componente"], linha["mes"])
        if chave not in vistos:
            vistos.add(chave)
            unicas.append(linha)
    return unicas


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--baixar", action="store_true", help="permite acessar a internet (1 req/s)")
    argumentos = parser.parse_args()
    cliente = (ClienteEducado if argumentos.baixar else ClienteSoCache)(PASTA_BRUTOS)
    linhas = coletar_uptime(cliente)
    print(f"{len(linhas)} linhas (componente × mês); requisições nesta execução: {cliente.requisicoes}")


if __name__ == "__main__":
    main()
