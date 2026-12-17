<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula24">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 5 • AULA 24</div>
  <h2>Métricas, monitoramento e observabilidade no Apache Airflow 3.x</h2>
  <p>Transforme sinais operacionais em decisões: acompanhe saúde dos componentes, filas, duração, falhas, atrasos e capacidade. Integre métricas do Airflow a uma plataforma de observabilidade e construa alertas que indiquem impacto, não apenas atividade.</p>
  <div class="lesson-meta"><span>90–120 minutos</span><span>Nível: produção</span><span>Airflow 3.4.1</span><span>Teoria + laboratório</span></div>
 </div>
 <div class="panel">
  <h3>Objetivos de aprendizagem</h3>
  <ul>
   <li>Diferenciar métricas, logs, traces, eventos e checks de saúde.</li>
   <li>Entender quais sinais acompanhar em Scheduler, DAG Processor, API Server, Executor, Workers e Triggerer.</li>
   <li>Configurar a emissão de métricas via StatsD ou OpenTelemetry.</li>
   <li>Selecionar indicadores úteis para DAGs, tasks, filas, pools e capacidade.</li>
   <li>Construir SLIs, SLOs e alertas orientados ao impacto do negócio.</li>
   <li>Evitar cardinalidade excessiva, alertas ruidosos e painéis sem ação operacional.</li>
   <li>Relacionar Airflow, Google Cloud Monitoring, Prometheus e Grafana.</li>
  </ul>
 </div>
 <div class="lesson-section">
  <h3>1. Observabilidade: não é apenas olhar o dashboard</h3>
  <p>Monitoramento verifica sinais conhecidos e condições esperadas. Observabilidade é a capacidade de investigar estados internos a partir dos sinais que o sistema produz. Em produção, os sinais se complementam:</p>
  <div class="table-wrap"><table><thead><tr><th>Sinal</th><th>Responde principalmente</th><th>Exemplo no Airflow</th></tr></thead><tbody>
   <tr><td>Métricas</td><td>Quanto? Com que frequência? Está piorando?</td><td>Tasks em execução, duração, retries, tamanho de filas e heartbeat.</td></tr>
   <tr><td>Logs</td><td>O que aconteceu e qual mensagem foi registrada?</td><td>Traceback de uma task, erro de conexão ou falha de parsing de DAG.</td></tr>
   <tr><td>Traces</td><td>Por quais componentes e dependências uma operação passou?</td><td>Latência distribuída entre API, serviço externo e banco.</td></tr>
   <tr><td>Eventos</td><td>Qual mudança relevante ocorreu?</td><td>Task falhou, DAG Run atrasou ou deployment foi realizado.</td></tr>
   <tr><td>Health checks</td><td>O componente responde e está operacional?</td><td>Endpoint de saúde do ambiente ou heartbeat do Scheduler.</td></tr>
  </tbody></table></div>
  <div class="keybox"><b>Regra prática</b><p>Métrica aponta onde investigar; log explica o que ocorreu; trace ajuda a localizar latência entre serviços; evento registra uma transição; health check informa disponibilidade, mas não garante que os pipelines estejam entregando dados corretos.</p></div>
 </div>
 <div class="lesson-section">
  <h3>2. O que observar em cada componente</h3>
  <div class="table-wrap"><table><thead><tr><th>Componente</th><th>Sinais importantes</th><th>Sintoma de degradação</th></tr></thead><tbody>
   <tr><td>Scheduler</td><td>Heartbeat, tempo de ciclo, DAG Runs agendadas, filas e atraso de agendamento.</td><td>Tasks elegíveis permanecem sem ser enviadas para execução.</td></tr>
   <tr><td>DAG Processor</td><td>Tempo de parsing, erros de importação, quantidade de arquivos processados.</td><td>DAGs não aparecem, ficam desatualizadas ou demoram a refletir alterações.</td></tr>
   <tr><td>Executor / Workers</td><td>Tasks queued/running, capacidade, falhas de worker, uso de CPU e memória.</td><td>Fila cresce sem vazão proporcional ou workers reiniciam.</td></tr>
   <tr><td>Triggerer</td><td>Triggers em execução, falhas, capacidade e heartbeat.</td><td>Tasks deferrable demoram a retomar ou triggers acumulam.</td></tr>
   <tr><td>API Server</td><td>Disponibilidade, latência, taxa de erro e saturação.</td><td>UI e clientes recebem timeouts ou erros HTTP.</td></tr>
   <tr><td>Metadata DB</td><td>Conexões, latência, locks, CPU, armazenamento e crescimento.</td><td>Scheduler e API ficam lentos mesmo com workers ociosos.</td></tr>
  </tbody></table></div>
  <p>O Airflow possui métricas próprias, mas a saúde do ambiente também depende de infraestrutura, banco de metadados, broker quando aplicável, rede, storage e serviços externos. Não interprete um único heartbeat como prova de que todo o sistema está saudável.</p>
 </div>
 <div class="lesson-section">
  <h3>3. Métricas de negócio e de execução</h3>
  <p>Organize indicadores em quatro grupos. Os nomes exatos e tags disponíveis variam por versão e configuração; consulte a referência da versão implantada antes de fixar consultas e dashboards.</p>
  <ul>
   <li><b>Agendamento:</b> atraso entre o horário esperado e o início real, DAG Runs aguardando, duração do ciclo do Scheduler e tempo de parsing.</li>
   <li><b>Execução:</b> tasks queued/running/failed/success, duração por task, retries, timeouts e taxa de conclusão.</li>
   <li><b>Capacidade:</b> ocupação de pools, slots disponíveis, fila por executor, CPU, memória e conexões do metadata DB.</li>
   <li><b>Entrega de dados:</b> freshness, volume processado, partições esperadas, atraso de publicação e resultado de validações de qualidade.</li>
  </ul>
  <p>Airflow sabe orquestrar e reportar o estado das execuções. Para freshness e qualidade do dado, instrumente também a própria pipeline: por exemplo, publique o timestamp máximo de negócio, quantidade de registros, checksum e resultado das regras de validação.</p>
 </div>
 <div class="lesson-section">
  <h3>4. Exportação de métricas: StatsD e OpenTelemetry</h3>
  <p>O Airflow 3.4.1 pode enviar métricas para StatsD ou OpenTelemetry. O backend precisa estar habilitado; caso contrário, métricas podem não ser exportadas. Em uma arquitetura com Prometheus, é comum usar um StatsD Exporter para converter o protocolo StatsD em métricas coletáveis pelo Prometheus.</p>
  <h4>Opção A — StatsD</h4>
  <pre><code># Instalar a dependência no ambiente Airflow:
