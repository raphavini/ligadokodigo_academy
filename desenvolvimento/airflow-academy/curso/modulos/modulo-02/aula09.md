<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula09">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 2 • AULA 09</div>
  <h2>Parâmetros, templates e contexto de execução</h2>
  <p>Aprenda a configurar execuções sem alterar o código da DAG: valide entradas com Params, use Jinja nos campos apropriados, leia o contexto em tempo de execução e diferencie configuração operacional de parâmetros temporais da janela de dados.</p>
  <div class="lesson-meta"><span>60 minutos</span><span>Nível: intermediário</span><span>Teoria + laboratório</span><span>Airflow 3.4.1</span></div>
 </div>
 <div class="lesson-layout">
  <article class="lesson-content">
   <h3>1. Objetivos de aprendizagem</h3>
   <ul>
    <li>Definir parâmetros de DAG com <code>Param</code> e regras de validação baseadas em JSON Schema.</li>
    <li>Distinguir valores padrão da DAG, valores informados ao disparar uma execução e parâmetros definidos no nível da task.</li>
    <li>Entender quando Jinja é renderizado e quais campos aceitam templates.</li>
    <li>Acessar o contexto de execução de forma explícita com <code>get_current_context()</code>.</li>
    <li>Usar <code>data_interval_start</code> e <code>data_interval_end</code> para janelas de dados, sem confundi-los com parâmetros de negócio.</li>
    <li>Evitar expor segredos e evitar colocar grandes volumes de dados em Params, Variables ou XCom.</li>
   </ul>

   <h3>2. Três conceitos que não devem ser confundidos</h3>
   <table><thead><tr><th>Conceito</th><th>Para que serve</th><th>Exemplo</th></tr></thead><tbody>
    <tr><td><b>Params</b></td><td>Configuração fornecida para uma execução, com defaults e validação.</td><td>País, modo de carga, nome de cliente ou limite de reprocessamento.</td></tr>
    <tr><td><b>Templates Jinja</b></td><td>Renderizar campos templated de Operators no momento apropriado.</td><td><code>{{ data_interval_start }}</code> em um argumento de Operator.</td></tr>
    <tr><td><b>Contexto</b></td><td>Metadados da execução disponíveis dentro da tarefa.</td><td><code>dag_run</code>, <code>ti</code>, <code>params</code> e intervalos.</td></tr>
   </tbody></table>
   <div class="keybox"><b>Regra prática</b><p>Params respondem “com qual configuração esta execução deve trabalhar?”. O contexto responde “em qual execução esta tarefa está rodando?”. Templates são uma forma de inserir valores do contexto ou de Params em campos que o Airflow sabe renderizar.</p></div>

   <h3>3. Params: configuração validada em tempo de execução</h3>
   <p>Params permitem declarar valores padrão e restrições. O Airflow usa o schema para validar valores informados ao disparar manualmente uma DAG e pode apresentar um formulário de execução na interface. Para DAGs agendadas, os valores padrão são usados, a menos que outra configuração aplicável seja fornecida.</p>
   <p>No Airflow 3.4.1, a API de autoria pode ser importada de <code>airflow.sdk</code>. O exemplo abaixo define um modo de carga restrito a duas opções e uma data de referência no formato ISO.</p>
   <pre class="codebox"><code>import pendulum
from airflow.sdk import dag, task, Param, get_current_context

@dag(
    dag_id="academy_params_exemplo",
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    params={
        "load_mode": Param(
            "incremental",
            type="string",
            enum=["incremental", "full"],
            title="Modo de carga",
            description="Escolha incremental ou carga completa.",
        ),
        "business_date": Param(
            "2025-01-01",
            type="string",
            format="date",
            title="Data de negócio",
        ),
        "max_records": Param(
            10000,
            type="integer",
            minimum=1,
            maximum=100000,
        ),
    },
    tags=["academy", "params"],
)
def params_demo():
    @task
    def read_configuration():
        context = get_current_context()
        runtime_params = context["params"]

        config = {
            "load_mode": runtime_params["load_mode"],
            "business_date": runtime_params["business_date"],
            "max_records": runtime_params["max_records"],
        }
        print(f"Configuração recebida: {config}")
        return config

    read_configuration()

