<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula14">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 3 • AULA 14</div>
  <h2>XCom em profundidade e padrões de comunicação entre tasks</h2>
  <p>Entenda como tasks isoladas trocam resultados, quando usar retornos automáticos do TaskFlow, como acessar XCom manualmente e por que metadados e ponteiros são melhores do que transportar dados pelo orquestrador.</p>
  <div class="lesson-meta"><span>90 minutos</span><span>Nível: intermediário</span><span>Teoria + laboratório</span><span>Airflow 3.4.1</span></div>
 </div>
 <div class="lesson-layout">
  <article class="lesson-content">
   <h3>1. Objetivos de aprendizagem</h3>
   <ul>
    <li>Explicar o papel do XCom e sua identidade por DAG, task, execução e chave.</li>
    <li>Distinguir retorno automático, <code>XComArg</code>, <code>multiple_outputs</code> e push/pull manual.</li>
    <li>Entender serialização, armazenamento, ciclo de vida e limpeza de XComs em retries.</li>
    <li>Desenhar contratos de comunicação pequenos, explícitos e versionáveis.</li>
    <li>Compartilhar dados grandes por meio de storage/warehouse e trafegar apenas referências.</li>
    <li>Reconhecer quando Variables, Connections, Assets ou armazenamento externo são mais adequados.</li>
    <li>Aplicar o padrão em uma DAG de ingestão para GCS e BigQuery.</li>
   </ul>

   <h3>2. O problema: tasks são isoladas</h3>
   <p>Uma task não deve depender de variáveis Python mantidas na memória por outra task. O Scheduler pode executar cada task em processos, contêineres ou máquinas diferentes; uma task também pode ser reexecutada em outro worker. Portanto, o compartilhamento de memória não é um contrato válido entre tarefas.</p>
   <p>O Airflow oferece XCom (<em>cross-communications</em>) para transportar pequenos valores serializáveis entre tasks de uma mesma DAG Run. Um XCom é associado ao <code>dag_id</code>, <code>task_id</code>, <code>run_id</code> e à <code>key</code>. Não é um mecanismo de fila genérica, cache distribuído ou armazenamento de estado durável do negócio.</p>
   <div class="callout"><b>Regra de ouro</b><p>Use XCom para passar contexto operacional: nomes de tabelas, contagens, status, intervalos, IDs de jobs, URIs e manifestos pequenos. Para DataFrames, arquivos Parquet, CSVs, imagens ou grandes respostas de API, grave o conteúdo em um sistema apropriado e passe somente a referência.</p></div>

   <h3>3. Como o XCom funciona</h3>
   <p>Por padrão, o backend tradicional mantém os valores no banco de metadados do Airflow. O retorno de uma task TaskFlow e o retorno de vários Operators são normalmente publicados na chave <code>return_value</code>, desde que a publicação de XCom esteja habilitada. O consumidor recupera o valor por meio de uma referência TaskFlow ou de um pull explícito.</p>
   <table><thead><tr><th>Elemento</th><th>Significado</th><th>Exemplo</th></tr></thead><tbody>
    <tr><td><code>dag_id</code></td><td>Workflow que produziu o valor.</td><td><code>ingestao_vendas</code></td></tr>
    <tr><td><code>task_id</code></td><td>Task que publicou o valor.</td><td><code>extrair_manifesto</code></td></tr>
    <tr><td><code>run_id</code></td><td>Execução da DAG à qual o valor pertence.</td><td><code>scheduled__...</code></td></tr>
    <tr><td><code>key</code></td><td>Nome lógico do valor publicado.</td><td><code>return_value</code> ou <code>gcs_uri</code></td></tr>
   </tbody></table>
   <p>O XCom é específico da execução da task. Não use uma saída de uma DAG Run como se fosse uma configuração global para a próxima execução. Para configurações compartilhadas entre execuções, prefira parâmetros, Variables ou um sistema de configuração apropriado.</p>

   <h3>4. TaskFlow: retorno automático e XComArg</h3>
   <p>Ao chamar uma função decorada com <code>@task</code> durante a construção da DAG, o código da função não é executado naquele momento. O resultado é um objeto de referência (<code>XComArg</code>). Quando essa referência é usada como argumento de outra task, o Airflow estabelece a dependência e resolve o valor em tempo de execução.</p>
   <pre class="codebox"><code>from airflow.sdk import dag, task
