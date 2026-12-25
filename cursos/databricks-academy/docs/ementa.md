# Databricks Academy — Ementa oficial

**Formação:** Engenharia de Dados com Databricks  
**Instituição:** Liga do Kódigo Academy  
**Nível:** Básico ao avançado  
**Abrangência de nuvem:** Multicloud — AWS, Microsoft Azure e Google Cloud Platform (GCP)  
**Idioma:** Português  
**Formato:** Curso com aulas, laboratórios, exercícios, avaliações e projeto integrador.

## Objetivo

Capacitar o aluno a projetar, desenvolver, otimizar, implantar e operar soluções de Engenharia de Dados com Databricks, Apache Spark, Delta Lake e arquitetura Lakehouse em ambientes AWS, Azure e GCP.

A formação não será vinculada a um único provedor. Os fundamentos da plataforma Databricks e do processamento de dados serão ensinados de forma independente de nuvem. Em seguida, os conceitos serão aplicados e comparados nos três provedores, destacando serviços de armazenamento, identidade, rede, ingestão, integração, observabilidade e custos.

## Princípio pedagógico: core comum + implementação multicloud

O curso será organizado em duas perspectivas complementares:

1. **Core Databricks:** conceitos e recursos compartilhados da plataforma, Apache Spark, PySpark, SQL, Delta Lake, Lakeflow, Unity Catalog, arquitetura Lakehouse, qualidade, performance e operação.
2. **Camada cloud específica:** como cada implantação se integra aos serviços nativos do provedor, quais são as diferenças operacionais e quais decisões arquiteturais devem ser consideradas.

O aluno não deverá apenas decorar equivalências de serviços. Deverá compreender os limites de cada integração, os requisitos de rede e identidade, as diferenças de disponibilidade por região e edição, e os impactos financeiros e operacionais.

## Competências

- Compreender arquitetura distribuída e execução interna do Apache Spark.
- Desenvolver transformações com Python, SQL e PySpark.
- Projetar Lakehouses com Delta Lake e arquitetura Medallion.
- Implementar ingestão batch, incremental e streaming.
- Construir pipelines com Lakeflow e orquestrar workloads com Lakeflow Jobs.
- Implementar governança com Unity Catalog.
- Integrar Databricks aos serviços de armazenamento, identidade, rede, mensageria e analytics de AWS, Azure e GCP.
- Comparar arquiteturas com Amazon S3, Azure Data Lake Storage Gen2 e Google Cloud Storage.
- Compreender os modelos de identidade e autorização de AWS IAM, Microsoft Entra ID e Google Cloud IAM.
- Avaliar integrações com serviços nativos como AWS Glue Catalog, Amazon SQS/SNS/Kinesis, Azure Event Hubs e Google Pub/Sub, respeitando as capacidades e os requisitos de cada integração.
- Otimizar performance, confiabilidade e custos em diferentes provedores.
- Aplicar práticas de Git, testes, CI/CD e observabilidade em ambientes multicloud.
- Preparar-se para as certificações Databricks Certified Data Engineer Associate e Professional.

## Estrutura curricular

| Módulo | Tema |
|---|---|
| 00 | Introdução à Databricks Academy e à formação multicloud |
| 01 | Ecossistema e arquitetura Databricks |
| 02 | Apache Spark: arquitetura e funcionamento interno |
| 03 | Apache Spark: desenvolvimento avançado com PySpark |
| 04 | Spark SQL e processamento analítico |
| 05 | Delta Lake e armazenamento |
| 06 | Arquitetura Lakehouse e Medallion |
| 07 | Integração multicloud: AWS, Azure e GCP |
| 08 | Ingestão e aquisição de dados |
| 09 | Transformações e pipelines declarativos |
| 10 | Structured Streaming e processamento em tempo real |
| 11 | Orquestração com Lakeflow Jobs |
| 12 | Unity Catalog e governança |
| 13 | Databricks SQL e consumo analítico |
| 14 | Performance e otimização avançada |
| 15 | Segurança, administração e FinOps multicloud |
| 16 | DevOps, Git e CI/CD |
| 17 | Observabilidade, qualidade e confiabilidade |
| 18 | Arquiteturas corporativas, híbridas e multicloud |
| 19 | Projeto final e preparação para certificações |

