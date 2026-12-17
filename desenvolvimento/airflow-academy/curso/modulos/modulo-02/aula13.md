<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula13">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 2 • AULA 13</div>
  <h2>Schedules, catchup, backfill e Custom Timetables</h2>
  <p>Controle quando as DAGs executam, recupere períodos ausentes, reprocese dados históricos com segurança e implemente calendários que vão além do cron.</p>
  <div class="lesson-meta"><span>100 minutos</span><span>Nível: intermediário/avançado</span><span>Teoria + laboratório</span><span>Airflow 3.4.1</span></div>
 </div>
 <div class="lesson-layout">
  <article class="lesson-content">
   <h3>1. Objetivos de aprendizagem</h3>
   <ul>
    <li>Escolher schedules cron, presets, durações e timetables.</li>
    <li>Entender catchup ao ativar, pausar ou reativar uma DAG.</li>
    <li>Diferenciar catchup automático de backfill explícito.</li>
    <li>Executar backfills com dry-run, política de reprocessamento e concorrência controlada.</li>
    <li>Planejar reprocessamento histórico idempotente.</li>
    <li>Reconhecer quando implementar uma Custom Timetable e quais contratos ela precisa atender.</li>
    <li>Relacionar agendamento temporal e Asset-aware scheduling no Airflow 3.x.</li>
   </ul>

   <h3>2. Schedules: frequência e intenção</h3>
   <p>O argumento <code>schedule</code> aceita expressão cron, preset, duração, timetable ou <code>None</code>. A escolha precisa refletir se a DAG responde a um relógio, processa janelas de dados ou depende de disparos externos.</p>
   <table><thead><tr><th>Schedule</th><th>Significado</th><th>Uso</th></tr></thead><tbody>
    <tr><td><code>"0 * * * *"</code></td><td>A cada hora no minuto zero.</td><td>Ingestão horária.</td></tr>
    <tr><td><code>"@daily"</code></td><td>Diariamente à meia-noite.</td><td>Rotina diária.</td></tr>
    <tr><td><code>"0 6 * * 1-5"</code></td><td>Às 06h em dias úteis.</td><td>Processamento em calendário comercial simples.</td></tr>
    <tr><td><code>timedelta(hours=6)</code></td><td>Cadência de seis horas.</td><td>Execução por duração.</td></tr>
    <tr><td><code>None</code></td><td>Sem agendamento temporal automático.</td><td>Disparo manual, API ou evento.</td></tr>
   </tbody></table>
   <p>Presets conhecidos incluem <code>@once</code>, <code>@continuous</code>, <code>@hourly</code>, <code>@daily</code>, <code>@weekly</code>, <code>@monthly</code>, <code>@quarterly</code> e <code>@yearly</code>.</p>
   <pre class="codebox"><code>import pendulum
from airflow.sdk import dag, task

@dag(
    dag_id="resumo_operacional",
    schedule="0 6 * * 1-5",
    start_date=pendulum.datetime(2025, 1, 1, tz="America/Sao_Paulo"),
    catchup=False,
    max_active_runs=1,
)
def resumo_operacional():
    @task
    def consolidar():
        print("Executar consolidação.")

    consolidar()

resumo_operacional()</code></pre>

   <h3>3. Trigger timetable e data-interval timetable</h3>
   <p>No Airflow 3.4.1, uma string cron simples como <code>"@daily"</code> usa por padrão <code>CronTriggerTimetable</code>, com intervalo de largura zero. Para janelas contínuas, use explicitamente <code>CronDataIntervalTimetable</code>. A diferença afeta logical date, run_id e os limites do intervalo.</p>
   <table><thead><tr><th>Família</th><th>Semântica</th><th>Quando usar</th></tr></thead><tbody>
    <tr><td><code>CronTriggerTimetable</code></td><td>Dispara em ticks cron; intervalo zero por padrão, ou intervalo fixo se configurado.</td><td>Executar em um horário de relógio.</td></tr>
    <tr><td><code>CronDataIntervalTimetable</code></td><td>Janelas contíguas entre ticks cron.</td><td>Processar períodos completos.</td></tr>
    <tr><td><code>DeltaTriggerTimetable</code></td><td>Dispara após duração; intervalo zero por padrão.</td><td>Cadência relativa.</td></tr>
    <tr><td><code>DeltaDataIntervalTimetable</code></td><td>Janelas sucessivas por duração.</td><td>Processar blocos de tempo.</td></tr>
   </tbody></table>
   <pre class="codebox"><code>import pendulum
