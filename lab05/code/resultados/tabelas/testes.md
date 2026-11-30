# Testes de hipótese e tamanho do efeito

> Gerado por `etapas/05_testes.py` (issue #108). Não edite à mão: rode o comando único.

Amostra: incidentes das categorias comparáveis (mesma da etapa 03): GitHub 134, GitLab 86. α = 0,05 bilateral; bootstrap com B = 10000 e `numpy.random.default_rng(42)`.

## Conclusões

- **Frequência (H-F):** Rejeitamos H₀-F (Wilcoxon pareado, W = 3,5, p = 0,006; Holm = 0,006): nos componentes equivalentes, o GitHub publicou 1,56 vezes mais incidentes que o GitLab no ano (IC 95% 1,24 a 2,05).
- **Tempo de recuperação (H-R):** Rejeitamos H₀-R (Mann-Whitney, U = 2941, p < 0,001; Holm < 0,001): os incidentes do GitLab tendem a durar mais, com efeito médio (Cliff's δ = -0,46, IC 95% -0,59 a -0,32); a mediana do GitHub é 78,8 min e a do GitLab 190,0 min (diferença -111,2 min, IC 95% -178,1 a -73,8).

Estudo observacional: as diferenças são de **incidentes publicados** nas páginas de status e não permitem atribuir causa. Ver ameaças em `lab05/docs/ameacas.md`.

## Testes principais

| hipotese | teste | n_github | n_gitlab | estatistica | p_valor | p_holm | efeito | valor_efeito | ic95_inf | ic95_sup | magnitude | decisao |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H-F | wilcoxon_pareado_mes | 134 | 86 | 3,5 | 0,005859 | 0,005859 | razao_taxas_github_gitlab | 1,558 | 1,237 | 2,05 |  | rejeita H0 |
| H-F | poisson_exato_razao_taxas | 134 | 86 |  | 0,001474 |  | razao_taxas_github_gitlab | 1,558 |  |  |  | rejeita H0 |
| H-R | mann_whitney | 126 | 86 | 2941 | 1,634e-08 | 3,269e-08 | cliff_delta | -0,4572 | -0,5897 | -0,3156 | médio | rejeita H0 |
| H-R | bootstrap_mediana | 126 | 86 |  |  |  | diferenca_medianas_min | -111,2 | -178,1 | -73,79 |  |  |
| H-R | welch_t_log | 126 | 86 | -5,957 | 1,591e-08 |  |  |  |  |  |  | rejeita H0 |

## Por componente equivalente (Holm dentro de cada hipótese)

| hipotese | componente_equivalente | teste | n_github | n_gitlab | estatistica | p_valor | p_holm | efeito | valor_efeito | ic95_inf | ic95_sup | magnitude | decisao |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H-F | api | wilcoxon_pareado_mes | 21 | 2 | 0 | 0,003906 | 0,02344 | razao_taxas_github_gitlab | 10,5 | 3,667 | 27 |  | rejeita H0 (Holm) |
| H-F | ci_cd | wilcoxon_pareado_mes | 79 | 37 | 5 | 0,01172 | 0,03906 | razao_taxas_github_gitlab | 2,135 | 1,475 | 3,167 |  | rejeita H0 (Holm) |
| H-F | git | wilcoxon_pareado_mes | 25 | 14 | 18 | 0,1108 | 0,1108 | razao_taxas_github_gitlab | 1,786 | 1 | 2,9 |  | não rejeita H0 (Holm) |
| H-F | pacotes | wilcoxon_pareado_mes | 10 | 2 | 0 | 0,007812 | 0,03906 | razao_taxas_github_gitlab | 5 | 2,25 | 11 |  | rejeita H0 (Holm) |
| H-F | pages | wilcoxon_pareado_mes | 22 | 0 | 0 | 0,007812 | 0,03906 | razao_taxas_github_gitlab |  |  |  |  | rejeita H0 (Holm) |
| H-F | web | wilcoxon_pareado_mes | 54 | 36 | 12 | 0,03516 | 0,07031 | razao_taxas_github_gitlab | 1,5 | 1,135 | 2,032 |  | não rejeita H0 (Holm) |
| H-R | api | nao_executado | 19 | 2 |  |  |  |  |  |  |  |  |  |
| H-R | ci_cd | mann_whitney | 77 | 37 | 889 | 0,001205 | 0,002204 | cliff_delta | -0,3759 | -0,5711 | -0,1681 | médio | rejeita H0 (Holm) |
| H-R | git | mann_whitney | 22 | 14 | 45 | 0,0004302 | 0,001291 | cliff_delta | -0,7078 | -0,9351 | -0,4026 | grande | rejeita H0 (Holm) |
| H-R | pacotes | nao_executado | 10 | 2 |  |  |  |  |  |  |  |  |  |
| H-R | pages | nao_executado | 22 | 0 |  |  |  |  |  |  |  |  |  |
| H-R | web | mann_whitney | 52 | 36 | 551 | 0,001102 | 0,002204 | cliff_delta | -0,4113 | -0,6335 | -0,1741 | médio | rejeita H0 (Holm) |

## Sensibilidades

| recorte | hipotese | teste | n_github | n_gitlab | estatistica | p_valor | p_holm | efeito | valor_efeito | ic95_inf | ic95_sup | magnitude | decisao | observacao |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sem_retroativos | H-F | wilcoxon_pareado_mes | 126 | 86 | 5 | 0,009766 |  | razao_taxas_github_gitlab | 1,465 | 1,165 | 1,931 |  | rejeita H0 | 12 meses pareados; mediana das diferenças mensais = 2; IC da razão por bootstrap pareado por mês |
| sem_maior_incidente | H-F | wilcoxon_pareado_mes | 133 | 85 | 4 | 0,006836 |  | razao_taxas_github_gitlab | 1,565 | 1,223 | 2,1 |  | rejeita H0 | 12 meses pareados; mediana das diferenças mensais = 3; IC da razão por bootstrap pareado por mês |
| sem_maior_incidente | H-R | mann_whitney | 125 | 85 | 2857 | 1,348e-08 |  | cliff_delta | -0,4622 | -0,5962 | -0,3218 | médio | rejeita H0 | δ < 0: incidentes do GitLab tendem a durar mais; δ > 0: os do GitHub; IC por bootstrap |
| sem_maior_incidente | H-R | bootstrap_mediana | 125 | 85 |  |  |  | diferenca_medianas_min | -106 | -159,4 | -73,7 |  |  | mediana GitHub − mediana GitLab (minutos) |
| so_componente_publicado | H-F e H-R | nao_executado | 112 | 0 |  |  |  |  |  |  |  |  |  | o iCal do GitLab não publica componente: todos os incidentes do GitLab foram classificados pelo título, então não sobra amostra do GitLab |
| so_major_critical | H-F e H-R | nao_executado | 49 | 0 |  |  |  |  |  |  |  |  |  | o iCal do GitLab não publica impacto: não há como selecionar major/critical no GitLab |
