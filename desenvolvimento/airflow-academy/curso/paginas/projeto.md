<div class="head" id="projeto"><div><h2>Projeto integrador • Lakehouse no Google Cloud</h2><p>20 horas exclusivas para construir, testar e documentar uma solução completa.</p></div></div>
<section class="capstone">
 <div class="eyebrow">Desafio de conclusão</div><h3>Pipeline orientado a dados: Bronze → Silver → Gold</h3>
 <p>Construir uma plataforma que extraia dados de APIs e bancos, armazene os dados brutos, processe e modele as camadas analíticas e disponibilize os resultados para consumo em BI. Airflow coordena o trabalho; os serviços especializados transportam e processam os dados.</p>
 <div class="arch">FONTES                         ORQUESTRAÇÃO
API REST / PostgreSQL ───────► APACHE AIRFLOW
                                      │
                       coordena tasks, estados e dependências
                                      │
                                      ▼
BRONZE                     CLOUD STORAGE (GCS)
Dados brutos ◄────────────── job de extração executado fora do Airflow
                                      │
                                      ▼
SILVER                  DATAPROC SERVERLESS / BIGQUERY
Limpeza • padronização • deduplicação • qualidade
                                      │
                                      ▼
GOLD                           BIGQUERY
Fatos • dimensões • agregações • indicadores
                                      │
                                      ▼
CONSUMO                       LOOKER / BI</div>
 <p class="archnote">Princípio arquitetural: o Airflow é o maestro, não o caminhão de carga. Evite trafegar grandes volumes pelo XCom ou processar dados pesados dentro do Scheduler/Worker de orquestração.</p>
 <p><b>Entregáveis:</b> repositório Git, DAGs versionadas, diagrama de arquitetura, código de ingestão e transformação, testes, estratégia de reprocessamento, observabilidade, CI/CD e documentação operacional.</p>
</section>

<div class="panel"><h3>Implementação e arquivos de referência</h3><p>O projeto completo, com DAG, biblioteca de contratos, SQL, testes e roteiro de execução, está na aula 45.</p><a class="btn" href="aulas/aula45.html">Abrir o projeto integrador</a></div>
