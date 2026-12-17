<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula11">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 2 • AULA 11</div>
  <h2>Dependências, pools e controle de concorrência</h2>
  <p>Aprenda a controlar o paralelismo em diferentes níveis do Airflow, organizar dependências e proteger bancos, APIs e serviços cloud contra excesso de chamadas simultâneas.</p>
  <div class="lesson-meta"><span>60 minutos</span><span>Nível: intermediário</span><span>Teoria + laboratório</span><span>Airflow 3.4.1</span></div>
 </div>
 <div class="lesson-layout">
  <article class="lesson-content">
   <h3>1. Objetivos de aprendizagem</h3>
   <ul>
    <li>Desenhar dependências com operadores bitshift e compreender o paralelismo permitido pelo grafo.</li>
    <li>Diferenciar limites por DAG, por task, por scheduler e por pool.</li>
    <li>Configurar pools e pool_slots para proteger sistemas compartilhados.</li>
    <li>Usar priority_weight e weight_rule sem confundir prioridade com capacidade.</li>
    <li>Reconhecer quando queue é relevante e por que seu comportamento depende do executor.</li>
    <li>Diagnosticar tasks em estados scheduled e queued sem aumentar limites às cegas.</li>
   </ul>

   <h3>2. Dependências definem o que pode executar em paralelo</h3>
   <p>O grafo de uma DAG expressa relações de precedência. Tasks independentes podem ser elegíveis ao mesmo tempo; uma task downstream só fica elegível quando suas condições de upstream são atendidas. O Airflow não executa necessariamente todas as tasks elegíveis em paralelo: os limites de concorrência, a disponibilidade do executor, os workers e os recursos externos também influenciam a execução.</p>
   <pre class="codebox"><code>from airflow.sdk import dag, task
from datetime import datetime

@dag(
    dag_id="concorrencia_exemplo",
    schedule=None,
    start_date=datetime(2025, 1, 1),
    catchup=False,
)
def concorrencia_exemplo():

    @task
    def extrair_clientes():
        return "clientes"

    @task
    def extrair_pedidos():
        return "pedidos"

    @task
    def consolidar(clientes, pedidos):
        print(f"Consolidando {clientes} e {pedidos}")

    clientes = extrair_clientes()
    pedidos = extrair_pedidos()
    consolidar(clientes, pedidos)

concorrencia_exemplo()</code></pre>
   <p>As duas extrações não dependem uma da outra e podem executar em paralelo. A consolidação recebe os dois resultados e depende implicitamente de ambas. A concorrência real será limitada pela capacidade e pelas políticas descritas nesta aula.</p>
   <div class="keybox"><b>Regra de projeto</b><p>Não crie dependências artificiais apenas para serializar tasks quando o problema real é proteger um recurso externo. Use pools e limites de concorrência para expressar a capacidade do recurso, mantendo o grafo fiel à lógica de negócio.</p></div>

   <h3>3. Os diferentes níveis de concorrência</h3>
   <p>O controle de concorrência é distribuído. Cada configuração responde a uma pergunta diferente:</p>
   <table><thead><tr><th>Controle</th><th>Escopo</th><th>O que limita</th></tr></thead><tbody>
    <tr><td><code>parallelism</code></td><td>Configuração do Airflow / scheduler</td><td>Quantidade máxima de Task Instances em execução simultânea por scheduler, independentemente da quantidade de workers.</td></tr>
    <tr><td><code>max_active_runs</code></td><td>DAG</td><td>Quantidade de DAG Runs ativos simultaneamente para aquela DAG.</td></tr>
    <tr><td><code>max_active_tasks</code></td><td>DAG</td><td>Quantidade de tasks em execução simultânea considerando os DAG Runs daquela DAG.</td></tr>
    <tr><td><code>max_active_tis_per_dag</code></td><td>Task</td><td>Quantidade de instâncias simultâneas daquela task entre os DAG Runs da mesma DAG.</td></tr>
    <tr><td><code>pool</code> / <code>pool_slots</code></td><td>Pool compartilhado</td><td>Capacidade de um grupo de tasks que disputam um recurso, inclusive entre DAGs.</td></tr>
    <tr><td><code>queue</code></td><td>Fila do executor</td><td>Direcionamento para filas de workers em configurações como CeleryExecutor; não é um limite universal de concorrência.</td></tr>
   </tbody></table>
   <p>Os valores efetivos dependem também da configuração global, do número de schedulers e do executor. Os limites não são somados de forma simples: uma task precisa satisfazer todos os controles aplicáveis para ser executada.</p>

   <h3>4. Configurações no nível da DAG e da task</h3>
   <pre class="codebox"><code>from datetime import datetime, timedelta