pip install "apache-airflow[statsd]"

# airflow.cfg
[metrics]
statsd_on = True
statsd_host = statsd-exporter
statsd_port = 8125
statsd_prefix = airflow
</code></pre>
  <p>Em Docker Compose ou Kubernetes, <code>statsd-exporter</code> deve ser um hostname alcançável a partir dos componentes Airflow que emitem métricas. A porta e o protocolo precisam corresponder à configuração do exporter. Não presuma que o exporter está incluído na instalação do Airflow.</p>
  <h4>Opção B — OpenTelemetry</h4>
  <pre><code># Instalar a dependência no ambiente Airflow:
pip install "apache-airflow[otel]"

# Exemplo conceitual de configuração de exportação:
[metrics]
otel_on = True
otel_prefix = airflow

# Configuração padrão do OpenTelemetry SDK:
OTEL_EXPORTER_OTLP_ENDPOINT=http://otel-collector:4318
OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
OTEL_SERVICE_NAME=airflow
</code></pre>
  <p>O Collector precisa aceitar o protocolo e endpoint configurados e encaminhar os dados ao backend. No Airflow 3.4.1, opções antigas específicas do Airflow para host, porta, intervalo, serviço e SSL do exporter estão depreciadas em favor das variáveis padrão do OpenTelemetry. Prefira a configuração padrão do SDK para novos ambientes.</p>
  <div class="callout"><b>Escolha de arquitetura:</b> StatsD é simples e amplamente suportado; OpenTelemetry facilita padronizar a telemetria com outros serviços. A escolha depende do stack já operado pela equipe, da capacidade do Collector e dos requisitos de correlação e retenção.</div>
 </div>
 <div class="lesson-section">
  <h3>5. Filtragem, tags e cardinalidade</h3>
  <p>Mais métricas não significam automaticamente mais observabilidade. Tags com valores quase únicos podem gerar milhares de séries temporais, elevando custo e dificultando consultas.</p>
  <ul>
   <li>Use tags estáveis, como ambiente, domínio e tipo de workload.</li>
   <li>Evite adicionar IDs de execução, timestamps, payloads ou identificadores únicos como labels globais.</li>
   <li>Use <code>metrics_allow_list</code> para permitir famílias necessárias e reduzir ruído.</li>
   <li>Use <code>metrics_block_list</code> para excluir famílias específicas quando apropriado; se allow list e block list estiverem ambas definidas, a allow list prevalece e a block list é ignorada.</li>
   <li>Na versão 3.4, <code>dag_tags_in_metrics</code> pode incluir tags de DAG nas métricas de DAG Run e Task Instance; habilite somente se controlar a cardinalidade.</li>
  </ul>
  <pre><code># Exemplo de filtro: valide as expressões para seu ambiente.
