# Data Quality Assessment

## 1. Objetivo

Identificar, investigar e documentar inconsistências
nos dados multicloud, estabelecendo regras de qualidade
e rastreabilidade para as camadas Silver e Gold.

## 2. Registro de achados

| ID | Achado | Status |
|---|---|---|
| DQ-001 | BillingCurrency ausente | Investigado |
| DQ-002 | ChargeCategory em minúsculo | Pendente |
| DQ-003 | Divergência temporal | Pendente |
| DQ-004 | Distribuição desbalanceada | Identificado |
| DQ-005 | Categoria Adjustment | Pendente |
| DQ-006 | Representação textual de nulos | Investigação parcial |

## 3. DQ-001 - Missing Billing Currency

### Evidências

- Provedor: Oracle
- Registros afetados: 227
- Participação na base Oracle: 0,6234%
- Categoria: Usage
- OBJECTSTORE: 182 registros
- ORACLE_STREAMING_SERVICE: 45 registros

### Impacto identificado

Todos os 227 registros apresentam:

- BilledCost igual a zero.
- EffectiveCost igual a zero.
- ListCost igual a zero.
- ConsumedQuantity igual a zero.
- PricingQuantity igual a zero.

Não foi identificado impacto monetário direto
nas três métricas de custo avaliadas.

### Classificação proposta

- Dimensão de qualidade: completude.
- Severidade financeira observada: baixa.
- Severidade de conformidade: alta.
- Causa raiz: não determinada.

### Tratamento proposto

- Preservar os registros na camada Bronze.
- Sinalizar a ausência de moeda na camada Silver.
- Não imputar moeda automaticamente.
- Excluir dos agregados monetários por moeda.
- Manter nos indicadores de qualidade.

## 4. DQ-006 - Null Representation

### Evidências

Nos 227 registros investigados:

- ContractedCost contém o texto 'NULL'.
- ContractedUnitPrice contém o texto 'NULL'.

### Impacto potencial

- Falhas na conversão de tipos numéricos.
- Erros durante consultas e agregações.
- Interpretação incorreta de valores ausentes.

### Classificação proposta

- Dimensão de qualidade: validade e consistência.
- Severidade técnica: média.
- Abrangência: parcialmente investigada.

### Tratamento proposto

- Preservar os valores originais na camada Bronze.
- Validar as regras de nulabilidade do FOCUS 1.0.
- Normalizar representações de nulos na camada Silver.
- Não substituir valores nulos por zero.

## 5. Limitações da investigação

A investigação foi realizada sobre os 227 registros
com BillingCurrency ausente.

A ocorrência de representações textuais de nulos
nos demais registros ainda não foi avaliada.

A causa raiz das inconsistências não foi determinada.

As regras de tratamento são propostas e ainda não
foram implementadas.

Nenhum dado original foi alterado.

## 6. Data Quality Engine

Foi implementado um script centralizado de auditoria,
com leitura sequencial do dataset e exportação de
evidências em JSON e TXT.

### Resultados da execução

- Registros auditados: 5.488.359
- Registros com estrutura incorreta: 0
- Provedores: 4
- Tempo de processamento: 86,45 segundos
- Intervalos temporais com início anterior ao fim:
  5.488.359 em cada tipo de período avaliado.

### Ampliação do DQ-006

Todos os 36.416 registros Oracle apresentam
representação textual de nulos nos campos
ContractedCost e ContractedUnitPrice.

A conformidade depende da avaliação das regras
de nulabilidade da especificação FOCUS 1.0.

### DQ-007 - Effective Cost Distribution

| Provedor | Registros com EffectiveCost zero |
|---|---:|
| AWS | 5.130.495 |
| Oracle | 33.995 |
| Google Cloud | 115 |
| Microsoft | 7.296 |

A concentração de valores zerados exige investigação
antes da implementação de indicadores de economia.

A quantidade de registros não representa economia
financeira nem percentual de desconto.

### DQ-008 - Tag Coverage

| Provedor | Tags presentes | Nulos textuais |
|---|---:|---:|
| AWS | 3.449.195 | 1.732.141 |
| Oracle | 36.416 | 0 |
| Google Cloud | 26 | 89 |
| Microsoft | 266.632 | 3.860 |

Total de registros com tags classificadas como
nulos textuais: 1.736.090.