import pendulum

@dag(
    dag_id="xcom_taskflow_basico",
    schedule=None,
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
)
def xcom_taskflow_basico():

    @task
    def extrair_metadados() -&gt; dict:
        # Em um cenário real, a extração grava o arquivo no GCS.
        return {
            "gcs_uri": "gs://lakehouse-bronze/vendas/dt=2025-01-01/part-000.parquet",
            "row_count": 12500,
            "schema_version": 2,
        }

    @task
    def validar_manifesto(manifesto: dict) -&gt; str:
        if manifesto["row_count"] &lt;= 0:
            raise ValueError("A extração não produziu registros")
        if not manifesto["gcs_uri"].startswith("gs://"):
            raise ValueError("URI GCS inválida")
        return manifesto["gcs_uri"]

    @task
    def registrar_carga(gcs_uri: str):
        print(f"Arquivo pronto para processamento: {gcs_uri}")

    manifesto = extrair_metadados()
    uri_validada = validar_manifesto(manifesto)
    registrar_carga(uri_validada)

xcom_taskflow_basico()</code></pre>
   <p>A variável <code>manifesto</code> não contém o dicionário durante o parsing: ela representa a saída futura da task. Essa distinção explica por que não se deve tentar iterar sobre ela, imprimir seu conteúdo ou executar lógica de negócio no escopo global da DAG.</p>

   <h3>5. Múltiplas saídas com multiple_outputs</h3>
   <p>Quando a função retorna um dicionário, <code>multiple_outputs=True</code> permite acessar cada chave como uma saída individual. Sem essa opção, o dicionário inteiro é tratado como um único retorno na chave <code>return_value</code>.</p>
   <pre class="codebox"><code>from airflow.sdk import dag, task
import pendulum

@dag(
    dag_id="xcom_multiplas_saidas",
    schedule=None,
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
)
def xcom_multiplas_saidas():

    @task(multiple_outputs=True)
    def preparar_contexto():
        return {
            "source": "erp",
            "batch_id": "erp-2025-01-01-001",
            "record_count": 850,
        }

    @task
    def auditar(source: str, batch_id: str, record_count: int):
        print(source, batch_id, record_count)

    contexto = preparar_contexto()
    auditar(
        source=contexto["source"],
        batch_id=contexto["batch_id"],
        record_count=contexto["record_count"],
    )

xcom_multiplas_saidas()</code></pre>
   <p>Use nomes de campos estáveis e tipos simples. Um dicionário de metadados bem definido funciona como contrato entre tasks. Se o contrato mudar, considere versionar o manifesto, por exemplo com <code>manifest_version</code>.</p>

   <h3>6. Acesso manual: get_current_context, xcom_push e xcom_pull</h3>
   <p>O acesso manual continua útil ao integrar Operators tradicionais, bibliotecas legadas ou quando o contrato exige uma chave explícita. Em Airflow 3.x, obtenha o contexto de execução dentro da task usando a API do Task SDK.</p>
   <pre class="codebox"><code>from airflow.sdk import dag, task, get_current_context
import pendulum

