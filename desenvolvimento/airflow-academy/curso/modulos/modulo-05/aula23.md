<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula23">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 5 • AULA 23</div>
  <h2>Callbacks, alertas e notificações no Apache Airflow 3.x</h2>
  <p>Projete alertas acionáveis para falhas, retries e conclusão de workflows. Entenda o ciclo de vida dos callbacks, implemente notificadores reutilizáveis e evite que a própria camada de notificação agrave um incidente.</p>
  <div class="lesson-meta"><span>90–120 minutos</span><span>Nível: produção</span><span>Airflow 3.4.1</span><span>Teoria + laboratório</span></div>
 </div>
 <div class="panel">
  <h3>Objetivos de aprendizagem</h3>
  <ul>
   <li>Distinguir callbacks de DAG e de task e selecionar o evento adequado.</li>
   <li>Interpretar o contexto entregue ao callback sem depender de campos frágeis.</li>
   <li>Construir alertas úteis com identificadores, links e informações operacionais.</li>
   <li>Implementar um Notifier customizado usando a API do Airflow 3.</li>
   <li>Separar falha do pipeline de falha no canal de notificação.</li>
   <li>Testar callbacks, controlar duplicidade e proteger credenciais e dados sensíveis.</li>
  </ul>
 </div>
 <div class="lesson-section">
  <h3>1. Callback não é uma task de notificação</h3>
  <p>Um callback é uma função ou objeto chamado pelo Airflow quando ocorre uma transição de estado prevista. Ele recebe um dicionário de contexto com informações da execução. Uma task de notificação, por outro lado, é uma unidade explícita do grafo: pode ter dependências, retries, logs próprios e regras de trigger.</p>
  <div class="table-wrap"><table><thead><tr><th>Abordagem</th><th>Quando usar</th><th>Limite importante</th></tr></thead><tbody>
   <tr><td>Callback de task</td><td>Reagir à execução, falha, retry, sucesso ou skip de uma task específica.</td><td>Não cria uma nova task nem uma dependência no grafo.</td></tr>
   <tr><td>Callback de DAG</td><td>Comunicar o estado final de uma DAG Run.</td><td>O contexto representa uma visão parcial da execução, não um inventário completo de todas as tasks.</td></tr>
   <tr><td>Task de notificação</td><td>Notificação faz parte do fluxo e precisa de dependências, retries e observabilidade próprios.</td><td>Uma falha anterior pode impedir sua execução, dependendo das dependências e do trigger rule.</td></tr>
   <tr><td>Listener</td><td>Observabilidade ou integração transversal para eventos do ambiente.</td><td>É recurso avançado, global e pode afetar componentes do Airflow.</td></tr>
  </tbody></table></div>
  <p>Use callback para reagir a um evento de estado. Use uma task quando a notificação for parte explícita do processo de negócio. Para observar eventos de forma transversal, avalie listeners com cautela.</p>
 </div>
 <div class="lesson-section">
  <h3>2. Eventos disponíveis no Airflow 3.4.1</h3>
  <div class="table-wrap"><table><thead><tr><th>Callback</th><th>Escopo</th><th>Momento</th></tr></thead><tbody>
   <tr><td><code>on_execute_callback</code></td><td>Task</td><td>Imediatamente antes da execução da task.</td></tr>
   <tr><td><code>on_success_callback</code></td><td>DAG ou task</td><td>Quando DAG Run ou task conclui com sucesso.</td></tr>
   <tr><td><code>on_failure_callback</code></td><td>DAG ou task</td><td>Quando DAG Run ou task conclui em falha.</td></tr>
   <tr><td><code>on_retry_callback</code></td><td>Task</td><td>Quando a task fica aguardando uma nova tentativa.</td></tr>
   <tr><td><code>on_skipped_callback</code></td><td>Task</td><td>Quando a task em execução levanta <code>AirflowSkipException</code>.</td></tr>
  </tbody></table></div>
  <div class="callout"><b>Nuance importante:</b> <code>on_skipped_callback</code> não é chamado quando a task nem chega a ser executada por causa de branching ou de um trigger rule que a deixa como skipped. Ele se aplica ao skip produzido durante a execução, por exemplo com <code>AirflowSkipException</code>.</div>
  <p>Callbacks podem ser definidos na DAG, em <code>default_args</code> para as tasks ou individualmente na task. A API também aceita uma lista de callbacks para um mesmo evento.</p>
 </div>
 <div class="lesson-section">
  <h3>3. O contexto: construa mensagens com informação suficiente</h3>
  <p>O callback recebe <code>context</code>. Entre os elementos úteis estão <code>dag</code>, <code>task</code>, <code>task_instance</code>, <code>dag_run</code>, <code>run_id</code>, <code>logical_date</code> e os limites do intervalo de dados. O conteúdo exato depende do evento e do escopo.</p>
  <p>Uma mensagem de incidente deve permitir responder rapidamente:</p>
  <ul>
   <li>Qual DAG e qual task foram afetadas?</li>
   <li>Qual DAG Run e intervalo de dados estão envolvidos?</li>
   <li>O evento foi falha definitiva ou retry?</li>
   <li>Onde abrir a execução para investigar?</li>
   <li>Qual sistema ou time deve receber o alerta?</li>
  </ul>
  <p>Não inclua tokens, senhas, payloads pessoais ou stack traces completos em canais amplos. Prefira um resumo seguro e um link autenticado para a interface de operação.</p>
  <pre><code>def task_failure_summary(context):
    ti = context.get("task_instance")
    dag_run = context.get("dag_run")

    dag_id = getattr(ti, "dag_id", "unknown")
    task_id = getattr(ti, "task_id", "unknown")
    run_id = context.get("run_id", "unknown")
    try_number = getattr(ti, "try_number", "unknown")

    message = (
        f"Airflow task failure | dag={dag_id} | task={task_id} "
        f"| run_id={run_id} | try={try_number}"
    )
    # Envie message a um serviço de notificação resiliente.
    # Não registre credenciais nem dados sensíveis do contexto.
