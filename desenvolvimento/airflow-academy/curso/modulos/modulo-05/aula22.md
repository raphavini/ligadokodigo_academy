<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula22">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 5 • AULA 22</div>
  <h2>Logs e troubleshooting avançado no Apache Airflow 3.x</h2>
  <p>Aprenda a reconstruir o caminho de uma execução, encontrar a origem de falhas e transformar logs em evidências úteis para operação, sem confundir sintomas do Scheduler, Worker, API Server e sistema de destino.</p>
  <div class="lesson-meta"><span>90–110 minutos</span><span>Nível: produção</span><span>Airflow 3.4.1</span><span>Teoria + laboratório</span></div>
 </div>
 <div class="panel">
  <h3>Objetivos de aprendizagem</h3>
  <ul>
   <li>Navegar pelos logs de uma Task Instance e distinguir tentativas, mapeamentos e execuções.</li>
   <li>Interpretar os estados da DAG e da task sem concluir a causa apenas pelo status final.</li>
   <li>Separar logs de task dos logs dos componentes de controle e execução.</li>
   <li>Adicionar contexto útil aos logs Python, evitando mensagens genéricas e dados sensíveis.</li>
   <li>Investigar problemas de importação, agendamento, fila, worker, dependências e integrações.</li>
   <li>Configurar e validar armazenamento remoto de logs em ambientes distribuídos.</li>
   <li>Aplicar um runbook reproduzível para incidentes e registrar evidências.</li>
  </ul>
 </div>
 <div class="lesson-section">
  <h3>1. Diagnosticar começa por identificar a execução exata</h3>
  <p>“A DAG falhou” é uma descrição insuficiente. Para investigar, registre pelo menos <code>dag_id</code>, <code>run_id</code>, <code>task_id</code>, intervalo lógico, número da tentativa (<code>try_number</code>) e, quando houver Dynamic Task Mapping, o <code>map_index</code>. Sem esses identificadores, é fácil abrir o log de outra execução e interpretar a evidência errada.</p>
  <div class="table-wrap"><table><thead><tr><th>Identificador</th><th>O que responde</th><th>Por que importa</th></tr></thead><tbody>
   <tr><td><code>dag_id</code></td><td>Qual workflow?</td><td>Evita confundir DAGs com nomes de tasks semelhantes.</td></tr>
   <tr><td><code>run_id</code></td><td>Qual execução da DAG?</td><td>Diferencia agendamento, execução manual e backfill.</td></tr>
   <tr><td><code>task_id</code></td><td>Qual unidade de trabalho?</td><td>Localiza a Task Instance e seu histórico.</td></tr>
   <tr><td><code>try_number</code></td><td>Qual tentativa?</td><td>Permite comparar a falha original com retries posteriores.</td></tr>
   <tr><td><code>map_index</code></td><td>Qual item mapeado?</td><td>Em tarefas mapeadas, cada índice pode ter resultado e log próprios.</td></tr>
   <tr><td><code>data_interval_start/end</code></td><td>Qual janela de dados?</td><td>Ajuda a detectar problemas de partição, timezone e limites inclusivos/exclusivos.</td></tr>
  </tbody></table></div>
  <p><b>Regra prática:</b> antes de copiar um stack trace para um chamado, confirme a execução e a tentativa exibidas na interface. Uma task pode ter vários logs, um para cada tentativa.</p>
 </div>
 <div class="lesson-section">
  <h3>2. Leia o log da task como uma linha do tempo</h3>
  <p>Abra a DAG Run e selecione a Task Instance que falhou. Inspecione a tentativa mais recente e, em seguida, compare com as anteriores. Procure a primeira mensagem de erro causal, não apenas a última linha do traceback. Mensagens finais como “Task failed” ou “Process exited” podem ser consequência de uma exceção que apareceu muito antes.</p>
  <ol>
   <li>Confirme DAG Run, task, intervalo lógico e tentativa.</li>
   <li>Leia o log desde o início para entender inicialização, contexto e parâmetros.</li>
   <li>Localize o primeiro erro causal: exceção Python, resposta HTTP, erro SQL ou falha de autenticação.</li>
   <li>Leia o traceback completo e identifique o módulo e a linha que originaram a exceção.</li>
   <li>Compare com tentativas anteriores e com tasks upstream/downstream.</li>
   <li>Valide se a task chegou a executar a operação externa ou falhou antes dela.</li>
  </ol>
  <div class="callout"><b>Atenção aos retries:</b> o log de uma tentativa pode terminar com uma falha esperada que leva a retry. Isso não significa necessariamente que a Task Instance terminou em estado <code>failed</code>. Verifique o histórico e o estado final.</div>
 </div>
 <div class="lesson-section">
  <h3>3. Diferencie logs de task e logs dos componentes</h3>
  <p>O Airflow é distribuído. A task log conta o que aconteceu durante a execução de uma tarefa; os logs dos componentes ajudam a explicar por que ela não foi agendada, não foi entregue a um worker ou não conseguiu iniciar.</p>
  <div class="table-wrap"><table><thead><tr><th>Componente / camada</th><th>Investigue quando...</th><th>Pistas típicas</th></tr></thead><tbody>
   <tr><td>DAG Processor / parsing</td><td>A DAG não aparece, não atualiza ou tem erro de importação.</td><td>SyntaxError, ImportError, dependência ausente, exceção no top-level da DAG.</td></tr>
   <tr><td>Scheduler</td><td>A DAG Run existe, mas tasks elegíveis não são agendadas.</td><td>Dependências não satisfeitas, limites de concorrência, pools, executor indisponível.</td></tr>
   <tr><td>Executor / fila</td><td>A task fica aguardando ou não chega ao worker.</td><td>Fila sem consumidor, capacidade esgotada, falha ao submeter execução.</td></tr>
   <tr><td>Worker / processo da task</td><td>A task inicia e falha durante execução.</td><td>Memória, disco, processo encerrado, biblioteca ausente, credenciais ou rede.</td></tr>
   <tr><td>API Server / interface</td><td>A interface ou a consulta de estado apresenta erro.</td><td>Problema de API, autenticação, proxy, conectividade ou configuração.</td></tr>
   <tr><td>Metadata Database</td><td>Há erros de persistência ou comportamento sistêmico.</td><td>Conexões esgotadas, indisponibilidade, migração ou latência do banco.</td></tr>
  </tbody></table></div>
  <p>No Airflow 3, a separação entre componentes e o modelo de execução da task tornam especialmente importante não presumir que todo problema aparece no log da task. Se a task nunca iniciou, talvez não exista um traceback de aplicação para consultar.</p>
 </div>
 <div class="lesson-section">
  <h3>4. Produza logs Python que ajudem a responder “o quê, onde e quanto?”</h3>
  <p>Use o logger da task e mensagens estruturadas com identificadores operacionais. Evite <code>print()</code> como estratégia principal, mensagens vagas e despejo de payloads completos. O exemplo abaixo registra o intervalo lógico e a quantidade processada sem expor credenciais ou dados pessoais.</p>
  <pre><code>from airflow.sdk import dag, task, get_current_context