from airflow.sdk import dag, CronDataIntervalTimetable

@dag(
    dag_id="janelas_diarias",
    schedule=CronDataIntervalTimetable("0 0 * * *", timezone="UTC"),
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
)
def janelas_diarias():
    pass

janelas_diarias()</code></pre>
   <div class="keybox"><b>Decisão de produção</b><p>Se a interpretação de <code>data_interval_start</code> e <code>data_interval_end</code> faz parte do contrato de dados, declare a timetable explicitamente. Não deixe essa decisão depender de uma configuração global implícita.</p></div>

   <h3>4. Catchup: recuperar períodos ausentes automaticamente</h3>
   <p><code>catchup</code> controla se o scheduler cria os runs temporais que faltam entre o último run automatizado e o presente, respeitando o schedule e as restrições da DAG.</p>
   <ul>
    <li><code>catchup=False</code>: não cria toda a sequência histórica perdida; seleciona o ponto/intervalo mais recente aplicável, conforme a timetable.</li>
    <li><code>catchup=True</code>: cria os runs ausentes em ordem cronológica até alcançar o presente.</li>
   </ul>
   <p>O padrão global é configurado por <code>[scheduler] catchup_by_default</code>, mas cada DAG pode declarar seu próprio valor. Catchup também é relevante quando uma DAG é pausada por algum tempo e depois reativada.</p>
   <pre class="codebox"><code>import pendulum
from airflow.sdk import dag, CronDataIntervalTimetable

@dag(
    dag_id="historico_diario",
    schedule=CronDataIntervalTimetable("0 0 * * *", timezone="UTC"),
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=True,
    max_active_runs=2,
)
def historico_diario():
    pass

historico_diario()</code></pre>
   <p>Com catchup habilitado, vários runs podem ficar pendentes. <code>max_active_runs</code> limita os runs ativos da DAG, mas não substitui pools, quotas ou uma estratégia de idempotência.</p>

   <h3>5. Catchup não é backfill</h3>
   <table><thead><tr><th>Catchup</th><th>Backfill</th></tr></thead><tbody>
    <tr><td>Comportamento automático do scheduler para períodos temporais ausentes.</td><td>Operação explícita para criar runs de um intervalo histórico escolhido.</td></tr>
    <tr><td>Segue o histórico e o schedule normal.</td><td>Permite escolher datas, política de reprocessamento e concorrência da operação.</td></tr>
    <tr><td>Útil quando cada período deve ser recuperado automaticamente.</td><td>Útil para correção pontual, recuperação controlada ou reconstrução de períodos.</td></tr>
   </tbody></table>
   <p>Backfill faz sentido para DAGs com schedule temporal. DAGs exclusivamente acionadas por Assets/eventos exigem uma estratégia que respeite a semântica do evento ou da partição; não trate eventos como se fossem automaticamente uma sequência de períodos cron.</p>

   <h3>6. Backfill no Airflow 3.4.1</h3>
   <p>Backfill cria DAG Runs para datas passadas, de acordo com a timetable da DAG. Pode ser iniciado pela interface ou pela CLI. Antes de executar, confira os runs existentes, os estados e a semântica da janela.</p>
   <pre class="codebox"><code># Simule a seleção de períodos antes de criar runs:
airflow backfill create \
  --dag-id vendas_diarias_intervalo \
  --from-date 2026-12-01 \
  --to-date 2026-12-07 \
  --dry-run