[metrics]
metrics_allow_list = scheduler,executor,dagrun,pool,triggerer
</code></pre>
  <p>As expressões são padrões de correspondência. Comece com poucas famílias, confira o que chega ao backend e amplie de forma deliberada. Uma allow list muito restritiva pode fazer métricas customizadas desaparecerem silenciosamente.</p>
 </div>
 <div class="lesson-section">
  <h3>6. Dashboards: perguntas operacionais antes dos gráficos</h3>
  <p>Um painel útil responde perguntas específicas e permite navegar do sintoma ao diagnóstico. Uma proposta inicial:</p>
  <ol>
   <li><b>Visão executiva:</b> taxa de sucesso, DAG Runs atrasadas, freshness dos produtos críticos e incidentes abertos.</li>
   <li><b>Agendamento:</b> backlog de DAG Runs, atraso de início, parsing e heartbeat do Scheduler.</li>
   <li><b>Execução:</b> tasks por estado, duração p50/p95, retries, falhas e timeouts.</li>
   <li><b>Capacidade:</b> pools saturados, filas por executor, workers ativos e recursos do metadata DB.</li>
   <li><b>Entrega:</b> última partição publicada, volume processado e resultado de data quality por domínio.</li>
  </ol>
  <p>Inclua filtros por ambiente e domínio. Faça drill-down para DAG, task, run e logs, mas evite transformar cada identificador único em uma série temporal permanente.</p>
 </div>
 <div class="lesson-section">
  <h3>7. SLIs, SLOs e alertas acionáveis</h3>
  <p>Um SLI é uma medida de serviço; um SLO é o objetivo definido para essa medida. O SLA é um compromisso externo ou formal, quando existir. Não confunda “Scheduler está ativo” com “dados foram entregues dentro da janela”.</p>
  <div class="table-wrap"><table><thead><tr><th>SLI</th><th>Exemplo de cálculo</th><th>Uso</th></tr></thead><tbody>
   <tr><td>Freshness</td><td>Agora menos o timestamp da última partição válida.</td><td>Detectar atraso de dados de negócio.</td></tr>
   <tr><td>Sucesso de execução</td><td>DAG Runs válidas concluídas / DAG Runs elegíveis no período.</td><td>Medir confiabilidade do workflow.</td></tr>
   <tr><td>Timeliness</td><td>Execuções concluídas antes do deadline / execuções elegíveis.</td><td>Medir cumprimento da janela.</td></tr>
   <tr><td>Disponibilidade do serviço</td><td>Probes bem-sucedidos / probes realizados.</td><td>Medir disponibilidade de API ou interface.</td></tr>
  </tbody></table></div>
  <p>Defina o denominador com cuidado: execuções manuais, pausas planejadas e DAGs sem agenda podem distorcer a taxa. Registre quais workloads são críticos e qual atraso é realmente relevante para o consumidor.</p>
  <h4>Exemplo de política de alertas</h4>
  <ul>
   <li><b>Warning:</b> backlog crescendo por vários ciclos, mas ainda dentro da janela de entrega.</li>
   <li><b>Critical:</b> pipeline crítico ultrapassou seu deadline ou freshness SLO.</li>
   <li><b>Capacity:</b> pool essencial saturado de forma persistente e bloqueando workloads prioritários.</li>
   <li><b>Platform:</b> Scheduler sem heartbeat ou API indisponível segundo probes independentes.</li>
  </ul>
  <p>Use janelas de avaliação, persistência mínima e agrupamento. Um alerta deve conter impacto, início, ambiente, serviço afetado, link para dashboard/run e instrução de resposta.</p>
 </div>
 <div class="lesson-section">
  <h3>8. Integração com Google Cloud</h3>
  <p>Em ambientes Google Cloud, combine os sinais do Airflow com a telemetria da infraestrutura e dos serviços de dados. O Cloud Monitoring pode receber métricas por integrações e pipelines de ingestão compatíveis; o Cloud Logging centraliza logs de componentes e workloads quando a plataforma os encaminha.</p>
  <ul>
   <li><b>Cloud Composer:</b> use as métricas e logs disponibilizados pelo ambiente gerenciado e diferencie métricas do Composer, do Airflow e dos serviços chamados pelas DAGs.</li>
   <li><b>BigQuery:</b> acompanhe duração e estado dos jobs, bytes processados, erros, slots e custo; correlacione com <code>dag_id</code>, <code>run_id</code> e identificador do job registrados pela DAG.</li>
   <li><b>Dataproc:</b> monitore criação de cluster/batch, estado do job, duração, falhas e recursos; registre o identificador do batch ou job no log e em metadados da execução.</li>
   <li><b>Cloud Storage:</b> monitore erros de acesso, latência, volume e disponibilidade dos objetos esperados.</li>
   <li><b>IAM e credenciais:</b> acompanhe erros de autorização e expiração/rotação de credenciais sem expor segredos em métricas ou logs.</li>
  </ul>
  <div class="keybox"><b>Correlação ponta a ponta</b><p>Propague identificadores de negócio e execução nos logs: ambiente, dag_id, run_id, task_id e job_id externo. Use labels de baixa cardinalidade nas métricas e deixe os IDs detalhados para logs e traces.</p></div>
 </div>
 <div class="lesson-section">
  <h3>9. Instrumentação customizada para pipelines</h3>
  <p>As métricas internas do Airflow não conhecem automaticamente a qualidade do dado. Para isso, publique indicadores do domínio em um sistema de métricas apropriado ou registre eventos estruturados. Evite depender de APIs internas não estáveis do Airflow.</p>
  <pre><code>import logging