from airflow.sdk import dag, task

@dag(
    dag_id="carga_controlada",
    schedule="0 * * * *",
    start_date=datetime(2025, 1, 1),
    catchup=False,
    max_active_runs=2,
    max_active_tasks=4,
)
def carga_controlada():

    @task(
        max_active_tis_per_dag=2,
        retries=2,
        retry_delay=timedelta(minutes=3),
    )
    def consultar_api():
        # A lógica real da chamada fica aqui.
        print("Consultando API com limite por task.")

    consultar_api()

carga_controlada()</code></pre>
   <ul>
    <li><code>max_active_runs=2</code> evita que muitas janelas da mesma DAG avancem ao mesmo tempo.</li>
    <li><code>max_active_tasks=4</code> limita o total de tasks simultâneas daquela DAG, considerando suas execuções ativas.</li>
    <li><code>max_active_tis_per_dag=2</code> limita instâncias simultâneas daquela task entre os DAG Runs da DAG.</li>
   </ul>
   <p>Esses limites não substituem pools. Se várias DAGs chamam a mesma API, um limite configurado em apenas uma delas não protege o serviço contra as demais.</p>

   <h3>5. Pools: limite compartilhado para um recurso</h3>
   <p>Um pool representa uma capacidade finita. É especialmente útil quando várias tasks ou DAGs acessam o mesmo banco, API, endpoint de parceiro, cluster ou serviço com limite de chamadas. Os pools são criados e dimensionados pela interface do Airflow em <b>Admin → Pools</b> ou pela CLI disponível no ambiente.</p>
   <div class="keybox"><b>Exemplo de desenho</b><p>Imagine que a API de um parceiro permite no máximo três chamadas concorrentes. Crie um pool chamado <code>api_parceiro</code> com três slots e associe a ele todas as tasks que consomem essa API, independentemente da DAG em que estejam.</p></div>
   <pre class="codebox"><code>from airflow.sdk import dag, task
from datetime import datetime

@dag(
    dag_id="consumo_api_parceiro",
    schedule=None,
    start_date=datetime(2025, 1, 1),
    catchup=False,
)
def consumo_api_parceiro():

    @task(pool="api_parceiro", pool_slots=1)
    def buscar_cliente(cliente_id: int):
        print(f"Consultando cliente {cliente_id}")

    buscar_cliente(101)
    buscar_cliente(102)
    buscar_cliente(103)
    buscar_cliente(104)

consumo_api_parceiro()</code></pre>
   <p>Com três slots disponíveis, até três tasks que consumam um slot cada poderão ocupar o pool simultaneamente. A quarta ficará aguardando disponibilidade. Quando uma task termina, seus slots são liberados.</p>

   <h3>6. pool_slots: tarefas com pesos diferentes</h3>
   <p>Nem todas as operações consomem o mesmo nível de capacidade. Uma chamada leve pode consumir um slot; uma exportação pesada pode reservar dois ou mais slots. O parâmetro <code>pool_slots</code> permite representar esse peso.</p>
   <pre class="codebox"><code>@task(pool="bigquery_concorrencia", pool_slots=1)
def consulta_leve():
    print("Consulta pequena")

@task(pool="bigquery_concorrencia", pool_slots=3)
def consulta_pesada():
    print("Consulta de alto consumo")</code></pre>
   <p>Se o pool tiver quatro slots, uma task pesada que reserve três slots deixa apenas um slot livre para tasks leves. Dimensione os slots a partir de limites reais do serviço e de medições; não use o número como uma estimativa arbitrária de CPU ou memória.</p>
   <p>Tasks adiadas (deferred) podem ser incluídas ou excluídas do cálculo de slots do pool conforme a configuração do próprio pool. Isso é relevante ao usar operadores deferrable para aguardar recursos externos.</p>

   <h3>7. Prioridade de execução</h3>
   <p><code>priority_weight</code> influencia a ordem em que tasks elegíveis são consideradas quando disputam capacidade. Valores maiores indicam maior prioridade. A regra <code>weight_rule</code> define como o peso efetivo é calculado:</p>
   <ul>
    <li><code>downstream</code>: considera o peso das tasks downstream; é o padrão e favorece etapas upstream que desbloqueiam um fluxo maior.</li>
    <li><code>upstream</code>: considera os ancestrais upstream, favorecendo etapas mais próximas da conclusão do fluxo.</li>
    <li><code>absolute</code>: usa o peso configurado sem agregar pesos de outras tasks.</li>
   </ul>
   <pre class="codebox"><code>@task(
    pool="api_parceiro",
    priority_weight=20,
    weight_rule="absolute",
)
def carga_prioritaria():
    print("Carga operacional prioritária")</code></pre>
   <p>Prioridade não cria capacidade adicional e não interrompe uma task que já está executando. Ela influencia a seleção entre tasks elegíveis que aguardam recursos.</p>

   <h3>8. Queue e executor: não confunda roteamento com limite</h3>
   <p>O argumento <code>queue</code> é relevante em ambientes com CeleryExecutor, nos quais workers podem consumir filas específicas. Por exemplo, workers especializados podem atender tarefas de processamento ou de integração. Em outros executores, a semântica de fila pode ser diferente ou não se aplicar. Uma fila não substitui pools, limites da DAG ou dimensionamento de workers.</p>
   <pre class="codebox"><code># Exemplo conceitual para ambiente CeleryExecutor