params_demo()</code></pre>
   <p>O ponto importante é acessar <code>context["params"]</code> dentro da execução da task. Não tente ler um valor informado futuramente pela interface durante a construção do grafo: nesse momento a DAG está sendo analisada, não existe ainda uma execução concreta com os valores submetidos pelo usuário.</p>

   <h3>4. Precedência e escopo dos parâmetros</h3>
   <p>Há três níveis comuns: Params definidos na DAG, Params definidos na task e valores fornecidos pelo usuário no disparo. Em termos gerais, os valores fornecidos no disparo prevalecem sobre os defaults do nível da task, que prevalecem sobre os defaults da DAG. O comportamento de sobrescrita de parâmetros pela configuração da execução também depende da configuração <code>dag_run_conf_overrides_params</code>.</p>
   <ul>
    <li><b>Default da DAG:</b> contrato padrão da execução e base para o formulário.</li>
    <li><b>Default da task:</b> configuração específica daquela tarefa, quando aplicável.</li>
    <li><b>Valor informado no trigger:</b> substitui o default para aquela execução, sujeito à validação.</li>
   </ul>
   <div class="note"><b>Armadilha comum:</b> <code>dag.params</code> representa os defaults definidos na DAG. Para ler valores efetivos da execução dentro da task, use <code>get_current_context()["params"]</code> ou a variável de template <code>params</code>.</div>

   <h3>5. Jinja: renderização de campos templated</h3>
   <p>Jinja permite interpolar variáveis, macros e Params em campos declarados como templated pelo Operator. O Airflow não aplica Jinja indiscriminadamente a qualquer string do seu código Python. A renderização depende dos campos que o Operator expõe em <code>template_fields</code> e acontece no ciclo de preparação da execução da tarefa.</p>
   <pre class="codebox"><code>from airflow.providers.standard.operators.bash import BashOperator

show_interval = BashOperator(
    task_id="show_interval",
    bash_command=(
        "echo 'Início: {{ data_interval_start }}'; "
        "echo 'Fim: {{ data_interval_end }}'; "
        "echo 'Modo: {{ params.load_mode }}'"
    ),
)</code></pre>
   <p>Esse trecho deve estar dentro do contexto de definição da DAG (por exemplo, dentro da função decorada com <code>@dag</code>). O campo <code>bash_command</code> é templated pelo BashOperator. Em contrapartida, uma string arbitrária usada dentro do corpo de uma função <code>@task</code> não é automaticamente processada como Jinja. Além disso, tarefas decoradas com <code>@task</code> não fazem renderização Jinja de argumentos passados a elas: passe valores Python/XCom e leia o contexto programaticamente quando precisar desses metadados.</p>
   <h4>Variáveis úteis no template context</h4>
   <table><thead><tr><th>Expressão</th><th>Uso recomendado</th></tr></thead><tbody>
    <tr><td><code>{{ params.nome }}</code></td><td>Valor de configuração da execução.</td></tr>
    <tr><td><code>{{ data_interval_start }}</code></td><td>Início da janela que a DAG deve processar.</td></tr>
    <tr><td><code>{{ data_interval_end }}</code></td><td>Fim exclusivo da janela, conforme o timetable.</td></tr>
    <tr><td><code>{{ logical_date }}</code></td><td>Identificador temporal lógico; não representa necessariamente o instante de disparo.</td></tr>
    <tr><td><code>{{ run_id }}</code></td><td>Identificador da execução; prefira-o quando precisar identificar uma DagRun.</td></tr>
    <tr><td><code>{{ dag_run }}</code> / <code>{{ ti }}</code></td><td>Objetos da execução e da Task Instance.</td></tr>
   </tbody></table>
   <div class="note"><b>Atenção a DAGs acionadas por Assets:</b> no Airflow 3, uma DAG disparada por evento de Asset não possui necessariamente uma logical date. Variáveis temporais como <code>logical_date</code>, <code>ds</code> e <code>ts</code> não estão disponíveis nesse tipo de execução. Use o contexto de evento/execução apropriado, como <code>dag_run</code> e eventos de Assets.</div>

   <h3>6. Contexto de execução em TaskFlow</h3>
   <p>Em tarefas TaskFlow, uma forma clara de obter o contexto é chamar <code>get_current_context()</code> durante a execução da função. Não chame essa função no escopo global do arquivo ou durante o parsing da DAG: o contexto existe quando a tarefa está sendo executada.</p>
   <pre class="codebox"><code>from airflow.sdk import task, get_current_context

