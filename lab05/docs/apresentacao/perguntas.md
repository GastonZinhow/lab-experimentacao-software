# Perguntas prováveis e respostas curtas

> Material final da issue #118. Cada resposta cabe em 30 a 45 segundos e termina no limite da
> evidência quando necessário.

## Método e escopo

### 1. Qual foi exatamente o objeto estudado?

Os serviços SaaS GitHub.com e GitLab.com em operação, vistos pelos incidentes que as empresas
publicaram nas páginas de status. O grupo não minerou commits, issues ou pull requests de
repositórios. A janela cobre novembro de 2025 a outubro de 2026, em UTC.

### 2. Por que comparar somente componentes equivalentes?

As plataformas publicam taxonomias diferentes. Comparar todos os componentes misturaria serviços
sem par, como Copilot e Duo. O mapa reduz ambos os lados a git, API, web, CI/CD, pacotes e Pages.
Isso melhora a comparabilidade, embora perca parte do produto de cada fornecedor.

### 3. Por que o estudo é observacional e não um experimento?

O grupo não atribuiu plataforma, não provocou incidentes e não controlou tráfego, arquitetura ou
equipes. Os eventos já tinham ocorrido. O grupo controlou somente a régua de comparação: mesma
janela, mesmos componentes e mesmas regras.

### 4. Quais são as sete categorias finais?

Natureza aplicada; objetivos descritivos com parte exploratória; abordagem quantitativa com apoio
qualitativo; pesquisa documental e dados de operação ex post facto, com triangulação; tempo
longitudinal retrospectivo; controle observacional; nível de evidência baixo a moderado. H-R tem
evidência moderada e H-F, baixa a moderada.

## Testes e resultados

### 5. Por que usar Wilcoxon para frequência?

A unidade de H-F é o mês. Existem somente 12 pares e as contagens não justificam normalidade. O
Wilcoxon compara as diferenças mensais pareadas sem supor distribuição normal. O teste exato de
Poisson aparece apenas como complemento porque as contagens têm sobredispersão.

### 6. Por que usar Mann-Whitney para duração?

As durações são assimétricas e têm caudas longas. O Mann-Whitney trabalha com postos e evita a
suposição de normalidade. A interpretação principal é dominância entre distribuições. A mediana e
seu intervalo ajudam a traduzir o efeito em minutos.

### 7. Por que aplicar Holm?

O estudo tem duas hipóteses confirmatórias. Testar ambas a 5% sem correção aumentaria a chance de
um falso positivo na família. Holm controla esse risco e preserva mais poder que Bonferroni simples.
As comparações por componente recebem Holm dentro de cada família e permanecem exploratórias.

### 8. O que significa Cliff's δ = −0,46?

O sinal negativo indica que um incidente escolhido ao acaso no GitLab tende a durar mais que um do
GitHub, conforme a ordem usada no cálculo. O módulo 0,46 representa efeito médio. O IC 95% vai de
−0,59 a −0,32 e não inclui zero.

### 9. Qual é a resposta para H-F?

Rejeitamos H₀-F. O GitHub publicou 134 incidentes comparáveis e o GitLab 86. A razão de taxas foi
1,56, com IC 95% de 1,24 a 2,05 e p = 0,006 após Holm. A frase correta usa “publicou mais”, não
“falhou mais”.

### 10. Qual é a resposta para H-R?

Rejeitamos H₀-R. As medianas foram 78,8 min no GitHub e 190,0 min no GitLab. A diferença foi de
111,2 min a mais no GitLab e Cliff's δ teve módulo 0,46. A sensibilidade sem o maior incidente
preservou a conclusão.

## Fonte e validade

### 11. A página de status é confiável?

Ela é útil para medir o que a empresa publicou, mas não representa toda a falha real. No GitHub,
64 de 65 eventos dos relatórios mensais tiveram par no status e 73,4% dos pares concordaram em
início e duração dentro de 15 min. Porém, os relatórios cobrem só 22,1% dos incidentes do status.

### 12. O que a triangulação do GitLab mostrou?

No único caso com horários completos, a issue de produção registrou impacto 517 min antes do início
publicado no status. Isso mostra que duração de comunicação e duração de impacto podem divergir.
Como n = 1, o caso qualifica a conclusão e não estima um percentual para todo o GitLab.

### 13. O componente do GitLab foi observado diretamente?

Quase nunca. O iCalendar não publica componente e 95% dos incidentes do GitLab receberam categoria
por regras versionadas sobre o título. Essa limitação enfraquece resultados por componente. A
conclusão principal usa o total comparável e trata categorias como exploração.

### 14. O que não é possível afirmar?

Não podemos afirmar causa, superioridade geral, número real de falhas, horas de trabalho perdidas ou
custo financeiro. Também não generalizamos para GitHub Enterprise Server, GitLab self-managed ou
Dedicated, outros anos e outras plataformas.

### 15. Por que 2026 pode ser um período atípico?

O GitHub passou por migração de infraestrutura para Azure e teve meses turbulentos. Isso pode
elevar a frequência desta janela. O estudo registra o contexto, restringe a conclusão ao período e
propõe replicação em outra janela.

## Impacto e decisão

### 16. De onde vêm 14,7 h e 22,7 h por mês?

O cenário central multiplica incidentes médios por mês pela mediana da duração: 11,17 × 78,8 min
para GitHub e 7,17 × 190,0 min para GitLab. O resultado mede horas com incidente aberto para uma
organização que usa todos os componentes equivalentes.

### 17. Essas horas representam produtividade perdida?

Não. Elas representam exposição a um serviço marcado como incidente. Uma pessoa pode não usar o
componente naquele momento, tentar novamente ou mudar de tarefa. Um survey com usuários seria
necessário para estimar interrupção e produtividade.

### 18. Então qual plataforma o CTO deveria escolher?

Os dados não sustentam uma recomendação universal. O GitHub publicou mais incidentes, porém mais
curtos. O GitLab publicou menos, porém mais longos. Para uma equipe sensível a interrupções longas,
o resultado favorece contingências mais fortes no GitLab. A escolha também depende de funções,
custo, arquitetura e tolerância ao risco, fatores fora deste estudo.

### 19. Qual trabalho futuro mais reduziria a incerteza?

Medir disponibilidade e latência externamente por outra janela, como usuário comum e com no máximo
1 requisição por segundo, reduziria a dependência da política de publicação. Um survey acrescentaria
o impacto percebido. Bootstrap em blocos trataria melhor incidentes relacionados no mesmo dia.

## Pergunta de conferência rápida para cada integrante

- **Matheus:** explique por que o atraso de 517 min enfraquece a medida, mas não contradiz H-R.
- **Mirelly:** explique os sete eixos e por que “baixo a moderado” não significa “sem evidência”.
- **Luisa:** explique Wilcoxon, Mann-Whitney, Holm e Cliff's δ sem usar fórmula.