# Execute depois de revisar:
airflow backfill create \
  --dag-id vendas_diarias_intervalo \
  --from-date 2026-12-01 \
  --to-date 2026-12-07 \
  --reprocess-behavior failed \
  --max-active-runs 2</code></pre>
   <p><code>--from-date</code> e <code>--to-date</code> definem a faixa solicitada. A quantidade e os limites dos runs resultantes dependem da timetable. O dry-run mostra os períodos que seriam considerados; a criação efetiva ainda depende da política e do estado dos runs no momento da execução.</p>

   <h3>7. Políticas de reprocessamento</h3>
   <table><thead><tr><th>Valor CLI</th><th>Comportamento</th></tr></thead><tbody>
    <tr><td><code>none</code></td><td>Missing Runs: cria apenas runs ausentes; se já existe run para a logical date, não cria outro, independentemente do estado.</td></tr>
    <tr><td><code>failed</code></td><td>Missing and Errored Runs: cria ausentes e reprocessa runs existentes que falharam.</td></tr>
    <tr><td><code>completed</code></td><td>All Runs: cria ausentes e reprocessa runs existentes concluídos ou com falha.</td></tr>
   </tbody></table>
   <p>Se o run mais recente ainda estiver executando ou em fila, não é criado outro para a mesma logical date, independentemente da política. A opção <code>completed</code> pode repetir escritas; use somente quando a DAG for idempotente ou o destino aceitar substituição segura.</p>

   <h3>8. Concorrência e ordem do backfill</h3>
   <ul>
    <li><code>--max-active-runs</code> limita quantos runs daquela operação de backfill podem ficar ativos simultaneamente. É aplicado independentemente do <code>max_active_runs</code> da DAG.</li>
    <li><code>--run-backwards</code> processa os intervalos mais recentes primeiro.</li>
    <li>Depois que os runs estão em execução, o scheduler não reduz automaticamente a prioridade de suas tasks em relação a outras DAGs.</li>
    <li>Use pools para proteger BigQuery, APIs, Dataproc e bancos compartilhados.</li>
    <li>Comece com concorrência baixa e aumente somente depois de medir quotas, slots, duração e impacto no SLA.</li>
   </ul>
   <div class="keybox"><b>Estratégia segura</b><p>Faça dry-run, valide um período, monitore o destino e só então amplie o backfill. Um backfill agressivo pode prejudicar as cargas regulares que continuam chegando.</p></div>

   <h3>9. Idempotência: a condição para reprocessar com segurança</h3>
   <p>Se o reprocessamento faz append cego, a mesma janela pode duplicar registros. A escrita deve ser projetada para que processar o mesmo intervalo novamente produza o estado final esperado.</p>
   <ul>
    <li><b>BigQuery:</b> MERGE por chave de negócio ou overwrite controlado da partição.</li>
    <li><b>GCS:</b> prefixos determinísticos por partição e publicação controlada.</li>
    <li><b>Dataproc:</b> parâmetros explícitos de início/fim e escrita repetível.</li>
    <li><b>Auditoria:</b> registre run_id, intervalo, versão do código e status da publicação.</li>
    <li><b>Dados atrasados:</b> defina quantas partições precisam ser reprocessadas quando chegam eventos tardios.</li>
   </ul>
   <pre class="codebox"><code>MERGE `projeto.silver.orders` AS target
USING `projeto.staging.orders_window` AS source
ON target.order_id = source.order_id
WHEN MATCHED THEN
  UPDATE SET status = source.status
WHEN NOT MATCHED THEN
  INSERT (order_id, status)
  VALUES (source.order_id, source.status);</code></pre>
   <p>O MERGE é ilustrativo: chave, colunas e política de atualização precisam refletir o negócio. Para reconstruir uma partição inteira, pode ser melhor gerar uma versão em staging e publicar a partição de forma controlada.</p>

   <h3>10. Custom Timetables: quando cron não basta</h3>
   <p>Uma Custom Timetable é apropriada quando a regra de calendário não pode ser representada adequadamente por cron ou pelas timetables nativas.</p>
   <ul>
    <li>Executar após cada dia útil, ignorando fins de semana e feriados.</li>
    <li>Executar ao amanhecer para processar dados da noite anterior.</li>
    <li>Gerar janelas móveis ou sobrepostas, como os sete dias anteriores a cada execução.</li>
    <li>Representar calendários fiscais, períodos especiais ou intervalos com lacunas.</li>
   </ul>
   <p>Não crie uma timetable customizada para substituir um cron simples. Ela adiciona código, testes, registro como plugin e responsabilidade de compatibilidade.</p>

   <h3>11. Contratos de uma Custom Timetable</h3>
   <p>A classe herda de <code>Timetable</code>. Os métodos centrais são:</p>
   <ul>
    <li><code>next_dagrun_info(...)</code>: calcula o próximo intervalo e quando o run pode ser criado, respeitando as restrições da DAG.</li>
    <li><code>infer_manual_data_interval(run_after)</code>: infere o intervalo de dados para uma execução manual.</li>
    <li><code>serialize()</code> e <code>deserialize()</code>: necessários para reconstruir a timetable quando ela possui parâmetros de configuração.</li>
   </ul>
   <p>Os datetimes retornados devem ser timezone-aware e usar tipos compatíveis com Pendulum. O exemplo abaixo demonstra o contrato de uma janela diária UTC, mas é um esqueleto didático, não uma implementação pronta para produção.</p>
   <pre class="codebox"><code>import pendulum
from airflow.timetables.base import (
    DagRunInfo,
    DataInterval,
    Timetable,
    TimeRestriction,
)