@dag(
    dag_id="xcom_manual",
    schedule=None,
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
)
def xcom_manual():

    @task
    def publicar_referencia():
        context = get_current_context()
        ti = context["ti"]

        ti.xcom_push(
            key="gcs_uri",
            value="gs://lakehouse-bronze/clientes/dt=2025-01-01/data.parquet",
        )

    @task
    def consumir_referencia():
        context = get_current_context()
        ti = context["ti"]

        uri = ti.xcom_pull(
            task_ids="publicar_referencia",
            key="gcs_uri",
        )
        if not uri:
            raise ValueError("A referência GCS não foi publicada")
        print(f"Consumindo {uri}")

    publicar_referencia() &gt;&gt; consumir_referencia()

xcom_manual()</code></pre>
   <p>Ao usar <code>xcom_pull</code>, informe <code>task_ids</code> explicitamente. Isso evita ambiguidades e diferenças históricas de comportamento entre versões. Para o retorno padrão, a chave é <code>return_value</code>.</p>
   <div class="callout"><b>Quando evitar o acesso manual?</b><p>Se a DAG usa principalmente TaskFlow, prefira retornar o valor e passá-lo como argumento. O estilo declarativo é mais legível, cria dependências automaticamente e reduz acoplamento a nomes de tasks e chaves.</p></div>

   <h3>7. Integração entre TaskFlow e Operators tradicionais</h3>
   <p>Operators tradicionais também podem publicar retorno em XCom. A propriedade <code>.output</code> expõe uma referência à saída padrão; para chaves específicas, use o acesso por índice. Essa referência pode ser passada a uma task TaskFlow ou a um campo de Operator que aceite template.</p>
   <pre class="codebox"><code># Exemplo conceitual: a classe do Operator e o provider precisam
# estar instalados no ambiente da DAG.
from airflow.providers.standard.operators.python import PythonOperator
from airflow.sdk import dag, task
import pendulum

def produzir_identificador():
    return "job-12345"

@dag(
    dag_id="operator_para_taskflow",
    schedule=None,
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
)
def operator_para_taskflow():

    produtor = PythonOperator(
        task_id="produzir_identificador",
        python_callable=produzir_identificador,
    )

    @task
    def acompanhar_job(job_id: str):
        print(f"Acompanhando job {job_id}")

    acompanhar_job(produtor.output)