## Conteúdo multicloud esperado

### AWS

- Fundamentos de implantação e arquitetura Databricks na AWS.
- Integração com Amazon S3 e padrões de armazenamento.
- Identidade e acesso com AWS IAM e mecanismos suportados pela plataforma.
- Visão geral de rede, conectividade privada e segurança.
- Integrações selecionadas com serviços AWS, como Glue Catalog, SQS, SNS e Kinesis, quando aplicáveis.
- Observabilidade, custos e operação no ecossistema AWS.

### Microsoft Azure

- Fundamentos de Azure Databricks e arquitetura da implantação.
- Integração com Azure Data Lake Storage Gen2.
- Identidade com Microsoft Entra ID, managed identities e mecanismos de autorização suportados.
- Visão geral de rede, conectividade privada e segurança.
- Integrações selecionadas com Event Hubs, Key Vault e serviços de dados Azure, quando aplicáveis.
- Monitoramento, custos e operação no ecossistema Azure.

### Google Cloud Platform

- Fundamentos de Databricks na GCP e arquitetura da implantação.
- Integração com Google Cloud Storage.
- Identidade e acesso com Google Cloud IAM e service accounts.
- Visão geral de rede, conectividade privada e segurança.
- Integrações selecionadas com Pub/Sub, BigQuery e demais serviços de dados GCP, quando aplicáveis.
- Monitoramento, custos e operação no ecossistema Google Cloud.

A lista de serviços é um mapa didático, não uma afirmação de que todos os serviços possuem integração nativa idêntica ou disponibilidade uniforme. Cada laboratório deverá validar e documentar os recursos suportados na nuvem, região, edição e versão utilizadas.

## Projeto integrador

Construção de um Enterprise Lakehouse para uma empresa fictícia de varejo, com ingestão de múltiplas fontes, camadas Bronze/Silver/Gold, Delta Lake, Unity Catalog, pipelines, orquestração, qualidade, CI/CD, observabilidade e consumo analítico.

O projeto terá:

- Uma implementação prática principal em um provedor escolhido para o laboratório, com orientação para manter os componentes de negócio e transformação independentes da nuvem sempre que possível.
- Um blueprint de arquitetura para reproduzir a solução nos outros dois provedores.
- Comparação documentada de armazenamento, identidade, rede, ingestão, integração, observabilidade e custos.
- Discussão de portabilidade, dependências específicas do provedor e estratégias para reduzir acoplamento.

Os laboratórios pagos nos três provedores não serão pré-requisito obrigatório para concluir o curso. Quando houver custos, serão oferecidas alternativas conceituais, demonstrações ou caminhos de execução limitados.

## Metodologia

Cada aula deverá conter objetivos, fundamentação teórica, arquitetura e funcionamento, demonstrações com código, análise técnica, boas práticas, laboratório, desafios, questionário e referências.

Quando o tema envolver nuvem, a aula deverá separar claramente:
- o que é recurso nativo do Databricks;
- o que é recurso do provedor cloud;
- o que é integração ou configuração específica;
- o que varia entre AWS, Azure e GCP;
- pré-requisitos, limitações regionais e custos.

## Ambientes, custos e compatibilidade

A formação utilizará a Databricks Free Edition nos exercícios compatíveis. Ela não substitui workspaces corporativos e não garante acesso a todas as integrações, redes privadas, recursos de governança ou serviços de cloud necessários aos laboratórios multicloud.

Cada laboratório deverá identificar o provedor e a edição exigidos, permissões, regiões validadas, recursos que podem gerar custos, procedimento de limpeza e limitações conhecidas. Nenhum aluno deverá ser obrigado a manter contas pagas nos três provedores para acompanhar a trilha principal.

## Atualização tecnológica

A formação prioriza conceitos e recursos atuais. Nomes antigos e tecnologias legadas serão apresentados quando necessários para interpretar materiais existentes. Versões, disponibilidade e limitações serão registradas por laboratório, evitando prometer compatibilidade universal entre edições, provedores, regiões e workspaces.

## Certificações

A trilha contempla os objetivos oficiais vigentes das certificações Databricks Certified Data Engineer Associate e Databricks Certified Data Engineer Professional. Os guias oficiais dos exames prevalecem sobre qualquer resumo didático deste curso.
