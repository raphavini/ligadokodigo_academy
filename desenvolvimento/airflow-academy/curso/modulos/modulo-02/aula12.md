<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula12">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 2 • AULA 12</div>
  <h2>Tempo no Airflow: logical_date e data intervals</h2>
  <p>Entenda a semântica temporal das DAGs, modele janelas de processamento confiáveis e evite duplicidade, lacunas e deslocamentos de datas em pipelines incrementais.</p>
  <div class="lesson-meta"><span>85 minutos</span><span>Nível: intermediário</span><span>Teoria + laboratório</span><span>Airflow 3.4.1</span></div>
 </div>
 <div class="lesson-layout">
  <article class="lesson-content">
   <h3>1. Objetivos de aprendizagem</h3>
   <ul>
    <li>Diferenciar horário de disparo, horário real de execução, <code>logical_date</code> e intervalo de dados.</li>
    <li>Interpretar corretamente <code>data_interval_start</code> e <code>data_interval_end</code>.</li>
    <li>Entender a diferença entre trigger timetables e data-interval timetables no Airflow 3.x.</li>
    <li>Construir filtros incrementais com limites temporais explícitos.</li>
    <li>Trabalhar com timezone e horário de verão sem depender do fuso da máquina.</li>
    <li>Identificar riscos em execuções manuais e DAGs acionadas por Assets.</li>
   </ul>

   <h3>2. O problema: quando a DAG executa não é necessariamente o período que ela processa</h3>
   <p>Imagine uma DAG que consolida vendas diariamente. Ela pode começar a executar às 00h15 do dia 17, mas sua responsabilidade pode ser processar os registros do dia 16. O instante em que o worker iniciou a task não define, por si só, o período de negócio.</p>
   <p>Em pipelines de dados, precisamos separar três dimensões:</p>
   <ul>
    <li><b>Tempo de execução:</b> quando o scheduler cria o DAG Run e quando as tasks efetivamente iniciam/terminam.</li>
    <li><b>Data lógica:</b> identificador temporal associado ao DAG Run, definido pela timetable quando aplicável.</li>
    <li><b>Intervalo de dados:</b> início e fim da janela de dados que aquela execução representa, quando a timetable fornece um intervalo.</li>
   </ul>
   <div class="keybox"><b>Princípio fundamental</b><p>Para filtrar dados de negócio, prefira limites explícitos de intervalo. Não use a hora atual do worker como substituto da janela que a DAG deve processar.</p></div>

   <h3>3. Conceitos temporais essenciais</h3>
   <table><thead><tr><th>Conceito</th><th>Significado</th><th>Uso recomendado</th></tr></thead><tbody>
    <tr><td><code>logical_date</code></td><td>Data/hora lógica que identifica o DAG Run. Nas timetables de tempo, está relacionada ao início do intervalo quando há data interval.</td><td>Identificação lógica e compatibilidade com sistemas que explicitamente precisam dessa data.</td></tr>
    <tr><td><code>data_interval_start</code></td><td>Início do intervalo de dados associado ao DAG Run.</td><td>Limite inferior de filtros incrementais.</td></tr>
    <tr><td><code>data_interval_end</code></td><td>Fim do intervalo de dados associado ao DAG Run.</td><td>Limite superior exclusivo de filtros incrementais.</td></tr>
    <tr><td><code>run_id</code></td><td>Identificador único do DAG Run.</td><td>Auditoria, rastreamento e correlação entre execuções.</td></tr>
    <tr><td>Hora de início da task</td><td>Momento real em que a task começou no ambiente de execução.</td><td>Métricas operacionais e duração, não definição automática da janela de negócio.</td></tr>
   </tbody></table>
   <p><b>Atenção:</b> <code>logical_date</code> não é uma garantia de unicidade dentro da DAG. Para identificar uma execução, use <code>run_id</code>. Para definir uma fatia temporal de dados, use os limites de intervalo quando eles existirem e forem a semântica desejada.</p>

   <h3>4. Intervalos são normalmente semiabertos: [início, fim)</h3>
   <p>Um padrão robusto para processamento incremental é incluir o início e excluir o fim. Em notação matemática: <code>[data_interval_start, data_interval_end)</code>.</p>
   <p>Se a janela for de 16 de dezembro às 00:00 até 17 de dezembro às 00:00, a consulta inclui registros com timestamp igual ao início e exclui registros exatamente iguais ao fim. A execução seguinte começa no mesmo limite em que a anterior terminou. Assim, as janelas contíguas não se sobrepõem nem deixam lacunas.</p>
   <pre class="codebox"><code>SELECT
  order_id,
  customer_id,
  created_at,
  total_amount