operator_para_taskflow()</code></pre>
   <p>Confirme sempre a versão e a instalação do provider utilizado. Em Airflow 3.x, Operators padrão vivem no Standard Provider; não assuma que um import histórico esteja disponível apenas porque funcionava em um ambiente antigo.</p>

   <h3>8. Serialização, tamanho e tipos aceitos</h3>
   <p>O valor precisa ser serializável pelo mecanismo configurado no ambiente. Tipos simples como strings, números, booleanos, listas e dicionários com valores compatíveis são escolhas previsíveis. Objetos personalizados exigem um contrato de serialização suportado; classes mutáveis ou dependentes de código local podem criar problemas de compatibilidade entre versões e workers.</p>
   <ul>
    <li><b>Bom:</b> <code>{"gcs_uri": "...", "row_count": 12500}</code>.</li>
    <li><b>Bom:</b> identificador de job remoto, nome de tabela ou partição processada.</li>
    <li><b>Ruim:</b> DataFrame Pandas ou PySpark serializado e armazenado no metadata DB.</li>
    <li><b>Ruim:</b> resposta completa de API com milhões de registros.</li>
    <li><b>Ruim:</b> credenciais, tokens, chaves privadas ou dados pessoais sensíveis.</li>
   </ul>
   <p>Não existe um limite universal de tamanho que torne qualquer payload grande uma boa escolha. O tamanho aceitável depende do backend, da frequência, da serialização, da quantidade de execuções e da pressão no banco de metadados. A decisão arquitetural deve priorizar payloads pequenos e previsíveis.</p>

   <h3>9. O padrão recomendado: dado no storage, referência no XCom</h3>
   <div class="arch">TASK EXTRACT
      │
      ├── grava arquivo Parquet no GCS
      │
      └── XCom: {uri, row_count, schema_version}
                         │
                         ▼
                    TASK VALIDATE
                         │
                  verifica metadados
                         │
                         ▼
                    TASK TRANSFORM
                         │
               lê arquivo diretamente do GCS
                         │
                         ▼
                    TASK LOAD
                         │
                  grava no BigQuery</div>
   <p>O arquivo é transferido diretamente entre os serviços de armazenamento e processamento. O Airflow mantém o controle da ordem, estado, tentativas, logs e metadados necessários para coordenar as etapas. Isso permite que workers diferentes consumam o mesmo artefato sem depender de um disco local compartilhado.</p>
   <table><thead><tr><th>Necessidade</th><th>Onde guardar</th><th>O que passar no XCom</th></tr></thead><tbody>
    <tr><td>Arquivo bruto ou tratado</td><td>GCS</td><td>URI, tamanho, checksum, formato</td></tr>
    <tr><td>Resultado analítico</td><td>BigQuery</td><td>Projeto, dataset, tabela, job ID</td></tr>
    <tr><td>Grande resposta de API</td><td>GCS ou banco de staging</td><td>URI do objeto e paginação concluída</td></tr>
    <tr><td>Configuração global</td><td>Variables/Secrets Backend ou configuração externa</td><td>Em geral, não duplicar no XCom</td></tr>
    <tr><td>Evento de disponibilidade</td><td>Asset e metadados do produtor</td><td>Referência de negócio quando necessária</td></tr>
   </tbody></table>

   <h3>10. Object Storage XCom Backend</h3>
   <p>O Airflow oferece backend de XCom baseado em object storage para ambientes que precisam armazenar valores maiores fora do banco de metadados. Isso não muda o princípio de projeto: XCom continua sendo um canal de comunicação entre tasks, não substitui o desenho de armazenamento dos dados do Lakehouse.</p>
   <p>Antes de habilitar um backend desse tipo, avalie configuração, dependências, permissões, custo, retenção, limpeza de objetos órfãos, observabilidade e compatibilidade com a versão do Airflow. A limpeza de XComs e a remoção dos objetos externos precisam ser consideradas no ciclo de vida; a documentação alerta que alguns caminhos de remoção não acionam o método de purge do backend.</p>
   <div class="callout"><b>Recomendação para o curso</b><p>Nos laboratórios, mantenha o padrão de manifesto pequeno + URI GCS. Estude Object Storage XCom Backend como recurso especializado, não como justificativa para passar DataFrames ou datasets inteiros entre tasks.</p></div>

   <h3>11. Retry, limpeza e idempotência</h3>
   <p>Quando uma task falha e será tentada novamente, os XComs produzidos por uma tentativa anterior daquela task são limpos no início do retry para evitar que uma tentativa posterior consuma um valor antigo como se fosse atual. Portanto, XCom não é mecanismo para salvar progresso parcial entre retries nem para manter estado entre os ciclos de um Sensor.</p>
   <p>O artefato externo pode sobreviver à tentativa, então o processo de escrita deve ser idempotente: use caminhos determinísticos por janela/lote, escrita temporária seguida de publicação atômica quando aplicável, validação de checksum e operações de upsert/overwrite controladas. Não dependa do XCom para provar que um efeito externo foi concluído.</p>

   <h3>12. XCom, Variables, Connections e Assets: escolha certa</h3>
   <table><thead><tr><th>Recurso</th><th>Escopo / finalidade</th><th>Use para</th></tr></thead><tbody>
    <tr><td>XCom</td><td>Task Instance e DAG Run</td><td>Resultados e metadados entre tasks.</td></tr>
    <tr><td>Variable</td><td>Configuração compartilhada do Airflow</td><td>Parâmetros operacionais não sensíveis que variam por ambiente.</td></tr>
    <tr><td>Connection</td><td>Conexão com serviço externo</td><td>Endpoint, tipo de autenticação e credenciais gerenciadas.</td></tr>
    <tr><td>Secrets Backend</td><td>Armazenamento seguro de segredos</td><td>Tokens, senhas e material sensível.</td></tr>
    <tr><td>Asset</td><td>Recurso de dados e dependência orientada a eventos</td><td>Declarar que uma saída de dados foi atualizada e pode liberar consumidores.</td></tr>
    <tr><td>GCS / BigQuery</td><td>Armazenamento e processamento</td><td>Dados reais, arquivos e resultados persistentes.</td></tr>
   </tbody></table>

   <h3>13. Laboratório prático — manifesto de ingestão para GCS</h3>
   <p><b>Cenário:</b> uma task simula a extração de vendas e publica um manifesto pequeno. A etapa seguinte valida o contrato e a etapa final registra a referência que será consumida por um job de transformação. O exercício não transfere o conteúdo do arquivo pelo XCom.</p>
   <p><b>Arquivo sugerido:</b> <code>dags/aula14_manifesto_gcs.py</code>.</p>
   <pre class="codebox"><code>from airflow.sdk import dag, task