</code></pre>
  <p>Evite assumir que o <code>task_instance</code> presente em um callback de DAG representa todas as tasks. Em callbacks de DAG, ele é uma referência selecionada pelo estado da DAG Run e deve ser usado apenas como pista operacional, não como resumo completo do workflow.</p>
 </div>
 <div class="lesson-section">
  <h3>4. Onde os callbacks são executados e como depurá-los</h3>
  <p>Callbacks de estado são processados pelo componente de controle do Airflow após a conclusão da execução da task. Se o callback lançar uma exceção, isso não transforma automaticamente a task original em uma nova falha de execução. O erro do callback aparece nos logs do DAG Processor, e não necessariamente no log da task que originou o evento.</p>
  <div class="callout"><b>Armadilha operacional:</b> não procure exclusivamente no log da task quando a mensagem não chegou ao Slack, e-mail ou webhook. Verifique também os logs do DAG Processor e o serviço externo de notificação.</div>
  <p>Os callbacks são invocados quando a mudança de estado ocorre como resultado da execução pelo worker. Alterações manuais de estado feitas pela UI ou CLI não disparam os callbacks de task/DAG da mesma forma. Se seu processo precisa auditar também mudanças manuais, avalie mecanismos próprios de auditoria ou listeners.</p>
 </div>
 <div class="lesson-section">
  <h3>5. Callback de DAG e de task em uma DAG realista</h3>
  <p>O exemplo usa a API pública <code>airflow.sdk</code> do Airflow 3.4.1. A função de envio está isolada para que você conecte um cliente HTTP, Slack ou serviço interno sem acoplar a regra do callback ao provedor.</p>
  <pre><code>from datetime import datetime, timezone

from airflow.sdk import DAG
from airflow.providers.standard.operators.empty import EmptyOperator