FROM `meu-projeto.bronze.orders`
WHERE created_at >= TIMESTAMP(@interval_start)
  AND created_at <  TIMESTAMP(@interval_end);</code></pre>
   <p>O uso de <code>&lt;</code> no limite superior evita que um registro localizado exatamente na fronteira seja processado em duas janelas consecutivas.</p>

   <h3>5. Trigger timetable versus data-interval timetable no Airflow 3.x</h3>
   <p>Este é um dos pontos mais importantes da versão 3. No Airflow 3, uma string cron simples em <code>schedule</code> resolve por padrão para uma <b>CronTriggerTimetable</b>, conforme a configuração padrão <code>create_cron_data_intervals=False</code>. Isso é diferente do comportamento padrão histórico do Airflow 2.x, que normalmente criava intervalos contínuos para schedules cron.</p>
   <table><thead><tr><th>Tipo de timetable</th><th>Intervalo padrão</th><th>Semântica</th></tr></thead><tbody>
    <tr><td><code>CronTriggerTimetable</code></td><td>Intervalo de largura zero por padrão: início e fim coincidem no instante do trigger.</td><td>Executar em determinados instantes do relógio.</td></tr>
    <tr><td><code>CronDataIntervalTimetable</code></td><td>Janela contínua entre dois limites de schedule.</td><td>Processar dados acumulados em um período definido.</td></tr>
    <tr><td><code>DeltaTriggerTimetable</code></td><td>Ponto no tempo por padrão; pode receber intervalo explícito.</td><td>Disparar após uma duração decorrido.</td></tr>
    <tr><td><code>DeltaDataIntervalTimetable</code></td><td>Intervalos sucessivos de duração definida.</td><td>Processar janelas por duração.</td></tr>
   </tbody></table>
   <p>Com uma trigger timetable de largura zero, <code>data_interval_start</code> e <code>data_interval_end</code> coincidem por padrão. Isso não representa automaticamente o dia anterior. Se sua DAG precisa processar uma janela diária fechada, escolha explicitamente uma timetable de intervalo de dados ou configure uma timetable trigger com intervalo não nulo, conforme a semântica do seu caso.</p>

   <h3>6. Tornando a semântica explícita no código</h3>
   <p>Para uma DAG que precisa de intervalos diários contínuos, use a classe de timetable explicitamente. Assim, o comportamento não depende implicitamente de uma configuração global que pode variar entre ambientes.</p>
   <pre class="codebox"><code>from datetime import datetime
import pendulum

from airflow.sdk import dag, task
from airflow.timetables.interval import CronDataIntervalTimetable

@dag(
    dag_id="vendas_diarias_intervalo",
    schedule=CronDataIntervalTimetable(
        "0 0 * * *",
        timezone="UTC",
    ),
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
)
def vendas_diarias_intervalo():

    @task
    def processar_janela():
        from airflow.sdk import get_current_context

        context = get_current_context()
        inicio = context["data_interval_start"]
        fim = context["data_interval_end"]

        print(f"Processar de {inicio} até {fim}")
        # Passe inicio e fim ao BigQuery, GCS ou Dataproc.

    processar_janela()

vendas_diarias_intervalo()</code></pre>
   <p>Observe que a importação de <code>CronDataIntervalTimetable</code> é explícita. Isso torna a intenção da DAG visível no código. A disponibilidade e o comportamento devem ser verificados contra a versão exata do Airflow usada pelo ambiente.</p>

   <h3>7. Como ler o contexto temporal na TaskFlow API</h3>
   <p>No Airflow 3, use a API pública do Task SDK para obter o contexto dentro da execução. A leitura acontece durante a execução da task, e não no momento de parse da DAG.</p>
   <pre class="codebox"><code>from airflow.sdk import get_current_context, task