from datetime import timedelta
import pendulum

@dag(
    dag_id="aula14_manifesto_gcs",
    schedule=None,
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=2)},
    tags=["airflow-academy", "xcom", "gcs"],
)
def aula14_manifesto_gcs():

    @task
    def extrair_e_gravar() -&gt; dict:
        # Substitua a simulação por uma gravação real no GCS.
        # O arquivo Parquet/JSON deve ser gravado fora do XCom.
        manifesto = {
            "manifest_version": 1,
            "source": "erp_vendas",
            "gcs_uri": (
                "gs://meu-lakehouse/bronze/vendas/"
                "ingestion_date=2025-01-01/lote-001.parquet"
            ),
            "row_count": 12500,
            "format": "parquet",
            "checksum": "sha256:exemplo",
        }
        return manifesto

    @task
    def validar_manifesto(manifesto: dict) -&gt; dict:
        required = {
            "manifest_version", "source", "gcs_uri",
            "row_count", "format", "checksum",
        }
        missing = required - manifesto.keys()
        if missing:
            raise ValueError(f"Campos ausentes: {sorted(missing)}")
        if manifesto["manifest_version"] != 1:
            raise ValueError("Versão de manifesto não suportada")
        if not manifesto["gcs_uri"].startswith("gs://"):
            raise ValueError("O caminho precisa apontar para o GCS")
        if manifesto["row_count"] &lt; 0:
            raise ValueError("row_count não pode ser negativo")
        return manifesto

    @task
    def preparar_transformacao(manifesto: dict):
        # A task real iniciaria um job que lê diretamente do GCS.
        # Retorne apenas identificadores e status do job remoto.
        job = {
            "input_uri": manifesto["gcs_uri"],
            "expected_rows": manifesto["row_count"],
            "status": "READY",
        }
        print(job)

    manifesto = extrair_e_gravar()
    manifesto_validado = validar_manifesto(manifesto)
    preparar_transformacao(manifesto_validado)

