<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula20">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 5 • AULA 20</div>
  <h2>Estratégias de retry e tratamento de falhas no Airflow 3.x</h2>
  <p>Projete tarefas que se recuperam de falhas transitórias sem repetir indefinidamente erros permanentes, gerar duplicidades ou esconder incidentes.</p>
  <div class="lesson-meta"><span>75–90 minutos</span><span>Nível: produção</span><span>Airflow 3.4.1</span><span>Teoria + laboratório</span></div>
 </div>
 <div class="panel">
  <h3>Objetivos de aprendizagem</h3>
  <ul><li>Classificar falhas por causa e possibilidade de recuperação.</li><li>Configurar <code>retries</code>, <code>retry_delay</code>, backoff e limite máximo de espera.</li><li>Definir <code>execution_timeout</code> e distinguir timeout da task de timeout de sensor.</li><li>Usar <code>AirflowFailException</code> para interromper retries quando a falha é permanente.</li><li>Entender quando usar callbacks e como observar cada tentativa.</li><li>Construir um padrão de retry limitado para uma integração HTTP.</li></ul>
 </div>
 <div class="lesson-section">
  <h3>1. A primeira pergunta não é “quantos retries?”</h3>
  <p>Antes de configurar tentativas, classifique o erro. Um retry só ajuda quando existe chance razoável de a mesma operação funcionar mais tarde sem alterar o código ou os dados.</p>
  <div class="table-wrap"><table><thead><tr><th>Tipo de falha</th><th>Exemplo</th><th>Tratamento recomendado</th></tr></thead><tbody>
   <tr><td>Transitória</td><td>Conexão interrompida, HTTP 503, indisponibilidade momentânea</td><td>Retry limitado, com espera e backoff</td></tr>
   <tr><td>Limite de taxa</td><td>HTTP 429</td><td>Respeitar <code>Retry-After</code>, quando disponível, e aplicar backoff</td></tr>
   <tr><td>Permanente</td><td>HTTP 401/403, parâmetro inválido, schema incompatível</td><td>Falhar rapidamente, corrigir a causa; não repetir cegamente</td></tr>
   <tr><td>Operacional</td><td>Worker encerrado, falta temporária de capacidade</td><td>Diagnosticar infraestrutura; retry pode ajudar, mas não substitui correção</td></tr>
  </tbody></table></div>
  <p class="callout"><b>Regra prática:</b> retries são para falhas transitórias. Eles não corrigem bugs, credenciais expiradas, permissões ausentes nem contratos de dados inválidos.</p>
 </div>
 <div class="lesson-section">
  <h3>2. Parâmetros essenciais</h3>
  <ul>
   <li><code>retries</code>: número de tentativas adicionais após a primeira execução. Por exemplo, <code>retries=3</code> permite até quatro execuções no total.</li>
   <li><code>retry_delay</code>: espera base entre tentativas, usando <code>datetime.timedelta</code>.</li>
   <li><code>retry_exponential_backoff</code>: aumenta progressivamente a espera, evitando pressionar um serviço que já está indisponível. No Airflow 3.4.1, pode receber um multiplicador numérico; <code>2.0</code> dobra a base a cada tentativa.</li>
   <li><code>max_retry_delay</code>: teto para a espera calculada pelo backoff.</li>
   <li><code>execution_timeout</code>: duração máxima permitida para cada execução da task. Ao exceder, a task recebe <code>AirflowTaskTimeout</code>.</li>
  </ul>
  <p>O retry não significa que o processo continua do ponto em que parou. Em geral, a função da task é executada novamente. Por isso, operações com efeitos externos precisam ser seguras para repetição — a aula 21 aprofundará idempotência.</p>
 </div>
 <div class="lesson-section">
  <h3>3. DAG demonstrativa: retries com backoff</h3>
  <p>O exemplo abaixo simula uma extração que pode falhar por instabilidade de rede. A função não contém credenciais nem depende de um serviço real; o foco é demonstrar a política configurada na task.</p>
  <pre><code>from datetime import datetime, timedelta, timezone

from airflow.sdk import DAG, task

with DAG(
    dag_id="aula20_retry_basico",
    schedule=None,
    start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    tags=["aula20", "confiabilidade"],
) as dag:

    @task(
        retries=3,
        retry_delay=timedelta(seconds=30),
        retry_exponential_backoff=2.0,
        max_retry_delay=timedelta(minutes=5),
        execution_timeout=timedelta(minutes=2),
    )
    def extrair_dados():
        # Substitua por uma chamada HTTP com timeout explícito.
        # Exemplo didático: a implementação real deve validar
        # status HTTP e classificar erros antes de decidir repetir.
        print("Executando extração")
        return {"registros": 125, "origem": "api_vendas"}

    extrair_dados()</code></pre>
  <p><b>Observação sobre a versão:</b> o multiplicador numérico de <code>retry_exponential_backoff</code> é suportado no Airflow 3.4.1. O uso de <code>True</code> continua compatível, mas explicitar <code>2.0</code> torna a intenção mais clara.</p>
 </div>
 <div class="lesson-section">
  <h3>4. Não repita erros permanentes</h3>
  <p>Para uma falha que não será resolvida por uma nova tentativa — por exemplo, um arquivo obrigatório ausente ou uma regra de negócio violada — use <code>AirflowFailException</code>. Ela encerra a task sem consumir os retries restantes.</p>
  <pre><code>from datetime import datetime, timezone

from airflow.sdk import DAG, task
from airflow.exceptions import AirflowFailException

