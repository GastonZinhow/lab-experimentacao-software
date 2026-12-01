# Formato do documento e da apresentação

> Formato final adotado nas issues #117 e #118, a partir da decisão registrada na issue #116.

## Documento: dashboard + relatório navegável

O documento final será entregue em dois níveis complementares:

1. **Dashboard Streamlit**, como porta de entrada para explorar método, dados, resultados, impacto e
   conclusão. Gráficos e tabelas são carregados das saídas reprodutíveis do pipeline.
2. **Relatório navegável em Markdown**, iniciado em [documento.md](documento.md), para preservar a
   argumentação, fontes, decisões e limitações que não cabem em um gráfico.

O formato aproveita o dashboard do Lab04, permite demonstrar o comando único e mantém uma versão
legível mesmo sem executar a aplicação. O relatório aponta para documentos especializados em vez
de duplicar tabelas extensas.

## Apresentação: reunião simulada com o CTO

A apresentação será uma **reunião de decisão de 10 minutos**, apoiada pelo dashboard. O CTO faz a
pergunta “qual plataforma apresenta menor risco operacional para nossa equipe?” e o grupo responde
com evidência, impacto e limites. Não haverá demonstração de coleta pela internet; a demonstração
usa resultados versionados para evitar atraso ou falha de rede.

O [roteiro](apresentacao/roteiro.md) divide a fala entre Matheus, Mirelly e Luisa, mas todos devem
conseguir explicar qualquer seção, pois o professor pode trocar o apresentador ou aprofundar uma
pergunta.

## Plano de contingência

- Se o dashboard não abrir, seguir o roteiro com as tabelas e frases do relatório.
- Se houver menos de 10 minutos, preservar resultados, impacto, ameaças e respostas finais.
- Se houver tempo extra, abrir triangulação e análises de sensibilidade no dashboard.