@task
def inspecionar_janela():
    context = get_current_context()

    logical_date = context.get("logical_date")
    interval_start = context.get("data_interval_start")
    interval_end = context.get("data_interval_end")
    dag_run = context["dag_run"]

    print("run_id:", dag_run.run_id)
    print("logical_date:", logical_date)
    print("data_interval_start:", interval_start)
    print("data_interval_end:", interval_end)</code></pre>
   <p>Em DAGs puramente temporais, essas variáveis costumam estar disponíveis conforme a timetable. Em DAGs acionadas por Assets e em certos DAG Runs manuais no Airflow 3.4.1, não assuma que <code>logical_date</code> e data intervals sempre existem. Trate a ausência explicitamente se a mesma task aceitar múltiplos tipos de disparo.</p>

   <h3>8. Execuções manuais: cuidado com a data informada</h3>
   <p>Uma execução manual não deve ser interpretada automaticamente como uma execução agendada. No Airflow 3, o intervalo resultante de um disparo manual depende da timetable e do caminho de disparo; ele não precisa ser igual à data lógica enviada pelo usuário.</p>
   <p>Se o requisito funcional é “processar a data que o usuário escolheu”, modele isso explicitamente com um parâmetro de negócio, por exemplo <code>processing_date</code>, valide o formato e o fuso e transforme-o em limites de início/fim. Não presuma que informar <code>logical_date</code> no disparo manual cria exatamente o intervalo desejado.</p>
   <pre class="codebox"><code>from datetime import date, datetime, time, timedelta
import pendulum

def limites_do_dia(data_iso: str, timezone: str = "UTC"):
    dia = date.fromisoformat(data_iso)
    tz = pendulum.timezone(timezone)

    inicio = pendulum.datetime(
        dia.year, dia.month, dia.day, tz=tz
    )
    fim = inicio.add(days=1)

    return inicio, fim

inicio, fim = limites_do_dia("2026-12-16", "America/Sao_Paulo")
print(inicio, fim)</code></pre>
   <p>Para produção, valide o parâmetro na camada de entrada e mantenha explícita a timezone de negócio. A função acima demonstra a construção da janela civil de um dia; em regiões com horário de verão, um dia local pode não ter exatamente 24 horas.</p>

   <h3>9. Timezone e horário de verão</h3>
   <p>Datas sem timezone (naive datetimes) são uma fonte comum de erro. Prefira datetimes timezone-aware e padronize o armazenamento técnico em UTC. Se o negócio define o corte por calendário local — por exemplo, fechamento diário no horário de São Paulo — modele o schedule com o timezone de negócio e confira os limites efetivos.</p>
   <ul>
    <li>Use UTC para persistência, logs e comparação técnica sempre que possível.</li>
    <li>Use uma timezone IANA, como <code>America/Sao_Paulo</code>, para regras de calendário local.</li>
    <li>Não use offsets fixos como <code>-03:00</code> como substituto universal de uma timezone regional.</li>
    <li>Não presuma que um dia local tem sempre 24 horas em regiões que observam horário de verão.</li>
    <li>Teste limites em transições de horário e mudanças de calendário.</li>
   </ul>
   <pre class="codebox"><code>import pendulum
from airflow.sdk import dag

fuso_negocio = "America/Sao_Paulo"

@dag(
    dag_id="fechamento_diario_sp",
    schedule="0 2 * * *",
    start_date=pendulum.datetime(
        2025, 1, 1, tz=fuso_negocio
    ),
    catchup=False,
)
def fechamento_diario_sp():
    pass</code></pre>
   <p>O exemplo ilustra um schedule no horário local. Como a string cron simples usa a timetable padrão do Airflow 3, defina também uma timetable explícita se a lógica precisar de intervalos contínuos de dados, em vez de apenas um instante de disparo.</p>

   <h3>10. Janelas temporais em GCP: BigQuery, GCS e Dataproc</h3>
   <p>Em uma arquitetura Lakehouse Bronze/Silver/Gold, o Airflow deve calcular e transmitir os limites da janela. O processamento dos grandes volumes fica com os serviços especializados.</p>
   <ul>
    <li><b>BigQuery:</b> envie início e fim como parâmetros de consulta; filtre por timestamp ou pela coluna de partição adequada.</li>
    <li><b>GCS:</b> derive prefixos de partição a partir do intervalo, por exemplo <code>year=2026/month=12/day=16</code>, considerando timezone e convenção do dado.</li>
    <li><b>Dataproc:</b> passe argumentos de início e fim ao job Spark; não dependa do relógio local do cluster para definir a janela.</li>
    <li><b>Camada Silver:</b> faça upsert ou overwrite seletivo da partição correspondente, com estratégia idempotente.</li>
    <li><b>Camada Gold:</b> agregue somente o intervalo necessário ou reprocese uma janela maior quando a regra de negócio exigir correções tardias.</li>
   </ul>
   <pre class="codebox"><code>from airflow.sdk import get_current_context, task