with DAG(
    dag_id="aula20_falha_permanente",
    schedule=None,
    start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    tags=["aula20"],
) as dag:

    @task(retries=5)
    def validar_arquivo():
        arquivo_encontrado = False  # simulação
        if not arquivo_encontrado:
            raise AirflowFailException(
                "Arquivo obrigatório não encontrado; verificar a origem."
            )
        return "arquivo_validado"

    validar_arquivo()</code></pre>
  <p>Use exceções comuns para falhas que podem ser transitórias e que devem seguir a política de retry. Use <code>AirflowFailException</code> quando a própria task sabe que repetir não faz sentido. Para pular uma task por uma condição de negócio válida, avalie <code>AirflowSkipException</code>.</p>
 </div>
 <div class="lesson-section">
  <h3>5. Callbacks e observabilidade das tentativas</h3>
  <p>Callbacks como <code>on_retry_callback</code> e <code>on_failure_callback</code> permitem registrar eventos ou encaminhar notificações. Eles não substituem logs detalhados nem a monitoração da infraestrutura.</p>
  <pre><code>def registrar_retry(context):
    ti = context["ti"]
    print(
        f"Retry da task {ti.task_id}; "
        f"tentativa {ti.try_number}"
    )

@task(
    retries=3,
    retry_delay=timedelta(minutes=1),
    on_retry_callback=registrar_retry,
)
def consultar_servico():
    ...</code></pre>
  <p>O callback recebe o contexto de execução. Erros dentro do callback aparecem nos logs do DAG Processor, não necessariamente nos logs da task. Em produção, encaminhe alertas para um destino observável e proteja o callback contra falhas próprias.</p>
 </div>
 <div class="lesson-section">
  <h3>6. Laboratório guiado — API instável</h3>
  <ol>
   <li>Crie uma DAG manual com uma task de consulta a API.</li>
   <li>Configure timeout HTTP explícito na biblioteca cliente; não dependa apenas do timeout global da task.</li>
   <li>Configure três retries, espera inicial de 30 segundos, backoff e teto de cinco minutos.</li>
   <li>Simule uma indisponibilidade transitória e observe a task entrar em estado de retry.</li>
   <li>Simule uma resposta de autenticação inválida e confirme que a task falha rapidamente, sem insistir em novas tentativas.</li>
   <li>Compare os logs de cada tentativa e registre o tempo total decorrido.</li>
   <li>Documente quais erros são recuperáveis e quais exigem intervenção.</li>
  </ol>
  <p><b>Critério de aceite:</b> falhas transitórias devem ter novas tentativas limitadas; falhas permanentes devem ser identificadas sem retry inútil; nenhuma credencial deve aparecer em logs.</p>
 </div>
 <div class="lesson-section">
  <h3>7. Checklist de produção</h3>
  <ul class="checklist"><li>Classifiquei erros transitórios e permanentes.</li><li>Defini limite de tentativas e espera compatível com o serviço externo.</li><li>Usei backoff e teto para evitar tempestade de requisições.</li><li>Configurei timeout no cliente HTTP e <code>execution_timeout</code> na task.</li><li>Garanti que repetir a operação não cause efeitos duplicados.</li><li>Criei alertas para falha final e acompanhei os logs de retry.</li><li>Evitei registrar tokens, senhas, headers sensíveis ou dados pessoais.</li><li>Testei o comportamento de sucesso, falha transitória e falha permanente.</li></ul>
 </div>
 <div class="lesson-section">
  <h3>8. Verificação de aprendizagem</h3>
  <div class="quiz">
   <p><b>1. Uma API responde HTTP 503 temporariamente. Qual abordagem é mais adequada?</b></p>
   <label><input type="radio" name="q20a" value="a"> Repetir indefinidamente até funcionar.</label><br>
   <label><input type="radio" name="q20a" value="b"> Retry limitado, com backoff e timeout.</label><br>
   <label><input type="radio" name="q20a" value="c"> Marcar a task como sucesso.</label><br>
   <button class="btn alt" onclick="checkQuiz('q20a','b','q20af')">Verificar resposta</button><p id="q20af" aria-live="polite"></p>
  </div>
  <div class="quiz">
   <p><b>2. A API retorna 401 porque a credencial está inválida. O que fazer?</b></p>
   <label><input type="radio" name="q20b" value="a"> Aumentar para 20 retries.</label><br>
   <label><input type="radio" name="q20b" value="b"> Repetir a cada segundo.</label><br>
   <label><input type="radio" name="q20b" value="c"> Falhar rapidamente e corrigir a autenticação.</label><br>
   <button class="btn alt" onclick="checkQuiz('q20b','c','q20bf')">Verificar resposta</button><p id="q20bf" aria-live="polite"></p>
  </div>
 </div>
 <div class="panel">
  <h3>Resumo da Aula 20</h3>
  <p>Retries são uma política de recuperação, não uma estratégia para esconder defeitos. Classifique a falha, limite as tentativas, aplique backoff, configure timeouts e garanta que a repetição seja segura. Na próxima aula, o foco será idempotência e execução segura — condição essencial para que retries e backfills não dupliquem dados.</p>
  <p><b>Referências oficiais:</b></p>
  <ul>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/tasks.html" target="_blank" rel="noopener">Tasks, retries, timeouts e exceções — Airflow 3.4.1</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/logging-monitoring/callbacks.html" target="_blank" rel="noopener">Callbacks — Airflow 3.4.1</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/configurations-ref.html" target="_blank" rel="noopener">Configuration Reference — Airflow 3.4.1</a></li>
  </ul>
  <p class="muted">Validação desta entrega: exemplos revisados conforme a documentação 3.4.1 e sintaxe Python verificada. A DAG é didática e ainda precisa ser executada no ambiente Airflow do laboratório para validar dependências, providers e comportamento operacional.</p>
 </div>
</section>