from datetime import datetime, timezone
import logging

log = logging.getLogger("airflow.task")

@dag(
    dag_id="aula22_logs_contextuais",
    start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    tags=["aula22", "observabilidade"],
)
def logs_contextuais():
    @task
    def processar_lote():
        context = get_current_context()
        ti = context["ti"]
        inicio = context["data_interval_start"]
        fim = context["data_interval_end"]

        log.info(
            "Iniciando processamento dag_id=%s run_id=%s "
            "task_id=%s try_number=%s map_index=%s "
            "interval_start=%s interval_end=%s",
            ti.dag_id,
            ti.run_id,
            ti.task_id,
            ti.try_number,
            ti.map_index,
            inicio.isoformat(),
            fim.isoformat(),
        )

        # Substitua pela chamada real ao sistema de destino.
        registros_processados = 1250
        log.info(
            "Processamento concluído registros=%d",
            registros_processados,
        )
        return registros_processados

    processar_lote()

logs_contextuais()</code></pre>
  <p>O logger do Airflow pode acrescentar metadados de execução ao formato configurado. Ainda assim, registrar explicitamente os identificadores que serão usados em buscas externas facilita correlação com BigQuery, APIs e sistemas de observabilidade.</p>
  <div class="callout"><b>Não registre:</b> tokens, senhas, chaves privadas, cabeçalhos Authorization, connection strings completas, dados pessoais ou payloads sensíveis. Mascarar segredos na UI não torna seguro gravá-los nos logs.</div>
 </div>
 <div class="lesson-section">
  <h3>5. Use exceções e mensagens com intenção operacional</h3>
  <p>Uma mensagem útil informa a operação, o recurso e o identificador não sensível que permite investigar. Preserve o traceback quando a exceção for inesperada. Não capture toda exceção para apenas registrar “erro” e continuar: isso pode transformar falha real em falso sucesso.</p>
  <pre><code>import logging