from airflow.providers.standard.operators.python import PythonOperator

processar = PythonOperator(
    task_id="processar",
    python_callable=processar_dados,
    queue="workers_integracao",
)</code></pre>
   <p>Crie filas e configure os workers correspondentes na infraestrutura. Apenas definir o nome de uma fila na DAG não garante que exista um worker consumindo essa fila.</p>

   <h3>9. Diagnóstico: por que uma task está aguardando?</h3>
   <table><thead><tr><th>Sintoma</th><th>Verificações</th><th>Ação recomendada</th></tr></thead><tbody>
    <tr><td>Task em <code>scheduled</code></td><td>Dependências, pools sem slots, limites de DAG e disponibilidade global.</td><td>Identifique qual condição de agendamento não foi satisfeita.</td></tr>
    <tr><td>Task em <code>queued</code></td><td>Executor, workers, filas e capacidade de execução.</td><td>Verifique se há worker saudável e apto a consumir o trabalho.</td></tr>
    <tr><td>Uma DAG monopoliza workers</td><td><code>max_active_tasks</code>, <code>max_active_runs</code> e distribuição de pools.</td><td>Defina limites proporcionais à criticidade e ao recurso.</td></tr>
    <tr><td>API retorna 429 ou timeout</td><td>Concorrência total entre todas as DAGs, retries e rate limit.</td><td>Pool compartilhado, backoff, timeout e respeito ao limite do provedor.</td></tr>
    <tr><td>Tasks lentas mesmo com workers livres</td><td>Dependências upstream, pool saturado e limites globais.</td><td>Analise o grafo e as restrições antes de aumentar workers.</td></tr>
   </tbody></table>
   <div class="keybox"><b>Não aumente tudo ao mesmo tempo</b><p>Aumentar <code>parallelism</code>, <code>max_active_tasks</code> e workers sem medir o gargalo pode apenas transferir a sobrecarga para o BigQuery, banco ou API. Primeiro identifique o recurso limitante e estabeleça uma capacidade segura.</p></div>

   <h3>10. Laboratório prático — limitar chamadas a uma API</h3>
   <p><b>Cenário:</b> uma ingestão consulta dados de clientes em uma API externa. O endpoint aceita no máximo duas chamadas simultâneas. Duas DAGs diferentes consomem o mesmo endpoint; portanto, o controle precisa ser compartilhado.</p>
   <ol>
    <li>No Airflow, crie o pool <code>api_clientes</code> com dois slots.</li>
    <li>Crie uma DAG com quatro tasks independentes de consulta, todas associadas ao pool.</li>
    <li>Crie uma segunda DAG de teste que também use o mesmo pool.</li>
    <li>Dispare as duas DAGs e observe o limite agregado de tasks ocupando o pool.</li>
    <li>Altere uma task para <code>pool_slots=2</code> e observe como ela reserva toda a capacidade enquanto executa.</li>
    <li>Registre os estados e horários de início/fim para comparar o comportamento.</li>
   </ol>
   <pre class="codebox"><code>from datetime import datetime
from airflow.sdk import dag, task

@dag(
    dag_id="lab_pool_api_clientes",
    schedule=None,
    start_date=datetime(2025, 1, 1),
    catchup=False,
    max_active_runs=2,
    max_active_tasks=4,
)
def lab_pool_api_clientes():

    @task(pool="api_clientes", pool_slots=1)
    def consultar(cliente_id: int):
        print(f"Consulta simulada para cliente {cliente_id}")

    for cliente_id in [101, 102, 103, 104]:
        consultar.override(task_id=f"cliente_{cliente_id}")(cliente_id)

