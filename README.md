# Multicloud FinOps Analytics on AWS

![Status](https://img.shields.io/badge/Status-In%20Development-yellow)
![AWS](https://img.shields.io/badge/Cloud-AWS-FF9900)
![Python](https://img.shields.io/badge/Python-3.13-3776AB)
![FOCUS](https://img.shields.io/badge/FOCUS-1.0-blue)
![FinOps](https://img.shields.io/badge/FinOps-Multicloud-purple)

## Sobre o projeto

Solução analítica de FinOps Multicloud na AWS, utilizando
dados de custos e consumo disponibilizados pela FinOps
Foundation no padrão FOCUS 1.0.

O projeto propõe uma arquitetura de dados orientada à
governança financeira, qualidade, rastreabilidade,
interoperabilidade e otimização de custos em nuvem.

## Objetivos

- Consolidar dados financeiros de diferentes provedores.
- Investigar inconsistências e limitações dos dados.
- Implementar controles de qualidade e governança.
- Construir uma arquitetura Medallion na AWS.
- Desenvolver indicadores financeiros acionáveis.
- Garantir a reprodutibilidade das análises.
- Aplicar práticas FinOps à própria infraestrutura.

## Dataset

| Indicador | Resultado |
|---|---:|
| Total de registros | 5.488.359 |
| Colunas | 44 |
| Provedores | 4 |
| Tamanho compactado | 474 MiB |
| Inconsistências na quantidade de campos | 0 |
| Tempo de profiling local | 45,08 segundos |

### Provedores identificados

- Amazon Web Services (AWS)
- Microsoft Azure
- Oracle Cloud
- Google Cloud

Fonte:
[FinOps Foundation - FOCUS Sample Data](https://github.com/FinOps-Open-Cost-and-Usage-Spec/FOCUS-Sample-Data)

## Stack tecnológica

### Implementada

- Python 3.13
- Linux / WSL
- Git e GitHub
- AWS Budgets

### Planejada

- Amazon S3
- Amazon Athena
- AWS Glue Data Catalog
- Amazon QuickSight
- Terraform
- Apache Parquet
- SQL

## Arquitetura proposta

- Bronze: preservação dos dados originais.
- Silver: tratamento, padronização e qualidade.
- Gold: indicadores e regras de negócio.

A arquitetura será validada após a conclusão
do Data Quality Assessment.

## Governança financeira

O projeto adota práticas de controle de custos
desde sua concepção:

- Validação da elegibilidade de créditos AWS.
- Orçamento mensal de referência de USD 20.
- Monitoramento de custos antes dos créditos.
- Alertas de consumo real e previsto.
- Processamento local durante o Data Discovery.
- Provisionamento orientado por requisitos.

## Reprodutibilidade

Requisitos:

- Python 3
- Dataset FOCUS em formato CSV.GZ

Schema Discovery:

    python3 scripts/schema_discovery.py /path/to/dataset.csv.gz

Data Profiling:

    python3 scripts/data_profiling.py /path/to/dataset.csv.gz

Os scripts utilizam bibliotecas nativas do Python.

## Documentação

- [Data Discovery](docs/data_discovery.md)
- [Evidência do Data Profiling](docs/evidence/data_profiling.txt)

## Roadmap

- [x] Planejamento e governança financeira
- [x] Identificação da fonte de dados
- [x] Schema Discovery
- [x] Data Profiling
- [x] Documentação inicial
- [ ] Data Quality Assessment
- [ ] Dicionário de dados
- [ ] Requisitos de negócio
- [ ] Definição dos KPIs
- [ ] Arquitetura definitiva
- [ ] Infraestrutura como código
- [ ] Implementação da camada Bronze
- [ ] Implementação da camada Silver
- [ ] Implementação da camada Gold
- [ ] Dashboard Multicloud
- [ ] Validação financeira
- [ ] Documentação final

## Referências

- https://focus.finops.org/
- https://www.finops.org/framework/
- https://docs.aws.amazon.com/

## Autora

Jessica Aparecida Bueno

Cloud Computing | FinOps | Multicloud

Projeto independente de desenvolvimento técnico
e aplicação prática de FinOps.