import requests

log = logging.getLogger("airflow.task")

def consultar_api(url: str) -> dict:
    try:
        response = requests.get(url, timeout=(5, 30))
        response.raise_for_status()
        return response.json()
    except requests.Timeout:
        log.exception("Timeout ao consultar endpoint=%s", url)
        raise
    except requests.HTTPError:
        status = response.status_code
        log.exception(
            "Resposta HTTP inválida endpoint=%s status=%s",
            url,
            status,
        )
        raise</code></pre>
  <p>Em produção, avalie se a URL contém parâmetros sensíveis antes de registrá-la. Para erros conhecidos e permanentes, a aula anterior mostrou como impedir retries desnecessários; para erros transitórios, configure retries limitados e backoff.</p>
 </div>
 <div class="lesson-section">
  <h3>6. Logs remotos: por que são essenciais em ambientes distribuídos?</h3>
  <p>Em uma instalação com workers efêmeros, containers ou múltiplas máquinas, logs locais podem desaparecer quando o worker é substituído. O armazenamento remoto centraliza os arquivos e permite consultá-los após o término do processo, desde que a configuração e as permissões estejam corretas.</p>
  <p>O Airflow oferece configuração de logging remoto por meio do backend e dos parâmetros de logging. Para Google Cloud, o provider Google disponibiliza integração com Google Cloud Storage. O exemplo abaixo ilustra as opções conceituais; os nomes exatos e dependências devem ser conferidos na documentação da versão do provider instalada.</p>
  <pre><code># Exemplo de configuração via ambiente (Airflow + Google provider)
AIRFLOW__LOGGING__REMOTE_LOGGING=True
AIRFLOW__LOGGING__REMOTE_BASE_LOG_FOLDER=gs://meu-bucket-airflow/logs
AIRFLOW__LOGGING__REMOTE_LOG_CONN_ID=airflow_logs_reader

# Instale e fixe uma versão compatível do provider Google.
# Configure uma conexão/identidade dedicada para logs, com privilégio mínimo de leitura e gravação no bucket. Evite reutilizar automaticamente a identidade de workloads de negócio.</code></pre>
  <ul>
   <li>Garanta que a identidade usada pelo componente que grava logs tenha permissão de criação de objetos no bucket.</li>
   <li>Garanta que a interface e os componentes que recuperam logs tenham permissão de leitura.</li>
   <li>Teste a gravação, a leitura posterior e o comportamento quando o objeto remoto ainda não está disponível.</li>
   <li>Defina lifecycle/retention no bucket de acordo com requisitos de auditoria, privacidade e custo.</li>
   <li>Não presuma que habilitar uma variável basta: valide o backend, provider, conexão e versão em todos os componentes.</li>
  </ul>
  <p><b>Cloud Composer:</b> a plataforma gerenciada possui convenções e integração própria de logging. Consulte a documentação específica da versão do Composer antes de sobrescrever configurações internas do ambiente.</p>
 </div>
 <div class="lesson-section">
  <h3>7. Diagnóstico por sintoma: um mapa rápido</h3>
  <div class="table-wrap"><table><thead><tr><th>Sintoma</th><th>Hipóteses iniciais</th><th>Próxima verificação</th></tr></thead><tbody>
   <tr><td>DAG não aparece na UI</td><td>Parsing, arquivo fora do diretório, import error ou DAG inválida.</td><td>Logs do DAG Processor, import errors, caminho e permissões do arquivo.</td></tr>
   <tr><td>DAG Run não é criada</td><td>Schedule, timezone, pausa, timetable ou ausência de intervalo elegível.</td><td>Configuração da DAG, próxima execução e data intervals.</td></tr>
   <tr><td>Task fica em queued</td><td>Executor, fila, worker, capacidade ou comunicação entre componentes.</td><td>Logs do Scheduler/Executor e saúde/capacidade dos workers.</td></tr>
   <tr><td>Task fica em scheduled</td><td>Dependências, pool, limites de concorrência ou slot indisponível.</td><td>Task Instance details, pool slots, concurrency e estados upstream.</td></tr>
   <tr><td>Log não abre</td><td>Arquivo local removido, log remoto inacessível ou configuração divergente.</td><td>Permissões, conexão, bucket, backend e logs do serviço que serve logs.</td></tr>
   <tr><td>Task termina sem traceback útil</td><td>Processo morto, OOM, interrupção externa ou falha de infraestrutura.</td><td>Logs do worker/container, eventos do orquestrador e métricas de memória/disco.</td></tr>
   <tr><td>Task repete sem resolver</td><td>Falha permanente tratada como transitória ou retry sem correção causal.</td><td>Primeiro erro causal, código HTTP/SQL e política de retries.</td></tr>
   <tr><td>Resultado está incorreto, mas task teve sucesso</td><td>Validação ausente, consulta errada, janela temporal ou escrita parcial.</td><td>Logs de negócio, métricas de volume, checks de qualidade e destino.</td></tr>
  </tbody></table></div>
 </div>
 <div class="lesson-section">
  <h3>8. Laboratório: investigar uma task que falha depois de iniciar</h3>
  <p>Crie uma DAG de laboratório que registra contexto, simula falha transitória e conclui após um retry. Depois, use a interface para localizar cada tentativa e comparar os logs.</p>
  <pre><code>from airflow.sdk import dag, task, get_current_context