@task
def preparar_argumentos_dataproc():
    context = get_current_context()
    inicio = context["data_interval_start"]
    fim = context["data_interval_end"]

    return {
        "interval_start": inicio.to_iso8601_string(),
        "interval_end": fim.to_iso8601_string(),
        "source": "gs://meu-lake/bronze/orders/",
        "target": "gs://meu-lake/silver/orders/",
    }</code></pre>
   <p>Esse retorno contém apenas metadados pequenos. Passe os argumentos ao operador ou serviço que submete o job. Não transporte DataFrames, arquivos ou grandes conjuntos de registros pelo XCom.</p>

   <h3>11. Idempotência, fronteiras e dados atrasados</h3>
   <p>Uma janela correta não basta se a execução puder duplicar resultados. Projete a escrita para que reexecutar a mesma janela produza o mesmo estado final:</p>
   <ul>
    <li>Use chave de negócio e operações MERGE/upsert quando apropriado.</li>
    <li>Escreva em partições determinadas pela janela e substitua somente o escopo esperado.</li>
    <li>Registre <code>run_id</code>, início e fim processados em metadados de auditoria.</li>
    <li>Defina política de tolerância para eventos atrasados e correções retroativas.</li>
    <li>Se dados chegam com atraso, considere uma janela móvel ou reprocessamento de partições recentes, em vez de deslocar arbitrariamente o intervalo.</li>
   </ul>
   <div class="keybox"><b>Exemplo de janela com atraso</b><p>Se a fonte pode entregar eventos com até dois dias de atraso, uma DAG pode reprocessar as últimas partições relevantes e fazer MERGE idempotente. A janela de leitura e a janela de escrita devem ser decisões explícitas de negócio, não efeitos colaterais do horário em que o worker iniciou.</p></div>

   <h3>12. Laboratório — pipeline incremental com intervalo explícito</h3>
   <p><b>Cenário:</b> processar pedidos de uma janela diária e preparar os argumentos para uma consulta no BigQuery. O objetivo é garantir que cada DAG Run tenha limites claros e que a consulta use o limite inferior inclusivo e o superior exclusivo.</p>
   <ol>
    <li>Crie uma DAG usando <code>CronDataIntervalTimetable</code> explícita para execução diária.</li>
    <li>Use <code>get_current_context()</code> para obter início e fim.</li>
    <li>Converta os valores para ISO 8601 com timezone.</li>
    <li>Prepare parâmetros pequenos para a consulta do BigQuery.</li>
    <li>Execute ou simule a consulta com os predicados <code>&gt;= início</code> e <code>&lt; fim</code>.</li>
    <li>Registre o <code>run_id</code> e os limites utilizados para auditoria.</li>
    <li>Compare uma execução agendada com uma execução manual e documente as diferenças.</li>
   </ol>
   <pre class="codebox"><code>import pendulum

from airflow.sdk import dag, task, get_current_context
from airflow.timetables.interval import CronDataIntervalTimetable

@dag(
    dag_id="lab_janela_incremental",
    schedule=CronDataIntervalTimetable(
        "0 0 * * *",
        timezone="UTC",
    ),
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
    tags=["lab", "data-interval"],
)
def lab_janela_incremental():

    @task
    def montar_janela():
        context = get_current_context()
        inicio = context["data_interval_start"]
        fim = context["data_interval_end"]

        return {
            "run_id": context["dag_run"].run_id,
            "inicio": inicio.to_iso8601_string(),
            "fim": fim.to_iso8601_string(),
        }

    @task
    def executar_carga(janela: dict):
        print("Run:", janela["run_id"])
        print("Filtro >= :", janela["inicio"])
        print("Filtro <  :", janela["fim"])
        # Submeter consulta parametrizada ao BigQuery.
        # Não enviar os dados processados pelo XCom.

    executar_carga(montar_janela())

