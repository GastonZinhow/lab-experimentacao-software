# Roteiro da apresentação — reunião com o CTO

> Primeira versão da issue #116. Duração-alvo: **10 minutos**. Apoio: dashboard + relatório.

## Enquadramento

**Situação simulada:** o CTO pergunta qual plataforma apresenta menor risco operacional para uma
equipe que depende de git, API, web, CI/CD, pacotes e Pages. O grupo apresenta evidência suficiente
para uma decisão de contingência, sem transformar associação em causalidade.

## Roteiro cronometrado

| Tempo | Quem fala | Tela/apoio | Fala e ação |
|---:|---|---|---|
| 0:00–0:45 | **Matheus** | Cabeçalho + seção 1 | “Comparamos GitHub.com e GitLab.com, dois SaaS reais e de alto impacto. O GitHub declara 225 mi+ de desenvolvedores e 4 mi+ de organizações; o GitLab, 50 mi+ de usuários e 100 mil+ organizações.” Explicar que o objeto é o serviço, não repositórios. |
| 0:45–1:45 | **Matheus** | Seção 2 | Apresentar a pergunta, a janela de 12 meses, H-F/H-R e o desenho observacional. Resumir o caminho: status → normalização → componentes equivalentes → testes → triangulação → impacto. |
| 1:45–2:30 | **Matheus** | Tabela das categorias | Nomear as 7 categorias: empírica, observacional, quantitativa, descritiva, comparativa, correlacional e estudo de campo. Justificar em uma frase e enfatizar “sem causa”. |
| 2:30–3:10 | **Mirelly** | Slide de reaproveitamento | Lab01: coleta/Kanban; Lab02: protocolo; Lab03: falhas e recuperação; Lab04: testes/comando/dashboard. Novidades: status, equivalência, triangulação e impacto. |
| 3:10–4:25 | **Mirelly** | Seção 4 | H-F: 134 × 86; razão 1,56 (IC 1,24–2,05); Wilcoxon p = 0,006 após Holm. Dizer “publicou mais”, nunca “falhou mais”. |
| 4:25–5:40 | **Mirelly** | Seção 5 | H-R: medianas 78,8 × 190,0 min; δ = −0,46; p < 0,001. Explicar efeito médio e por que mediana/postos foram usados. |
| 5:40–6:30 | **Luisa** | Seção 6 | Triangulação: GitHub 98,5% pareados, 73,4% concordam em ±15 min, mas relatório cobre 22,1% do status; caso GitLab começou 517 min depois do impacto na issue. |
| 6:30–7:50 | **Luisa** | Seção 7 | Cenário central por organização: 14,7 h/mês GitHub × 22,7 h/mês GitLab. Explicar 5,3 h da frequência contra 13,3 h da duração e definir “exposição”. |
| 7:50–9:00 | **Luisa** | Seção 8 | Quatro validades: publicação/comunicação; variáveis não controladas; n = 12 e dependência; escopo SaaS/um ano. Dizer o que não é possível afirmar: causa, horas perdidas e custo. |
| 9:00–10:00 | **Matheus** | Resposta final | “O GitHub publicou mais incidentes, mas os do GitLab duraram mais; para uma organização, a duração pesou mais.” Recomendar planos de contingência e propor medição externa ≤1 req/s + survey. Encerrar em 9:45 e reservar 15 s de margem. |

## Frases que precisam sair exatamente corretas

- “O GitHub **publicou** 1,56 vez mais incidentes nos componentes equivalentes.”
- “Os incidentes publicados pelo GitLab **tenderam a durar mais**, com efeito médio.”
- “14,7 e 22,7 horas são horas de **exposição a incidente aberto**, não horas de trabalho perdidas.”
- “O estudo é observacional e não identifica a causa da diferença.”

## Troca de apresentador

Todos devem saber explicar qualquer trecho. Antes da apresentação, cada integrante deve ensaiar uma
vez o bloco de outra pessoa e responder: por que esses testes, por que componentes equivalentes, a
página de status é confiável e o que não se pode afirmar.

## Checklist do ensaio

- [ ] Rodar `python lab05/code/run_all.py --verificar-reprodutibilidade`.
- [ ] Abrir o dashboard antes da aula e testar as oito seções.
- [ ] Exportar ou capturar as telas essenciais para o plano de contingência.
- [ ] Cronometrar duas vezes; meta entre 9:30 e 9:50.
- [ ] Conferir que os três integrantes usam “incidentes publicados”.
- [ ] Não abrir páginas externas nem rodar coleta ao vivo.