@task

def log_execution_metadata():
    context = get_current_context()
    dag_run = context["dag_run"]
    ti = context["ti"]

    print(f"run_id={dag_run.run_id}")
    print(f"dag_id={ti.dag_id}")
    print(f"task_id={ti.task_id}")
    print(f"params={context['params']}")
    print(f"intervalo={context.get('data_interval_start')}"
          f" -> {context.get('data_interval_end')}")</code></pre>
   <p>O contexto pode conter objetos ricos e referências a serviços. Não retorne o contexto inteiro por XCom, não serialize objetos internos sem necessidade e não grave o conteúdo completo em logs. Extraia apenas os campos simples e necessários para a lógica ou para observabilidade.</p>

   <h3>7. Params não substituem a semântica temporal</h3>
   <p>Imagine uma DAG diária que carrega pedidos do BigQuery para uma camada agregada. O intervalo a processar deve vir de <code>data_interval_start</code> e <code>data_interval_end</code>. Um Param como <code>load_mode="full"</code> pode alterar a estratégia da carga, mas não deve redefinir silenciosamente a janela temporal que o Scheduler atribuiu à execução.</p>
   <ul>
    <li><b>Janela temporal:</b> determina quais registros pertencem à execução.</li>
    <li><b>Configuração de negócio:</b> determina como processar a janela (modo, região, limite, cliente).</li>
    <li><b>Identidade da execução:</b> use <code>run_id</code> para rastrear a DagRun; não assuma que <code>logical_date</code> é único.</li>
   </ul>
   <pre class="codebox"><code>@task

def build_query_config():
    context = get_current_context()
    start = context["data_interval_start"]
    end = context["data_interval_end"]
    params = context["params"]

    return {
        "start_iso": start.to_iso8601_string(),
        "end_iso": end.to_iso8601_string(),
        "load_mode": params["load_mode"],
        "max_records": params["max_records"],
    }</code></pre>

   <h3>8. Segurança e boas práticas</h3>
   <ul>
    <li>Não use Params para senhas, tokens, chaves privadas ou dados pessoais sensíveis. Prefira Connections, Secrets Backend e mecanismos de identidade da plataforma.</li>
    <li>Valide limites, enumerações, formatos e intervalos com <code>Param</code>; valide também regras de negócio dentro da tarefa.</li>
    <li>Não confie em entradas do usuário apenas porque passaram pelo schema: validação de formato não substitui autorização nem validação de domínio.</li>
    <li>Não use Variables como canal para transportar datasets ou grandes estruturas. São adequadas para configurações pequenas que precisam ser administradas fora do código.</li>
    <li>Não coloque grandes objetos em Params, contexto ou XCom. Armazene dados no GCS/BigQuery e transmita apenas URI, partição, contagem ou identificador de lote.</li>
    <li>Evite construir SQL ou comandos de shell concatenando diretamente valores não confiáveis. Use parâmetros/quoting próprios da ferramenta e valide entradas.</li>
    <li>Considere o efeito de <code>render_template_as_native_obj</code>: a renderização nativa pode converter strings que parecem literais Python em tipos como inteiros ou listas.</li>
   </ul>

   <h3>9. Laboratório — DAG de carga configurável</h3>
   <p><b>Cenário:</b> uma DAG de ingestão recebe um modo de carga, uma região e um limite máximo de registros. A janela de processamento continua sendo definida pelo intervalo da execução. A tarefa de configuração gera um contrato pequeno, que seria usado por uma tarefa de extração no GCS/BigQuery.</p>
   <h4>Passo 1 — crie a DAG</h4>
   <pre class="codebox"><code>import pendulum