lab_janela_incremental()</code></pre>
   <p><b>Critério de sucesso:</b> para uma execução temporal agendada, a DAG deve produzir limites coerentes com a timetable, sem lacunas nem sobreposição entre janelas sucessivas. A validação final deve ser feita em ambiente Airflow 3.4.1, inspecionando os DAG Runs criados e os valores reais do contexto.</p>

   <h3>13. Exercícios de fixação</h3>
   <ol>
    <li>Uma DAG inicia às 00h10 de 17/12 e processa a janela do dia 16/12. Qual conceito representa a janela de negócio?</li>
    <li>Por que o padrão semiaberto <code>[início, fim)</code> é recomendado para filtros incrementais?</li>
    <li>Qual é a diferença entre uma CronTriggerTimetable e uma CronDataIntervalTimetable?</li>
    <li>No Airflow 3, por que não se deve presumir que um disparo manual com uma logical date específica produzirá exatamente o intervalo desejado?</li>
    <li>Por que <code>run_id</code> é mais adequado do que <code>logical_date</code> para identificar unicamente uma execução?</li>
    <li>Uma DAG processa dados do calendário de São Paulo. Por que é melhor usar <code>America/Sao_Paulo</code> do que fixar um offset <code>-03:00</code>?</li>
   </ol>
   <details><summary><b>Ver gabarito comentado</b></summary>
    <ol>
     <li>O intervalo de dados, representado por <code>data_interval_start</code> e <code>data_interval_end</code>, quando a timetable o fornece.</li>
     <li>Inclui o instante inicial e exclui o final, evitando duplicidade na fronteira entre janelas consecutivas.</li>
     <li>A trigger timetable agenda em instantes; por padrão, usa intervalo de largura zero. A data-interval timetable representa uma janela contínua entre limites do schedule.</li>
     <li>Porque no Airflow 3 o intervalo de uma execução manual depende da timetable e do caminho de disparo, não sendo necessariamente derivado da logical date fornecida.</li>
     <li>Porque logical dates podem se repetir em contextos distintos; run_id identifica o DAG Run.</li>
     <li>Porque uma timezone IANA representa regras regionais de calendário e mudanças históricas/legais, enquanto um offset é apenas uma diferença fixa em relação ao UTC.</li>
    </ol>
   </details>

   <h3>14. Checklist de conclusão</h3>
   <ul class="checklist">
    <li>Sei explicar a diferença entre logical date, data interval e hora real da task.</li>
    <li>Consigo definir janelas semiabertas para cargas incrementais.</li>
    <li>Entendo a diferença entre trigger timetable e data-interval timetable no Airflow 3.x.</li>
    <li>Sei quando declarar uma timetable explicitamente.</li>
    <li>Consigo tratar execuções manuais sem assumir intervalos implícitos.</li>
    <li>Sei modelar timezone e limites de calendário.</li>
    <li>Consigo passar limites ao BigQuery, GCS ou Dataproc sem transportar dados grandes pelo XCom.</li>
   </ul>

   <h3>15. Referências oficiais</h3>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/authoring-and-scheduling/timetable.html" target="_blank" rel="noopener">Timetables — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/templates-ref.html" target="_blank" rel="noopener">Templates Reference — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/timezone.html" target="_blank" rel="noopener">Time Zones — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/dag-run.html" target="_blank" rel="noopener">DAG Runs — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/installation/upgrading_to_airflow3.html" target="_blank" rel="noopener">Upgrade to Airflow 3 — manual runs e logical date</a></li>
   </ul>
  </article>
  <aside class="lesson-aside">
   <div class="aside-card"><b>Resumo da aula</b><p>O horário de execução não define a janela de dados. logical_date identifica logicamente o run; data_interval_start/end descrevem a janela quando fornecida pela timetable. Em Airflow 3, escolha conscientemente a semântica de trigger ou de intervalo.</p></div>
   <div class="aside-card"><b>Conexão com GCP</b><p>Transmita limites temporais como parâmetros para BigQuery e Dataproc. Derive partições GCS de forma consistente e implemente escrita idempotente por janela.</p></div>
   <div class="aside-card"><b>Ponto de atenção</b><p>Em DAGs acionadas por Assets e em alguns disparos manuais, não presuma que logical_date e data intervals estejam presentes. Trate o tipo de disparo explicitamente.</p></div>
  </aside>
 </div>
</section>
