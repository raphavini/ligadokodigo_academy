# Glossário técnico

| Termo | Definição resumida |
|---|---|
| Apache Spark | Engine distribuída para processamento de dados. |
| Driver | Processo que coordena a aplicação Spark e planeja a execução. |
| Executor | Processo que executa tarefas e mantém dados em memória/disco durante a aplicação. |
| Job | Conjunto de computações disparado por uma ação Spark. |
| Stage | Fase de execução composta por tasks que podem executar sem uma nova fronteira de shuffle. |
| Task | Unidade de trabalho enviada para execução em uma partição. |
| Partition | Divisão lógica dos dados processada em paralelo. |
| Shuffle | Redistribuição de dados entre partições e executores. |
| DataFrame | Estrutura distribuída tabular com schema. |
| Delta Lake | Camada de armazenamento transacional sobre arquivos de dados, com log de transações. |
| Lakehouse | Arquitetura que combina características de data lakes e data warehouses. |
| Medallion | Padrão de organização em camadas Bronze, Silver e Gold. |
| Unity Catalog | Camada de governança e controle de dados e ativos no Databricks. |
| Auto Loader | Recurso de ingestão incremental de arquivos no Databricks. |
| Lakeflow | Família de recursos Databricks para ingestão, pipelines e orquestração. |
| GCS | Google Cloud Storage, serviço de armazenamento de objetos do Google Cloud. |
| BigQuery | Data warehouse analítico gerenciado do Google Cloud. |
