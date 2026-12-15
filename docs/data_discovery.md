# Data Discovery

## 1. Objetivo

Realizar a análise exploratória da base de custos e consumo
multicloud disponibilizada pela FinOps Foundation, identificando
sua estrutura, cobertura temporal, representatividade e
limitações analíticas antes da implementação do Data Lake na AWS.

## 2. Fonte dos dados

- Fonte: FinOps Foundation
- Especificação de referência: FOCUS 1.0
- Arquivo: focus_data_table.csv.gz
- Formato: CSV compactado com GZIP
- Tamanho compactado: aproximadamente 474 MiB
- Total de colunas: 44
- Data da análise: 14/12/2026

Repositório oficial:
https://github.com/FinOps-Open-Cost-and-Usage-Spec/FOCUS-Sample-Data

## 3. Metodologia

A análise foi realizada localmente utilizando Python 3.13.5
em ambiente Linux (WSL), com bibliotecas nativas:

- gzip
- csv
- collections
- argparse
- pathlib
- time

Foi utilizada leitura sequencial dos registros (streaming),
evitando o carregamento integral do dataset em memória
e a necessidade de descompactação em disco.

Nenhum serviço de processamento em nuvem foi utilizado
durante esta etapa.

## 4. Resultados

- Total de registros: 5.488.359
- Registros com quantidade incorreta de campos: 0
- Provedores identificados: 4
- Tempo da execução registrada: 45,08 segundos

### Distribuição por provedor

| Provedor | Registros | Representatividade |
|---|---:|---:|
| AWS | 5.181.336 | 94,4059% |
| Microsoft | 270.492 | 4,9285% |
| Oracle | 36.416 | 0,6635% |
| Google Cloud | 115 | 0,0021% |

### Cobertura temporal

| Provedor | Períodos identificados |
|---|---|
| AWS | Setembro de 2024 |
| Microsoft | Setembro de 2024 |
| Oracle | Setembro e outubro de 2024 |
| Google Cloud | Março de 2024 |

## 5. Achados preliminares

| ID | Achado | Impacto potencial |
|---|---|---|
| DQ-001 | 227 registros Oracle sem moeda | Consolidação financeira |
| DQ-002 | Categoria usage em minúsculo no Google Cloud | Padronização |
| DQ-003 | Períodos de faturamento distintos | Comparabilidade temporal |
| DQ-004 | Distribuição desbalanceada entre provedores | Representatividade |
| DQ-005 | 12.740 registros Oracle classificados como Adjustment | Conformidade e reconciliação |

## 6. Limitações analíticas

- A quantidade de registros não representa participação financeira.
- Os provedores possuem períodos de faturamento distintos.
- A base apresenta histórico insuficiente para forecasting robusto.
- A ausência de inconsistências na quantidade de campos não
  comprova conformidade integral com a especificação FOCUS.
- Os achados preliminares exigem investigação antes de qualquer
  transformação dos dados.

## 7. Decisões arquiteturais preliminares

- Preservar o arquivo original na camada Bronze.
- Avaliar a utilização de Parquet na camada Silver.
- Implementar controles de qualidade antes da camada Gold.
- Preservar a rastreabilidade das transformações.
- Evitar provisionamento prematuro de recursos em nuvem.

## 8. Evidências e reprodutibilidade

Scripts utilizados:

- scripts/schema_discovery.py
- scripts/data_profiling.py

Evidência da execução:

- docs/evidence/data_profiling.txt

Os resultados desta etapa serão utilizados como insumo
para o Data Quality Assessment e a definição dos requisitos
analíticos do projeto.