A presença textual não comprova validade,
conteúdo ou conformidade das tags.

### DQ-009 - Resource Identification

| Provedor | ResourceId ausente |
|---|---:|
| AWS | 467.439 |
| Oracle | 0 |
| Google Cloud | 115 |
| Microsoft | 0 |

A ausência de identificadores pode limitar
a rastreabilidade e a análise por recurso.

A obrigatoriedade deve ser avaliada conforme
o contexto de cada cobrança.

### DQ-010 - Negative Financial Values

Foram identificados custos negativos em AWS,
Oracle e Microsoft.

Também foram identificadas quantidades negativas
nos registros Oracle e Microsoft.

Esses valores não devem ser automaticamente
considerados erros, pois podem representar
créditos, ajustes ou correções.

## 7. Oportunidades analíticas

- Cost Allocation.
- Data Quality and Governance.
- Financial Reconciliation.
- Multicloud Visibility.

## 8. Evidências automatizadas

- scripts/data_quality.py
- docs/evidence/data_quality.txt
- docs/evidence/data_quality.json

## 9. Limitações do Data Quality Engine

O script realiza verificações diagnósticas,
não uma certificação de conformidade FOCUS.

Ainda não foram avaliados:

- Reconciliação dos valores monetários.
- Validade semântica das categorias de cobrança.
- Regras completas de nulabilidade.
- Estrutura e conteúdo das tags.
- Unicidade dos registros.
- Relação entre períodos de cobrança e faturamento.
- Conformidade integral com a especificação.

Nenhuma transformação foi aplicada ao dataset.

## 10. Validação normativa - FOCUS 1.0

| Campo | Regra normativa | Resultado observado |
|---|---|---|
| BillingCurrency | Não aceita nulos | 227 registros Oracle sem moeda |
| ContractedCost | Decimal não nulo | 36.416 registros Oracle com NULL textual |
| ContractedUnitPrice | Decimal não negativo | 5.533 registros AWS negativos |
| ContractedUnitPrice | Nulabilidade condicional | Requer avaliação de ChargeClass e ChargeCategory |
| Tags | Aceita nulos | Ausência não caracteriza violação isoladamente |

### DQ-011 - Negative Contracted Unit Price

- Provedor: AWS
- Registros afetados: 5.533
- Campo: ContractedUnitPrice
- Dimensão: validade
- Classificação: não conformidade FOCUS 1.0
- Causa raiz: não determinada
- Tratamento: preservar e sinalizar

### Observação sobre o schema

O dataset apresenta 44 colunas, enquanto a
especificação FOCUS 1.0 define 43 colunas.

A coluna Id é adicional ao conjunto padronizado.
Sua finalidade e unicidade ainda serão avaliadas.

### Referências normativas

- https://focus.finops.org/docs/specification/v1-0/
- Seção 2.2 - Billed Cost
- Seção 2.5 - Billing Currency
- Seção 2.21 - Contracted Cost
- Seção 2.22 - Contracted Unit Price
- Seção 2.43 - Tags

A validação normativa é parcial.
Nenhuma correção automática foi aplicada.

## 11. Validação de categorias e preços unitários

### DQ-002 - Charge Category Case

- Provedor: Google Cloud
- Registros afetados: 115
- Valor original: usage
- Valor esperado: Usage
- Classificação: não conformidade FOCUS 1.0
- Referência: seção 2.8
- Tratamento proposto: normalização na camada Silver.

### DQ-005 - Adjustment Category

- Provedor: Oracle
- Registros avaliados: 12.740
- Valor: Adjustment
- Classificação: valor permitido pelo FOCUS 1.0
- Referência: seção 2.8
- Tratamento: preservar a categoria original.

A adequação semântica das cobranças ainda
não foi avaliada.

### DQ-012 - Negative List Unit Price

- Provedor: AWS
- Registros afetados: 12.521
- Campo: ListUnitPrice
- Dimensão: validade
- Classificação: não conformidade FOCUS 1.0
- Referência: seção 2.26
- Causa raiz: não determinada
- Tratamento proposto: preservar e sinalizar.

### Referências

- https://focus.finops.org/docs/specification/v1-0/columns/charge-category/
- https://focus.finops.org/docs/specification/v1-0/columns/list-unit-price/

Nenhuma transformação foi aplicada aos dados.