from datetime import datetime, timezone

logger = logging.getLogger("airflow.task")


def registrar_resultado(
    dag_id: str,
    run_id: str,
    linhas: int,
    particao: str,
) -> None:
    if linhas < 0:
        raise ValueError("Quantidade de linhas inválida")

    logger.info(
        "data_pipeline_result",
        extra={
            "event": "data_pipeline_result",
            "dag_id": dag_id,
            "run_id": run_id,
            "rows_processed": linhas,
            "partition": particao,
            "observed_at": datetime.now(timezone.utc).isoformat(),
        },
    )
</code></pre>
  <p>Esse exemplo produz um registro estruturado apenas se o formatter/handler do ambiente preservar os campos extras. Para métricas de produção, use um cliente/exporter suportado e defina unidades, agregações e labels. Não envie <code>run_id</code> ou partição de alta cardinalidade como label indiscriminadamente.</p>
 </div>
 <div class="lesson-section">
  <h3>10. Laboratório — métricas e alertas de saúde</h3>
  <p>Objetivo: instrumentar um ambiente Airflow de laboratório e criar uma visão operacional que permita identificar atraso de agendamento, fila acumulada e falhas de execução.</p>
  <ol>
   <li>Escolha StatsD ou OpenTelemetry e habilite a dependência correspondente na imagem do Airflow.</li>
   <li>Suba um StatsD Exporter ou OpenTelemetry Collector e confirme conectividade a partir dos componentes que emitem métricas.</li>
   <li>Habilite a exportação na configuração e reinicie os componentes conforme a topologia do ambiente.</li>
   <li>Execute uma DAG curta com tasks de sucesso, retry, falha e espera controlada.</li>
   <li>Confirme que as métricas chegam ao backend e identifique as famílias de scheduler, executor, dagrun e pool.</li>
   <li>Monte um dashboard com backlog, tasks por estado, duração e falhas.</li>
   <li>Provoque saturação de um pool e observe o efeito na fila.</li>
   <li>Configure um alerta de teste para backlog persistente ou deadline excedido.</li>
   <li>Adicione uma métrica de freshness ou volume de dados da sua pipeline e valide seu significado.</li>
  </ol>
  <p><b>Critério de aceite:</b> demonstrar um sintoma reproduzível, localizar o componente responsável, abrir os logs correlacionados e explicar se o impacto é de plataforma, capacidade ou entrega de dados.</p>
 </div>
 <div class="lesson-section">
  <h3>11. Troubleshooting de métricas ausentes ou incorretas</h3>
  <table class="compare"><thead><tr><th>Sintoma</th><th>Verificações</th></tr></thead><tbody>
   <tr><td>Nenhuma métrica chega</td><td>Backend habilitado? Dependência instalada? DNS, porta, firewall e Collector acessíveis? Componentes reiniciados com a configuração?</td></tr>
   <tr><td>Somente algumas métricas aparecem</td><td>Revisar allow/block list, filtros do exporter, protocolo e mapeamentos de nomes.</td></tr>
   <tr><td>Tags não aparecem</td><td>Verificar formato StatsD e configuração de tags; StatsD básico não preserva tags como atributos nativos.</td></tr>
   <tr><td>Séries demais e custo alto</td><td>Inspecionar cardinalidade; remover IDs únicos e rever inclusão de tags livres de DAG.</td></tr>
   <tr><td>Dashboard contradiz a UI</td><td>Conferir agregação, janela, unidade, estados incluídos, atraso de coleta e nomes legados/novos.</td></tr>
   <tr><td>Alerta dispara sem impacto</td><td>Rever janela de avaliação, threshold, workloads excluídos e relação com o SLO de negócio.</td></tr>
  </tbody></table>
 </div>
 <div class="lesson-section">
  <h3>12. Checklist de produção</h3>
  <ul>
   <li>Há métricas de Scheduler, DAG Processor, Executor/Workers, Triggerer, API Server e metadata DB.</li>
   <li>Logs e métricas têm retenção, acesso e proteção de dados definidos.</li>
   <li>Dashboards separam saúde da plataforma e saúde da entrega de dados.</li>
   <li>SLIs e SLOs têm denominador, janela e workloads elegíveis documentados.</li>
   <li>Alertas têm severidade, responsável, instrução e link de investigação.</li>
   <li>Cardinalidade e custo do backend são revisados regularmente.</li>
   <li>Há teste periódico de alertas e do próprio caminho de telemetria.</li>
   <li>Identificadores detalhados ficam nos logs; labels de métricas são controladas.</li>
  </ul>
 </div>
 <div class="lesson-section">
  <h3>13. Exercícios de fixação</h3>
  <ol>
   <li>Explique por que um Scheduler com heartbeat saudável não garante que os dados estejam chegando no prazo.</li>
   <li>Compare StatsD e OpenTelemetry para um ambiente que já possui Collector centralizado.</li>
   <li>Por que <code>run_id</code> pode ser uma label problemática em um backend de métricas?</li>
   <li>Defina um SLI de freshness para uma tabela BigQuery consumida diariamente.</li>
   <li>Quais sinais você correlacionaria para distinguir saturação de pool de lentidão no metadata DB?</li>
  </ol>
  <details><summary><b>Ver respostas esperadas</b></summary>
   <ol>
    <li>Heartbeat indica atividade do componente, não conclusão dentro do deadline nem validade do dado publicado.</li>
    <li>StatsD é simples e pode integrar com exporter; OpenTelemetry padroniza atributos e exportação via Collector. A decisão depende da infraestrutura e operação existentes.</li>
    <li>run_id é praticamente único por execução, criando alta cardinalidade e custo de séries temporais. É mais adequado em logs/traces.</li>
    <li>Exemplo: diferença entre o horário atual e o timestamp da última partição válida, comparada ao limite acordado com consumidores.</li>
    <li>Pool slots ocupados e tasks queued, junto com métricas de conexões, locks, latência e CPU do metadata DB, além da saúde dos workers.</li>
   </ol>
  </details>
 </div>
 <div class="lesson-section">
  <h3>14. Quiz</h3>
  <div class="quiz-question"><p><b>1. Qual sinal é mais apropriado para medir se os dados de uma tabela foram publicados dentro do prazo?</b></p>
   <label><input type="radio" name="a24q1" value="a"> Heartbeat do Scheduler.</label><br>
   <label><input type="radio" name="a24q1" value="b"> SLI de freshness baseado na última partição válida.</label><br>
   <label><input type="radio" name="a24q1" value="c"> Quantidade de workers instalados.</label><br>
   <button type="button" onclick="checkA24('a24q1','b','a24r1')">Verificar</button><p id="a24r1" class="quiz-result" aria-live="polite"></p>
  </div>
  <div class="quiz-question"><p><b>2. Qual é o principal risco de usar run_id como label em todas as métricas?</b></p>
   <label><input type="radio" name="a24q2" value="a"> Reduzir a frequência de coleta.</label><br>
   <label><input type="radio" name="a24q2" value="b"> Alta cardinalidade e aumento de custo.</label><br>
   <label><input type="radio" name="a24q2" value="c"> Impedir a criação de DAGs.</label><br>
   <button type="button" onclick="checkA24('a24q2','b','a24r2')">Verificar</button><p id="a24r2" class="quiz-result" aria-live="polite"></p>
  </div>
  <div class="quiz-question"><p><b>3. Quais são os dois caminhos de exportação de métricas documentados pelo Airflow?</b></p>
   <label><input type="radio" name="a24q3" value="a"> StatsD e OpenTelemetry.</label><br>
   <label><input type="radio" name="a24q3" value="b"> XCom e Variables.</label><br>
   <label><input type="radio" name="a24q3" value="c"> GCS e BigQuery.</label><br>
   <button type="button" onclick="checkA24('a24q3','a','a24r3')">Verificar</button><p id="a24r3" class="quiz-result" aria-live="polite"></p>
  </div>
 </div>
 <div class="lesson-section">
  <h3>Referências oficiais</h3>
  <ul>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/logging-monitoring/metrics.html" target="_blank" rel="noopener">Metrics Configuration — Apache Airflow 3.4.1</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/configurations-ref.html" target="_blank" rel="noopener">Configuration Reference — Apache Airflow 3.4.1</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/logging-monitoring/logging-architecture.html" target="_blank" rel="noopener">Logging and Monitoring Architecture — Apache Airflow 3.4.1</a></li>
   <li><a href="https://opentelemetry.io/docs/specs/otel/protocol/" target="_blank" rel="noopener">OpenTelemetry Protocol Specification</a></li>
   <li><a href="https://cloud.google.com/monitoring/docs" target="_blank" rel="noopener">Google Cloud Monitoring Documentation</a></li>
  </ul>
  <p class="muted">Validação desta entrega: HTML, IDs, JavaScript e sintaxe dos exemplos Python foram verificados. A configuração de exportação é um exemplo de arquitetura; o Collector, exporter e backend precisam ser provisionados e testados no ambiente real.</p>
 </div>
</section>