class DailyWindowTimetable(Timetable):
    def infer_manual_data_interval(self, run_after):
        end = run_after.start_of("day")
        start = end.subtract(days=1)
        return DataInterval(start=start, end=end)

    def next_dagrun_info(
        self,
        *,
        last_automated_data_interval,
        restriction: TimeRestriction,
    ):
        if last_automated_data_interval is not None:
            start = last_automated_data_interval.end
        elif restriction.earliest is None:
            return None
        else:
            start = restriction.earliest.start_of("day")

        if not restriction.catchup:
            today = pendulum.now("UTC").start_of("day")
            start = max(start, today)

        end = start.add(days=1)
        if restriction.latest is not None and start > restriction.latest:
            return None

        return DagRunInfo.interval(start=start, end=end)</code></pre>
   <p>Uma implementação real também precisa tratar start_date não alinhado, end_date, timezone, catchup, feriados, serialização, execução manual e testes de fronteira. Use a implementação oficial de exemplo como referência, não copie o esqueleto diretamente para produção.</p>

   <h3>12. Registro e distribuição do plugin</h3>
   <p>O Airflow registra timetables customizadas como parte de plugins:</p>
   <pre class="codebox"><code>from airflow.plugins_manager import AirflowPlugin

class DailyWindowPlugin(AirflowPlugin):
    name = "daily_window_plugin"
    timetables = [DailyWindowTimetable]</code></pre>
   <p>Se a timetable receber parâmetros no construtor, implemente serialização JSON com <code>serialize()</code> e <code>deserialize()</code>. Também pode sobrescrever <code>summary</code> e <code>description</code> para explicar a regra na interface. Em ambientes gerenciados como Cloud Composer, valide a versão e o mecanismo de plugins suportados antes de distribuir para os componentes.</p>

   <h3>13. Airflow 3.x: tempo e Assets</h3>
   <p>Assets representam dados publicados e permitem que DAGs consumidoras reajam à atualização de um ativo, em vez de consultar o relógio. Isso não é equivalente a catchup temporal.</p>
   <ul>
    <li>Use schedule temporal para processar períodos de calendário ou duração.</li>
    <li>Use Asset-aware scheduling quando a dependência é a publicação de dados por outra DAG.</li>
    <li><code>AssetOrTimeSchedule</code> permite runs temporais e runs acionados por Assets de forma independente.</li>
    <li><code>AssetAndTimeSchedule</code> exige o schedule temporal e a atualização dos Assets requeridos antes de criar o run temporal.</li>
    <li>Para Assets particionados, avalie timetables e mapeamento de partições nativos.</li>
   </ul>
   <pre class="codebox"><code>from airflow.sdk import (
    AssetOrTimeSchedule,
    CronTriggerTimetable,
    dag,
)

# assets_vendas precisa ser um Asset real do projeto.
@dag(
    dag_id="gold_por_tempo_ou_asset",
    schedule=AssetOrTimeSchedule(
        timetable=CronTriggerTimetable("0 6 * * *", timezone="UTC"),
        assets=(assets_vendas,),
    ),
    catchup=False,
)
def gold_por_tempo_ou_asset():
    pass</code></pre>
   <p>O exemplo é ilustrativo. Em DAGs acionadas por eventos, não assuma que o contexto possui os mesmos atributos temporais de uma DAG temporal.</p>

   <h3>14. Laboratório integrador: recuperar cinco dias de Lakehouse</h3>
   <p><b>Cenário:</b> a DAG diária da camada Silver ficou pausada por cinco dias. A equipe precisa recuperar partições ausentes sem prejudicar as cargas regulares.</p>
   <ol>
    <li>Confirme a timetable e a janela que cada DAG Run representa.</li>
    <li>Inspecione os runs existentes e seus estados no intervalo histórico.</li>
    <li>Verifique se a escrita Silver é idempotente.</li>
    <li>Execute o backfill com <code>--dry-run</code>.</li>
    <li>Escolha <code>failed</code> para ausentes e falhas, ou <code>none</code> para somente ausentes.</li>
    <li>Comece com <code>--max-active-runs 1</code> ou <code>2</code>.</li>
    <li>Use pools para proteger BigQuery e Dataproc.</li>
    <li>Monitore quotas, duração, erros e partições publicadas.</li>
    <li>Reconcilie contagens e totais com a fonte.</li>
    <li>Registre os períodos recuperados, run_id e versão do código.</li>
   </ol>
   <pre class="codebox"><code># 1. Revisar os períodos que seriam criados