from airflow.sdk import dag, task, Param, get_current_context

@dag(
    dag_id="academy_carga_configuravel",
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    params={
        "load_mode": Param("incremental", type="string",
                            enum=["incremental", "full"]),
        "region": Param("southamerica-east1", type="string",
                         enum=["southamerica-east1", "us-central1"]),
        "max_records": Param(50000, type="integer",
                             minimum=1, maximum=500000),
    },
    tags=["academy", "lab", "params"],
)
def configurable_load():
    @task
    def build_run_config():
        ctx = get_current_context()
        p = ctx["params"]
        start = ctx.get("data_interval_start")
        end = ctx.get("data_interval_end")
        return {
            "run_id": ctx["run_id"],
            "load_mode": p["load_mode"],
            "region": p["region"],
            "max_records": p["max_records"],
            "interval_start": start.isoformat() if start else None,
            "interval_end": end.isoformat() if end else None,
        }

    @task
    def validate_run_config(config: dict):
        if config["max_records"] &lt; 1:
            raise ValueError("max_records deve ser positivo")
        if config["load_mode"] == "incremental":
            if not config["interval_start"] or not config["interval_end"]:
                raise ValueError("Carga incremental exige janela temporal")
        print(f"Configuração validada para {config['run_id']}")
        return config

    @task
    def plan_ingestion(config: dict):
        # Em produção, orquestre um serviço de processamento externo.
        # Não baixe nem transporte um dataset inteiro via XCom.
        plan = {
            "destination": "gs://meu-bucket/bronze/orders/",
            "region": config["region"],
            "mode": config["load_mode"],
            "max_records": config["max_records"],
            "interval_start": config["interval_start"],
            "interval_end": config["interval_end"],
        }
        print(plan)
        return plan

    config = build_run_config()
    validated = validate_run_config(config)
    plan_ingestion(validated)