def notify_ops(message: str) -> None:
    # Implementar integração com serviço de mensagens.
    # Usar Connection/secret backend; nunca hardcode de token.
    print(message)


def dag_failed(context):
    dag_run = context.get("dag_run")
    run_id = context.get("run_id", "unknown")
    dag_id = getattr(dag_run, "dag_id", "unknown")
    notify_ops(f"DAG FAILED | dag={dag_id} | run={run_id}")


def task_retrying(context):
    ti = context.get("task_instance")
    task_id = getattr(ti, "task_id", "unknown")
    run_id = context.get("run_id", "unknown")
    notify_ops(f"TASK RETRY | task={task_id} | run={run_id}")


def dag_succeeded(context):
    run_id = context.get("run_id", "unknown")
    notify_ops(f"DAG SUCCEEDED | run={run_id}")


with DAG(
    dag_id="aula23_callbacks_basicos",
    start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    on_failure_callback=dag_failed,
    on_success_callback=dag_succeeded,
    tags=["aula23", "callbacks", "observabilidade"],
) as dag:
    inicio = EmptyOperator(task_id="inicio")
    processamento = EmptyOperator(
        task_id="processamento",
        retries=2,
        on_retry_callback=task_retrying,
    )
    fim = EmptyOperator(task_id="fim")
    inicio >> processamento >> fim
</code></pre>
  <p>O exemplo demonstra o ponto de extensão. Para produção, substitua <code>print</code> por um cliente com timeout, autenticação via mecanismo seguro, tratamento de erro e telemetria. Não faça chamadas de rede demoradas diretamente no callback sem avaliar o impacto no DAG Processor.</p>
 </div>
 <div class="lesson-section">
  <h3>6. Notifiers: encapsulando a integração</h3>
  <p>O Airflow 3 oferece <code>BaseNotifier</code> em <code>airflow.sdk</code>. Um Notifier encapsula a entrega em um objeto que pode ser associado a callbacks. A implementação síncrona usa <code>notify(context)</code>; a implementação assíncrona usa <code>async_notify(context)</code> quando o fluxo exige suporte assíncrono.</p>
  <pre><code>from airflow.sdk import BaseNotifier


class OpsNotifier(BaseNotifier):
    template_fields = ("message",)

    def __init__(self, message: str):
        self.message = message

    def notify(self, context) -> None:
        ti = context.get("task_instance")
        run_id = context.get("run_id", "unknown")
        task_id = getattr(ti, "task_id", "DAG-level")
        rendered = (
            f"{self.message} | task={task_id} | run_id={run_id}"
        )
        # Chamar aqui o cliente do provedor escolhido.
        # Configure timeout e capture erros de entrega.
        print(rendered)
</code></pre>
  <p>Associação a uma DAG:</p>
  <pre><code>with DAG(
    dag_id="aula23_com_notifier",
    start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    on_failure_callback=OpsNotifier("Falha no pipeline"),
    on_success_callback=OpsNotifier("Pipeline concluído"),
) as dag:
    ...