lab_pool_api_clientes()</code></pre>
   <p><b>Critério de sucesso:</b> mesmo com duas DAGs em execução, a quantidade total de tasks que ocupam o pool não deve ultrapassar os dois slots configurados. A simulação usa prints; substitua por uma chamada controlada apenas quando tiver endpoint de teste e autorização.</p>

   <h3>11. Boas práticas para produção</h3>
   <ul>
    <li>Modele pools pelo recurso externo compartilhado, e não apenas por equipe ou DAG.</li>
    <li>Documente o motivo de cada pool, sua capacidade, responsável e serviço protegido.</li>
    <li>Considere retries e backoff: retries simultâneos podem amplificar uma indisponibilidade.</li>
    <li>Use <code>max_active_runs</code> para evitar sobreposição de janelas quando a lógica não for segura para concorrência.</li>
    <li>Não serialize todo o pipeline se apenas uma etapa precisa de limitação.</li>
    <li>Monitore utilização dos pools e taxas de erro dos sistemas externos antes de alterar capacidade.</li>
    <li>Para operações com recursos temporários, planeje setup/teardown e limpeza mesmo em cenários de falha.</li>
   </ul>

   <h3>12. Exercícios de fixação</h3>
   <ol>
    <li>Qual a diferença entre <code>max_active_runs</code> e <code>max_active_tasks</code>?</li>
    <li>Por que um pool compartilhado é mais apropriado do que um limite definido em uma única DAG quando várias DAGs acessam a mesma API?</li>
    <li>Uma task usa <code>pool_slots=2</code>. O pool tem cinco slots e duas tasks leves já ocupam um slot cada. A task pesada pode iniciar?</li>
    <li>O que <code>priority_weight</code> altera e o que ele não altera?</li>
    <li>Por que configurar <code>queue</code> não garante que uma task será executada em um worker especializado?</li>
   </ol>
   <details><summary><b>Ver gabarito comentado</b></summary>
    <ol>
     <li><code>max_active_runs</code> limita DAG Runs ativos; <code>max_active_tasks</code> limita tasks simultâneas daquela DAG, considerando seus runs.</li>
     <li>O pool é compartilhado entre as tasks que o utilizam, inclusive em DAGs diferentes, protegendo o recurso no escopo correto.</li>
     <li>Sim. Restam três slots; a task precisa de dois e pode iniciar, deixando um slot disponível.</li>
     <li>Altera a prioridade relativa de tasks elegíveis na fila de agendamento; não cria workers, não aumenta slots e não preempta execução.</li>
     <li>É necessário que a infraestrutura tenha workers configurados para consumir aquela fila. A DAG apenas declara o roteamento pretendido.</li>
    </ol>
   </details>

   <h3>13. Checklist de conclusão</h3>
   <ul class="checklist">
    <li>Consigo explicar o paralelismo implícito em um grafo de dependências.</li>
    <li>Sei distinguir os limites globais, da DAG, da task e do pool.</li>
    <li>Configurei um pool e associei tasks de mais de uma DAG.</li>
    <li>Entendo como <code>pool_slots</code> representa consumo desigual de capacidade.</li>
    <li>Sei explicar prioridade e o papel do executor/queue.</li>
    <li>Consigo investigar tasks em <code>scheduled</code> e <code>queued</code>.</li>
   </ul>

   <h3>14. Referências oficiais</h3>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/pools.html" target="_blank" rel="noopener">Pools — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/priority-weight.html" target="_blank" rel="noopener">Priority Weights — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/configurations-ref.html" target="_blank" rel="noopener">Configuration Reference — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/faq.html" target="_blank" rel="noopener">FAQ — concorrência e performance</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/dags.html" target="_blank" rel="noopener">DAGs e dependências — Airflow 3.4.1</a></li>
   </ul>
  </article>
  <aside class="lesson-aside">
   <div class="aside-card"><b>Resumo da aula</b><p>O grafo define precedência. Os limites de concorrência definem capacidade. Pools protegem recursos compartilhados. Prioridade ordena a disputa por capacidade, mas não cria capacidade.</p></div>
   <div class="aside-card"><b>Conexão com GCP</b><p>Use pools dedicados para controlar consultas e jobs concorrentes no BigQuery, chamadas a APIs, criação de batches Dataproc e operações em buckets GCS. Escolha o limite com base em quotas e capacidade do serviço.</p></div>
   <div class="aside-card"><b>Critério de conclusão</b><p>Você consegue controlar a concorrência entre múltiplas DAGs e justificar cada limite aplicado sem serializar desnecessariamente o pipeline.</p></div>
  </aside>
 </div>
</section>