configurable_load()</code></pre>
   <p>O laboratório constrói um plano ilustrativo e não acessa o GCP. Para evoluí-lo, adicione autenticação por Workload Identity/ADC ou Connections conforme o ambiente, delegue a extração a BigQuery/Dataproc e retorne somente referências e métricas pequenas.</p>
   <h4>Passo 2 — execute e varie os parâmetros</h4>
   <ol>
    <li>Carregue a DAG no ambiente Airflow 3.4.1 e confirme que ela aparece sem erros de parsing.</li>
    <li>Dispare manualmente com os defaults e registre o resultado.</li>
    <li>Dispare com <code>load_mode="full"</code> e uma região permitida.</li>
    <li>Tente informar uma região fora da enumeração ou um limite acima do máximo; observe a validação antes da execução.</li>
    <li>Compare a configuração da execução com o intervalo temporal disponível no contexto.</li>
    <li>Inspecione logs e XCom; confirme que apenas um dicionário pequeno de configuração foi transferido.</li>
   </ol>
   <h4>Passo 3 — experimente Jinja em um Operator</h4>
   <p>Adicione um <code>BashOperator</code> simples para imprimir <code>{{ params.region }}</code> e <code>{{ run_id }}</code> em seus campos templated. Confirme os valores renderizados na interface/logs. Não tente usar Jinja dentro de uma string arbitrária no corpo de uma task Python.</p>

   <h3>10. Exercícios de fixação</h3>
   <ol>
    <li>Qual é a diferença entre o valor padrão de <code>dag.params</code> e o valor efetivo em <code>context["params"]</code>?</li>
    <li>Por que uma expressão Jinja em um campo não templated não será renderizada?</li>
    <li>Em uma DAG diária, qual variável deve delimitar a extração: <code>logical_date</code> ou <code>data_interval_start/end</code>? Justifique.</li>
    <li>Onde armazenaria uma credencial de acesso ao BigQuery e por quê?</li>
    <li>Uma DAG acionada por Asset sempre terá <code>ds</code>? Explique a diferença em relação a uma DAG time-based.</li>
   </ol>
   <details><summary><b>Gabarito comentado</b></summary><ol>
    <li><code>dag.params</code> contém defaults definidos no código; <code>context["params"]</code> contém os valores efetivos para a execução.</li>
    <li>O Airflow só renderiza campos declarados pelo Operator em <code>template_fields</code>; não há interpolação global de strings Python.</li>
    <li>Use <code>data_interval_start</code> e <code>data_interval_end</code> para selecionar a janela de dados. <code>logical_date</code> é uma referência lógica da execução.</li>
    <li>Em uma Connection ou Secrets Backend, evitando expor segredo em código, Params ou logs.</li>
    <li>Não. DAGs acionadas por Assets podem não ter logical date e não fornecem variáveis temporais derivadas dela, como <code>ds</code>.</li>
   </ol></details>

   <h3>11. Checklist de conclusão</h3>
   <ul class="checklist">
    <li><label><input type="checkbox"> Defini Params com tipos, limites e enumerações adequadas.</label></li>
    <li><label><input type="checkbox"> Li os valores efetivos dentro da task via contexto.</label></li>
    <li><label><input type="checkbox"> Diferenciei Jinja de interpolação Python e identifiquei template_fields.</label></li>
    <li><label><input type="checkbox"> Usei data intervals para delimitar a janela de dados.</label></li>
    <li><label><input type="checkbox"> Mantive segredos fora de Params, logs e XCom.</label></li>
    <li><label><input type="checkbox"> Testei parâmetros válidos e inválidos no trigger manual.</label></li>
   </ul>

   <h3>12. Resumo e referências oficiais</h3>
   <ul>
    <li>Params definem configuração de execução e podem ser validados com JSON Schema.</li>
    <li>O contexto de execução só deve ser consultado durante a execução da tarefa.</li>
    <li>Jinja renderiza campos templated de Operators, não strings Python indiscriminadamente.</li>
    <li>Data intervals delimitam o período de dados; Params não devem substituir essa semântica.</li>
    <li>Use Connections/Secrets Backend para credenciais e serviços externos para dados pesados.</li>
   </ul>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/params.html" target="_blank" rel="noopener">Params — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/templates-ref.html" target="_blank" rel="noopener">Templates reference — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/dag-run.html" target="_blank" rel="noopener">DAG Runs e contexto temporal — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/howto/connection.html" target="_blank" rel="noopener">Connections — Airflow 3.4.1</a></li>
   </ul>
  </article>
  <aside class="lesson-aside">
   <div class="aside-card"><b>Roteiro sugerido</b><p>5 min: conceitos e escopos.</p><p>12 min: Params e validação.</p><p>12 min: Jinja e template context.</p><p>8 min: contexto em TaskFlow.</p><p>18 min: laboratório.</p><p>5 min: revisão.</p></div>
   <div class="aside-card"><b>Artefato principal</b><p>DAG configurável com Params validados, contexto de execução e planejamento de carga incremental.</p></div>
   <div class="aside-card"><b>Conexão com GCP</b><p>Parâmetros definem região e modo; o intervalo define a partição; o plano aponta para GCS/BigQuery. O processamento fica no serviço especializado.</p></div>
   <div class="aside-card"><b>Critério de conclusão</b><p>Você consegue criar uma interface de trigger segura, validar entradas, usar templates corretamente e obter metadados da execução sem misturá-los com a lógica temporal.</p></div>
  </aside>
 </div>
</section>