from datetime import datetime, timezone, timedelta
import logging

log = logging.getLogger("airflow.task")

@dag(
    dag_id="aula22_laboratorio_troubleshooting",
    start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    tags=["aula22", "laboratorio"],
)
def laboratorio_troubleshooting():
    @task(retries=1, retry_delay=timedelta(seconds=10))
    def tarefa_com_falha_controlada():
        context = get_current_context()
        ti = context["ti"]
        log.info(
            "Início run_id=%s try_number=%s map_index=%s",
            ti.run_id,
            ti.try_number,
            ti.map_index,
        )

        # A primeira tentativa falha; a segunda conclui.
        if ti.try_number == 1:
            log.warning("Falha transitória simulada; retry esperado")
            raise RuntimeError("Falha controlada para o laboratório")

        log.info("Retry concluído com sucesso")
        return "ok"

    tarefa_com_falha_controlada()

laboratorio_troubleshooting()</code></pre>
  <h4>Roteiro de execução</h4>
  <ol>
   <li>Publique a DAG e confirme que não há erro de importação.</li>
   <li>Dispare uma execução manual e abra a Task Instance.</li>
   <li>Localize o log da primeira tentativa e identifique a mensagem de falha simulada.</li>
   <li>Abra a tentativa seguinte e confirme que o log mostra o mesmo <code>run_id</code> e um número de tentativa maior.</li>
   <li>Confirme o estado final de sucesso e registre o tempo entre tentativas.</li>
   <li>Repita o exercício removendo o retry e compare o estado final.</li>
  </ol>
  <p><b>Desafio adicional:</b> provoque uma falha antes da task iniciar, por exemplo com um erro de importação em uma cópia da DAG. Compare a evidência disponível no log de parsing com o log da Task Instance. A falha de parsing não é a mesma coisa que uma exceção dentro da task.</p>
 </div>
 <div class="lesson-section">
  <h3>9. Runbook de troubleshooting para produção</h3>
  <ol>
   <li><b>Delimite o impacto:</b> uma task, uma DAG, várias DAGs ou todo o ambiente?</li>
   <li><b>Identifique a execução:</b> capture DAG ID, Run ID, Task ID, intervalo lógico, tentativa e map index.</li>
   <li><b>Determine a camada:</b> parsing, scheduler, executor, worker, API Server, metadata DB ou sistema externo.</li>
   <li><b>Encontre a primeira falha causal:</b> não se limite à mensagem final.</li>
   <li><b>Verifique mudanças recentes:</b> deploy, dependências, configuração, credenciais, IAM, rede e schema.</li>
   <li><b>Avalie segurança de reexecução:</b> confirme idempotência antes de limpar estado ou executar novamente.</li>
   <li><b>Recupere com controle:</b> corrija a causa, reexecute o escopo mínimo e monitore o resultado.</li>
   <li><b>Documente:</b> impacto, causa raiz, evidências, mitigação, prevenção e responsável.</li>
  </ol>
  <div class="callout"><b>Não faça como primeira ação:</b> limpar indiscriminadamente estados de tasks, apagar logs, reiniciar todos os componentes ou aumentar retries. Essas ações podem apagar evidências, ampliar o impacto ou apenas adiar a falha.</div>
 </div>
 <div class="panel">
  <h3>Checklist de observabilidade de logs</h3>
  <ul>
   <li>Os logs incluem contexto suficiente para correlacionar DAG Run, Task Instance e sistema externo?</li>
   <li>As tentativas são distinguíveis e os logs históricos permanecem acessíveis?</li>
   <li>Os logs remotos foram testados com as permissões reais do ambiente?</li>
   <li>Há política de retenção, custo e proteção de dados?</li>
   <li>Erros inesperados preservam traceback e causam falha visível?</li>
   <li>Falhas de parsing e de infraestrutura são monitoradas separadamente das falhas de negócio?</li>
   <li>Existe runbook com responsáveis, impacto, recuperação e comunicação?</li>
  </ul>
 </div>
 <div class="panel">
  <h3>Quiz de fixação</h3>
  <div class="quiz">
   <p><b>1. Uma task permanece em queued e ainda não há log de execução da aplicação. Qual camada deve ser investigada primeiro?</b></p>
   <label><input type="radio" name="q22a" value="a"> A lógica SQL executada dentro da task.</label><br>
   <label><input type="radio" name="q22a" value="b"> Scheduler, executor, fila e disponibilidade dos workers.</label><br>
   <label><input type="radio" name="q22a" value="c"> Apenas o conteúdo do XCom de uma task downstream.</label><br>
   <button class="btn alt" onclick="checkQuiz('q22a','b','q22af')">Verificar resposta</button><p id="q22af" aria-live="polite"></p>
  </div>
  <div class="quiz">
   <p><b>2. Qual conjunto de informações facilita correlacionar um log de task com a execução correta?</b></p>
   <label><input type="radio" name="q22b" value="a"> Somente o nome amigável da DAG.</label><br>
   <label><input type="radio" name="q22b" value="b"> Horário local aproximado e nome do arquivo.</label><br>
   <label><input type="radio" name="q22b" value="c"> dag_id, run_id, task_id, try_number e map_index quando aplicável.</label><br>
   <button class="btn alt" onclick="checkQuiz('q22b','c','q22bf')">Verificar resposta</button><p id="q22bf" aria-live="polite"></p>
  </div>
  <div class="quiz">
   <p><b>3. Em um ambiente com workers efêmeros, qual é a principal vantagem de logs remotos?</b></p>
   <label><input type="radio" name="q22c" value="a"> Tornar as tasks automaticamente mais rápidas.</label><br>
   <label><input type="radio" name="q22c" value="b"> Preservar e centralizar logs mesmo após o worker local desaparecer.</label><br>
   <label><input type="radio" name="q22c" value="c"> Eliminar a necessidade de permissões IAM.</label><br>
   <button class="btn alt" onclick="checkQuiz('q22c','b','q22cf')">Verificar resposta</button><p id="q22cf" aria-live="polite"></p>
  </div>
 </div>
 <div class="panel">
  <h3>Resumo da Aula 22</h3>
  <p>Troubleshooting eficiente começa pela identificação inequívoca da execução e pela leitura da linha do tempo. Os logs de task explicam o que ocorreu durante a execução; os logs dos componentes ajudam a entender problemas de parsing, agendamento, fila, infraestrutura e interface. Registre contexto útil, preserve tracebacks, proteja segredos e centralize logs quando workers forem efêmeros. Em produção, siga um runbook e confirme a segurança de reexecução antes de alterar estados.</p>
  <p><b>Referências oficiais:</b></p>
  <ul>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/logging-monitoring/logging-tasks.html" target="_blank" rel="noopener">Logging for Tasks — Airflow 3.4.1</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/logging-monitoring/index.html" target="_blank" rel="noopener">Logging and Monitoring — Airflow 3.4.1</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/dagfile-processing.html" target="_blank" rel="noopener">DAG File Processing — Airflow 3.4.1</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow-providers-google/stable/logging/gcs.html" target="_blank" rel="noopener">Google Cloud Storage logging — Google provider</a></li>
   <li><a href="https://cloud.google.com/composer/docs/composer-3/cloud-logging" target="_blank" rel="noopener">Cloud Composer 3 — Cloud Logging</a></li>
   <li><a href="https://docs.python.org/3/library/logging.html" target="_blank" rel="noopener">Python logging — documentação oficial</a></li>
  </ul>
  <p class="muted">Validação desta entrega: estrutura HTML, IDs, JavaScript e sintaxe dos exemplos Python foram verificados. Os exemplos são didáticos; configuração de logs remotos depende das versões instaladas do Airflow e dos providers, além das permissões do ambiente. O laboratório deve ser executado em um ambiente Airflow real para validar comportamento operacional.</p>
 </div>
</section>