airflow backfill create \
  --dag-id lakehouse_silver_diaria \
  --from-date 2026-12-10 \
  --to-date 2026-12-14 \
  --dry-run

# 2. Recuperar ausentes e falhas, com concorrência controlada
airflow backfill create \
  --dag-id lakehouse_silver_diaria \
  --from-date 2026-12-10 \
  --to-date 2026-12-14 \
  --reprocess-behavior failed \
  --max-active-runs 2</code></pre>
   <p><b>Entregável:</b> plano de recuperação com timetable, intervalos, dry-run, política, concorrência, idempotência e evidências de reconciliação.</p>

   <h3>15. Exercícios de fixação</h3>
   <ol>
    <li>Qual é a diferença entre <code>catchup=True</code> e backfill explícito?</li>
    <li>Uma DAG ficou pausada por três dias com <code>catchup=False</code>. O que ocorre ao reativá-la?</li>
    <li>Qual valor de <code>--reprocess-behavior</code> cria somente runs ausentes?</li>
    <li>O limite <code>--max-active-runs</code> do backfill é o mesmo que o <code>max_active_runs</code> da DAG?</li>
    <li>Por que o dry-run deve preceder uma recuperação histórica?</li>
    <li>Cite dois cenários em que uma Custom Timetable é justificável.</li>
    <li>Por que Asset-aware scheduling não deve ser confundido com catchup?</li>
   </ol>
   <details><summary><b>Ver gabarito comentado</b></summary>
    <ol>
     <li>Catchup é automático no scheduler; backfill é uma operação explícita para um intervalo escolhido.</li>
     <li>O scheduler não cria toda a sequência histórica perdida; seleciona o run/intervalo mais recente aplicável, conforme a timetable.</li>
     <li><code>none</code>.</li>
     <li>Não. O limite do backfill é independente e controla os runs ativos daquela operação.</li>
     <li>Para inspecionar os períodos considerados e avaliar impacto antes de criar os runs.</li>
     <li>Calendário de dias úteis com feriados; janelas móveis sobrepostas; execução ao amanhecer; calendário fiscal especial.</li>
     <li>Assets reagem à publicação/atualização de dados; catchup recupera instantes ou intervalos ausentes de um schedule temporal.</li>
    </ol>
   </details>

   <h3>16. Checklist de conclusão</h3>
   <ul class="checklist">
    <li>Consigo escolher entre cron, preset, duração e timetable explícita.</li>
    <li>Entendo catchup ao ativar ou reativar uma DAG.</li>
    <li>Sei quando usar backfill em vez de catchup.</li>
    <li>Consigo fazer dry-run e escolher política de reprocessamento.</li>
    <li>Sei limitar concorrência e proteger serviços de destino.</li>
    <li>Entendo os contratos de uma Custom Timetable.</li>
    <li>Sei diferenciar agendamento temporal e Asset-aware scheduling.</li>
    <li>Tenho uma estratégia idempotente para reprocessar histórico.</li>
   </ul>

   <h3>17. Referências oficiais</h3>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/authoring-and-scheduling/cron.html" target="_blank" rel="noopener">Cron & Time Intervals — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/authoring-and-scheduling/timetable.html" target="_blank" rel="noopener">Timetables — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/backfill.html" target="_blank" rel="noopener">Backfill — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/howto/timetable.html" target="_blank" rel="noopener">Customizing DAG Scheduling with Timetables</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/configurations-ref.html" target="_blank" rel="noopener">Configuration Reference</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/authoring-and-scheduling/assets.html" target="_blank" rel="noopener">Assets — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/cli-and-env-variables-ref.html" target="_blank" rel="noopener">CLI Reference — backfill create</a></li>
   </ul>
  </article>
  <aside class="lesson-aside">
   <div class="aside-card"><b>Resumo da aula</b><p>Schedule define cadência; timetable define semântica temporal. Catchup recupera automaticamente períodos ausentes. Backfill é explícito, com política de reprocessamento e limite próprios. Custom Timetable representa calendários que as opções nativas não cobrem.</p></div>
   <div class="aside-card"><b>Conexão com GCP</b><p>Recupere partições Bronze/Silver/Gold com MERGE ou overwrite controlado, limite BigQuery e Dataproc com pools e registre a linhagem dos reprocessamentos.</p></div>
   <div class="aside-card"><b>Entregável</b><p>Plano de recuperação histórica documentado: períodos, dry-run, política, concorrência, idempotência e reconciliação.</p></div>
  </aside>
 </div>
</section>