</code></pre>
  <p>O Notifier deve ser importável pelo DAG Processor e suas dependências precisam estar instaladas em todos os componentes relevantes. O exemplo é uma estrutura de integração, não envia mensagens por si só: o método precisa ser conectado ao SDK do canal escolhido.</p>
 </div>
 <div class="lesson-section">
  <h3>7. Alertas por e-mail, Slack e webhook</h3>
  <p>O Airflow possui notificadores mantidos por providers. A disponibilidade e os imports dependem da versão do provider instalada junto à sua distribuição do Airflow. Antes de copiar um exemplo de Slack ou e-mail, confira a documentação da versão exata do provider e fixe as dependências no ambiente.</p>
  <div class="table-wrap"><table><thead><tr><th>Canal</th><th>Uso típico</th><th>Cuidados</th></tr></thead><tbody>
   <tr><td>E-mail</td><td>Relatórios, alertas de baixa urgência e distribuição ampla.</td><td>Evite tempestade de e-mails; use listas e regras de escalonamento.</td></tr>
   <tr><td>Slack/Chat corporativo</td><td>Incidentes operacionais e colaboração rápida.</td><td>Use canal por domínio/time e inclua link para investigação.</td></tr>
   <tr><td>Webhook / incident management</td><td>Integração com PagerDuty, Opsgenie ou plataforma interna.</td><td>Defina timeout, autenticação, deduplicação e política de retry.</td></tr>
  </tbody></table></div>
  <p>Armazene credenciais em Airflow Connections ou em um Secret Backend. Não grave tokens no código, em variáveis de DAG versionadas ou nos logs. Defina também quem é o responsável por manter o canal e a rotação de credenciais.</p>
 </div>
 <div class="lesson-section">
  <h3>8. Evite tempestade de alertas e notificações duplicadas</h3>
  <p>Uma DAG com centenas de tasks pode produzir dezenas de falhas relacionadas ao mesmo incidente. Alertar cada task em um canal de plantão pode gerar ruído e atrasar a resposta.</p>
  <ul>
   <li>Envie alerta de retry apenas quando ele indicar degradação relevante; agrupe eventos repetidos.</li>
   <li>Use callback de DAG para o estado agregado e callback de task apenas para falhas que exigem ação específica.</li>
   <li>Inclua uma chave de deduplicação, por exemplo <code>dag_id + run_id + task_id + evento</code>.</li>
   <li>Implemente rate limit e backoff no cliente externo.</li>
   <li>Não permita que a indisponibilidade do Slack ou webhook derrube o processamento de dados.</li>
   <li>Crie monitoramento separado para falhas de entrega das notificações.</li>
  </ul>
  <div class="callout"><b>Princípio:</b> a notificação é um efeito colateral operacional. Ela precisa ser observável e resiliente, mas não deve substituir o estado verdadeiro da DAG nem mascarar a causa original da falha.</div>
 </div>
 <div class="lesson-section">
  <h3>9. Laboratório — alertas de falha e retry</h3>
  <p>Crie uma DAG chamada <code>aula23_laboratorio_alertas</code> com três tasks: início, processamento e finalização. Configure um callback de retry na task de processamento e um callback de falha na DAG. Comece com <code>print</code> para validar o contexto; depois conecte um canal de teste.</p>
  <ol>
   <li>Implemente funções que recebam somente <code>context</code>.</li>
   <li>Registre <code>dag_id</code>, <code>task_id</code>, <code>run_id</code> e tipo de evento, sem dados sensíveis.</li>
   <li>Configure a task de processamento com uma falha controlada na primeira tentativa e sucesso na segunda.</li>
   <li>Execute a DAG e confirme o evento de retry e o sucesso final.</li>
   <li>Altere o teste para falhar em todas as tentativas e confirme o callback de falha da DAG.</li>
   <li>Simule uma indisponibilidade do endpoint de notificação e verifique os logs do DAG Processor.</li>
   <li>Repita a execução e avalie se sua política de deduplicação evita mensagens redundantes.</li>
  </ol>
  <p><b>Critério de aceite:</b> o alerta deve identificar a execução correta; o evento de retry não deve ser confundido com falha definitiva; e uma falha no canal não pode apagar ou substituir a evidência da falha do pipeline.</p>
 </div>
 <div class="lesson-section">
  <h3>10. Runbook de produção</h3>
  <ol>
   <li>Defina a severidade: informativo, warning ou incidente.</li>
   <li>Escolha o escopo: task, DAG ou evento global.</li>
   <li>Inclua identificadores estáveis e link de investigação.</li>
   <li>Confirme em qual componente o callback será executado e onde seus erros aparecem.</li>
   <li>Valide autenticação, timeout, rate limit e deduplicação do destino.</li>
   <li>Teste sucesso, falha, retry, skip executado e mudança manual de estado.</li>
   <li>Monitore a entrega dos alertas separadamente da saúde do pipeline.</li>
   <li>Documente responsável, escalonamento e procedimento quando o canal estiver indisponível.</li>
  </ol>
 </div>
 <div class="lesson-section">
  <h3>11. Exercícios de fixação</h3>
  <ol>
   <li>Qual a diferença operacional entre <code>on_retry_callback</code> e <code>on_failure_callback</code>?</li>
   <li>Por que um erro ocorrido dentro de um callback pode não aparecer no log da task que falhou?</li>
   <li>Quando é melhor criar uma task de notificação em vez de usar callback?</li>
   <li>Por que o contexto de um callback de DAG não deve ser tratado como inventário completo de tasks?</li>
   <li>Como impedir que uma indisponibilidade do serviço de mensagens gere uma tempestade de retries ou esconda o erro original?</li>
  </ol>
  <details><summary><b>Ver respostas esperadas</b></summary>
   <ol>
    <li>Retry sinaliza que uma nova tentativa será realizada; failure representa falha terminal da task ou DAG, conforme o callback.</li>
    <li>Callbacks são executados pelo componente de controle após a conclusão da task; erros do callback aparecem nos logs do DAG Processor.</li>
    <li>Quando a notificação faz parte do fluxo de negócio e precisa de dependências, retries e estado próprios.</li>
    <li>O contexto do callback de DAG pode selecionar uma Task Instance representativa, que reflete apenas parte do estado.</li>
    <li>Separar entrega do pipeline, aplicar timeout, deduplicação e rate limit, registrar falhas de entrega e não propagar a exceção do canal como falha do processamento sem uma decisão explícita.</li>
   </ol>
  </details>
 </div>
 <div class="lesson-section">
  <h3>12. Quiz</h3>
  <div class="quiz-question"><p><b>1. Em que log você deve procurar inicialmente uma exceção lançada dentro de um callback?</b></p>
   <label><input type="radio" name="a23q1" value="a"> No log da task original, exclusivamente.</label><br>
   <label><input type="radio" name="a23q1" value="b"> Nos logs do DAG Processor.</label><br>
   <label><input type="radio" name="a23q1" value="c"> No log do banco de dados do destino.</label><br>
   <button type="button" onclick="checkA23('a23q1','b','a23r1')">Verificar</button><p id="a23r1" class="quiz-result" aria-live="polite"></p>
  </div>
  <div class="quiz-question"><p><b>2. Qual afirmação sobre <code>on_skipped_callback</code> está correta?</b></p>
   <label><input type="radio" name="a23q2" value="a"> É chamado sempre que uma task aparece como skipped.</label><br>
   <label><input type="radio" name="a23q2" value="b"> É chamado quando a task em execução levanta <code>AirflowSkipException</code>; não quando ela nem é executada por branching.</label><br>
   <label><input type="radio" name="a23q2" value="c"> É um callback exclusivo de DAG.</label><br>
   <button type="button" onclick="checkA23('a23q2','b','a23r2')">Verificar</button><p id="a23r2" class="quiz-result" aria-live="polite"></p>
  </div>
 </div>
 <div class="lesson-section">
  <h3>Referências oficiais</h3>
  <ul>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/logging-monitoring/callbacks.html" target="_blank" rel="noopener">Callbacks — Apache Airflow 3.4.1</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/howto/notifications.html" target="_blank" rel="noopener">Creating a Notifier — Apache Airflow 3.4.1</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/listeners.html" target="_blank" rel="noopener">Listeners — Apache Airflow 3.4.1</a></li>
   <li><a href="https://airflow.apache.org/docs/task-sdk/stable/api.html" target="_blank" rel="noopener">Airflow SDK API Reference</a></li>
  </ul>
  <p class="muted">Validação desta entrega: estrutura HTML, IDs, JavaScript e sintaxe dos exemplos Python foram verificados. Os exemplos de integração usam funções demonstrativas e não enviam mensagens reais. A DAG e o Notifier precisam ser testados em ambiente Airflow com os providers, Connections e serviços externos configurados.</p>
 </div>
</section>