aula14_manifesto_gcs()</code></pre>
   <h4>Passo a passo</h4>
   <ol>
    <li>Crie o arquivo da DAG no diretório <code>dags/</code> do ambiente local.</li>
    <li>Adapte o exemplo para que a extração grave um arquivo de teste em um bucket GCS de laboratório, usando autenticação segura.</li>
    <li>Faça a task retornar apenas o manifesto, sem carregar o conteúdo do arquivo.</li>
    <li>Execute a DAG manualmente e inspecione o Graph View e os logs.</li>
    <li>Abra os XComs da task de extração e confira o conteúdo do manifesto.</li>
    <li>Altere o manifesto para remover um campo obrigatório e valide a falha controlada.</li>
    <li>Provoque uma falha transitória e observe o retry; confirme que a escrita externa não duplica nem corrompe o artefato.</li>
    <li>Registre no README o contrato do manifesto e a estratégia de idempotência.</li>
   </ol>

   <h3>14. Exercícios de fixação</h3>
   <ol>
    <li>Por que uma task não deve depender de uma variável Python criada por outra task?</li>
    <li>Qual é a diferença entre retornar um valor em TaskFlow e executar <code>xcom_push</code>?</li>
    <li>O que muda ao habilitar <code>multiple_outputs=True</code> para um retorno em dicionário?</li>
    <li>Por que passar um DataFrame grande por XCom é um antipadrão?</li>
    <li>O que deve ser passado no lugar do arquivo Parquet de 2 GB?</li>
    <li>Por que XCom não deve ser usado para persistir progresso entre retries?</li>
    <li>Em qual situação uma Variable é mais apropriada do que XCom?</li>
   </ol>

   <h3>15. Gabarito comentado</h3>
   <ol>
    <li>Porque tasks podem executar em processos e máquinas diferentes; memória local não é compartilhada nem durável.</li>
    <li>O retorno TaskFlow publica automaticamente o resultado padrão e permite encadeamento com XComArg. Push manual permite publicar uma chave específica usando o contexto da execução.</li>
    <li>As chaves do dicionário ficam disponíveis como saídas individuais; sem a opção, o dicionário é tratado como um único retorno.</li>
    <li>Porque aumenta o tráfego e o consumo do banco/backend de XCom, exige serialização e acopla o orquestrador ao transporte de dados.</li>
    <li>Uma URI do GCS, acompanhada de metadados úteis como contagem, formato, checksum e versão do schema.</li>
    <li>Porque o Airflow limpa XComs da tentativa anterior ao iniciar retry, evitando consumo de valores obsoletos; estado de negócio deve ser persistido fora do XCom.</li>
    <li>Quando o valor é configuração compartilhada entre DAG Runs e tasks, não resultado produzido por uma task em uma execução específica.</li>
   </ol>

   <h3>16. Checklist de conclusão</h3>
   <ul class="checklist">
    <li>Consigo explicar a identidade e o escopo de um XCom.</li>
    <li>Consigo encadear tasks usando retornos TaskFlow e XComArg.</li>
    <li>Sei quando usar <code>multiple_outputs</code>.</li>
    <li>Consigo publicar e recuperar uma chave manualmente pelo contexto.</li>
    <li>Sei diferenciar XCom, Variable, Connection, Secret e Asset.</li>
    <li>Meu XCom contém metadados e referências, não grandes volumes.</li>
    <li>Minha gravação externa é idempotente e segura para retries.</li>
    <li>Inspecionei os valores e os logs de uma execução real no ambiente de laboratório.</li>
   </ul>

   <h3>17. Referências oficiais</h3>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/xcoms.html" target="_blank" rel="noopener">XComs — Apache Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/taskflow.html" target="_blank" rel="noopener">TaskFlow — Apache Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/variables.html" target="_blank" rel="noopener">Variables — Apache Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/connections.html" target="_blank" rel="noopener">Connections — Apache Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/objectstorage.html" target="_blank" rel="noopener">Object Storage — Apache Airflow 3.4.1</a></li>
   </ul>
  </article>
  <aside class="lesson-aside">
   <div class="aside-card"><b>Resumo da aula</b><p>XCom transporta pequenos valores entre tasks de uma DAG Run. TaskFlow automatiza o retorno e a criação de dependências. Para acesso manual, use o contexto e especifique a task de origem.</p></div>
   <div class="aside-card"><b>Conexão com GCP</b><p>Grave arquivos no GCS, processe-os diretamente a partir do storage e use XCom para transmitir URI, contagem, checksum, schema e identificadores de jobs do BigQuery ou Dataproc.</p></div>
   <div class="aside-card"><b>Decisão arquitetural</b><p>Não use XCom como data lake, cache de DataFrames ou mecanismo de estado durável. Backend de object storage é um recurso especializado, não substitui o desenho correto do fluxo de dados.</p></div>
  </aside>
 </div>
</section>
