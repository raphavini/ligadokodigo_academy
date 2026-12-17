<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula30">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 6 • AULA 30 • IDENTIDADE E GOOGLE CLOUD IAM</div>
  <h2>Segurança de Credenciais e Integração com Google Cloud IAM</h2>
  <p>Projete o acesso do Apache Airflow 3.4.1 aos serviços do Google Cloud com identidade de workload, credenciais temporárias e privilégios mínimos. Você vai conectar Airflow a GCS, BigQuery, Dataproc e Secret Manager sem distribuir chaves JSON permanentes entre DAGs, workers, containers e pipelines de CI/CD.</p>
  <div class="lesson-meta"><span>120–150 minutos</span><span>Nível: avançado</span><span>Airflow 3.4.1</span><span>GCP • IAM • Terraform</span></div>
 </div>

 <div class="panel">
  <h3>Objetivos de aprendizagem</h3>
  <ul>
   <li>Modelar identidades humanas, service accounts e identidades federadas para workloads.</li>
   <li>Explicar principals, permissions, roles, recursos e herança de políticas IAM.</li>
   <li>Escolher entre ADC, identidade anexada, impersonation e Workload Identity Federation.</li>
   <li>Configurar o provider Google do Airflow com ADC e <code>impersonation_chain</code>.</li>
   <li>Definir permissões mínimas para GCS, BigQuery, Dataproc e Secret Manager.</li>
   <li>Separar identidade de execução do Airflow, identidade do job e identidade de implantação.</li>
   <li>Usar Terraform para declarar service accounts e bindings com escopo restrito.</li>
   <li>Auditar acessos, testar negações e eliminar credenciais persistentes desnecessárias.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>1. O modelo de identidade: quem está chamando qual serviço?</h3>
  <p>Uma chamada ao BigQuery não é autorizada porque a DAG pertence a determinado time. Ela é autorizada porque a requisição chega ao Google Cloud com uma identidade autenticada e essa identidade possui as permissões necessárias no recurso solicitado.</p>
  <table>
   <thead><tr><th>Conceito</th><th>Significado</th><th>Exemplo</th></tr></thead>
   <tbody>
    <tr><td>Principal</td><td>Identidade à qual uma política pode conceder acesso.</td><td><code>serviceAccount:af-worker@proj.iam.gserviceaccount.com</code></td></tr>
    <tr><td>Permission</td><td>Ação atômica autorizável em um recurso.</td><td><code>storage.objects.get</code></td></tr>
    <tr><td>Role</td><td>Conjunto de permissões.</td><td><code>roles/storage.objectViewer</code></td></tr>
    <tr><td>Resource</td><td>Objeto sobre o qual a política é avaliada.</td><td>Projeto, bucket, dataset, tabela ou secret.</td></tr>
    <tr><td>Policy binding</td><td>Vincula um principal a uma role em determinado escopo.</td><td>Worker SA recebe BigQuery Job User no projeto de execução.</td></tr>
    <tr><td>Credential</td><td>Material ou mecanismo usado para provar a identidade.</td><td>Token OAuth de curta duração emitido por ADC.</td></tr>
   </tbody>
  </table>
  <div class="callout"><b>Princípio fundamental:</b> autenticação responde “quem é você?”; autorização responde “o que essa identidade pode fazer, em qual recurso?”. Ter um token válido não significa ter permissão para ler um bucket ou executar uma query.</div>
  <h4>Herança e escopo</h4>
  <p>Políticas podem ser aplicadas em organização, pasta, projeto e recursos que suportam IAM próprio. Em geral, permissões concedidas em níveis superiores são herdadas pelos recursos descendentes. Por isso, um papel amplo no projeto pode conceder mais acesso do que o necessário mesmo que a DAG só use um dataset.</p>
  <ul>
   <li>Prefira o escopo mais estreito que suporte o caso: bucket, dataset, tabela ou secret individual quando aplicável.</li>
   <li>Não use <code>Owner</code>, <code>Editor</code> ou papéis amplos como atalho para “fazer funcionar”.</li>
   <li>Revise também grupos, bindings herdados, condições IAM e identidades capazes de impersonar a service account.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>2. Identidades para os diferentes tipos de workload</h3>
  <p>Uma arquitetura segura separa a pessoa que administra, o processo que executa o Airflow, o job de dados e o pipeline que implanta infraestrutura. Uma única service account com acesso amplo para tudo cria um grande raio de impacto em caso de comprometimento.</p>
  <table>
   <thead><tr><th>Identidade</th><th>Responsabilidade</th><th>Diretriz</th></tr></thead>
   <tbody>
    <tr><td>Usuário humano</td><td>Desenvolver, operar e investigar.</td><td>Identidade corporativa; acesso temporário e auditável. Não compartilhar credenciais.</td></tr>
    <tr><td>Airflow runtime</td><td>Executar componentes e tarefas do ambiente.</td><td>Service account anexada ao runtime ou identidade federada gerenciada.</td></tr>
    <tr><td>Task/workload</td><td>Executar uma tarefa ou workload específico.</td><td>Quando viável, identidade dedicada ou impersonation para reduzir privilégios.</td></tr>
    <tr><td>Dataproc job/cluster</td><td>Ler entradas, executar processamento e gravar saídas.</td><td>Identidade de execução do cluster/job com permissões de dados próprias.</td></tr>
    <tr><td>CI/CD</td><td>Validar e implantar DAGs/infraestrutura.</td><td>OIDC + Workload Identity Federation; sem chave JSON em secrets do repositório.</td></tr>
   </tbody>
  </table>
  <h4>Airflow no Google Cloud: Composer versus self-managed</h4>
  <ul>
   <li><b>Cloud Composer:</b> o ambiente possui uma service account de execução configurada para o ambiente. Ela é usada por componentes e workloads de acordo com o modelo da versão do Composer. Conceda apenas os papéis documentados e necessários; não confunda a service account do ambiente com service agents gerenciados pelo Google.</li>
   <li><b>Airflow em GCE:</b> anexe uma service account à VM e configure os escopos/serviços necessários. A aplicação deve usar ADC para obter credenciais da identidade anexada, sem arquivo JSON local.</li>
   <li><b>Airflow em GKE:</b> use Workload Identity Federation for GKE para associar identidade Kubernetes a uma identidade Google, evitando distribuir chaves. O binding e a configuração dependem do modo de identidade adotado no cluster.</li>
   <li><b>Airflow fora do GCP:</b> use Workload Identity Federation com o provedor de identidade externo, ou uma federação compatível com o ambiente. Evite chave de service account como solução padrão.</li>
  </ul>
  <div class="note">Não copie papéis de service agent para service accounts de aplicação. Service agents são identidades gerenciadas pelo Google para integrações de serviço; papéis de service agent devem ser concedidos somente às identidades de serviço correspondentes.</div>
 </div>

 <div class="panel">
  <h3>3. ADC: Application Default Credentials</h3>
  <p>ADC é um mecanismo de descoberta de credenciais usado pelas bibliotecas cliente Google. Ele permite que o mesmo código Python funcione em desenvolvimento e em produção, desde que o ambiente forneça a identidade correta.</p>
  <h4>Ordem prática de configuração</h4>
  <ol>
   <li>Em desenvolvimento local, autentique-se com a identidade do desenvolvedor ou configure ADC para testes.</li>
   <li>Em recursos Google Cloud, prefira a service account anexada ao recurso ou a federação suportada pelo serviço.</li>
   <li>Em ambientes externos, configure Workload Identity Federation e forneça a configuração de credenciais federadas ao SDK.</li>
   <li>Conceda à identidade somente os papéis necessários no projeto/recurso de destino.</li>
  </ol>
  <pre><code># Desenvolvimento local: login ADC do usuário
gcloud auth application-default login

# Conferir a conta ativa do gcloud CLI (não é a mesma coisa que ADC)
gcloud auth list

# Conferir configuração ADC local
gcloud auth application-default print-access-token</code></pre>
  <div class="callout"><b>Atenção:</b> <code>gcloud auth login</code> e <code>gcloud auth application-default login</code> configuram contextos distintos. O fato de o comando <code>gcloud</code> funcionar não prova que uma biblioteca Python usada pelo worker está autenticando com a mesma identidade.</div>
  <h4>Chave JSON versus credencial temporária</h4>
  <table>
   <thead><tr><th>Chave JSON de service account</th><th>ADC / credencial temporária</th></tr></thead>
   <tbody>
    <tr><td>Segredo de longa duração que pode ser copiado e reutilizado.</td><td>Credencial obtida pelo ambiente ou emitida por fluxo de identidade.</td></tr>
    <tr><td>Exige armazenamento, distribuição, rotação e revogação do arquivo.</td><td>Reduz a necessidade de material secreto persistente.</td></tr>
    <tr><td>Vazamento pode permitir uso até revogação/expiração operacional da chave.</td><td>Tokens têm duração limitada e podem ser renovados pelo mecanismo de credenciais.</td></tr>
    <tr><td>Evitar sempre que uma alternativa suportada estiver disponível.</td><td>Opção preferencial para workloads em nuvem e federação.</td></tr>
   </tbody>
  </table>
 </div>

 <div class="panel">
  <h3>4. Service Account Impersonation</h3>
  <p>Impersonation permite que uma identidade autenticada obtenha credenciais temporárias para atuar como outra service account. Há duas identidades no fluxo: a identidade de origem e a identidade-alvo. A identidade de origem precisa receber a permissão adequada na service account-alvo.</p>
  <div class="flow">
   <div class="flow-step"><b>1. Identidade de origem</b><br>Runtime do Airflow ou identidade federada.</div>
   <div class="flow-step"><b>2. IAM autoriza impersonation</b><br><code>iam.serviceAccounts.getAccessToken</code> na service account-alvo.</div>
   <div class="flow-step"><b>3. Token temporário</b><br>Credencial curta emitida para a identidade-alvo.</div>
   <div class="flow-step"><b>4. Acesso ao recurso</b><br>As permissões da service account-alvo são avaliadas no GCS/BigQuery etc.</div>
  </div>
  <p>O papel predefinido normalmente associado à geração de tokens é <code>roles/iam.serviceAccountTokenCreator</code>. Conceda-o diretamente na service account-alvo, quando possível, em vez de no projeto inteiro. O grant permite que a origem use as permissões da identidade-alvo; trate-o como uma delegação de privilégio relevante.</p>
  <pre><code># Exemplo: permitir que a identidade do Airflow impersonifique
# somente a service account destinada ao pipeline de vendas.
gcloud iam service-accounts add-iam-policy-binding \
  af-sales-job@analytics-prod.iam.gserviceaccount.com \
  --member="serviceAccount:af-runtime@orchestration-prod.iam.gserviceaccount.com" \
  --role="roles/iam.serviceAccountTokenCreator"</code></pre>
  <p class="note">O exemplo pressupõe que as APIs necessárias estejam habilitadas e que quem executa o comando tenha permissão para alterar a política da service account. Em cadeias de impersonation, cada identidade intermediária deve autorizar a identidade imediatamente anterior.</p>
  <h4>Configurar a conexão do provider Google</h4>
  <p>O provider Google aceita ADC e também permite especificar uma <code>impersonation_chain</code> na Connection. A cadeia pode ser uma service account ou uma lista ordenada de identidades, conforme a configuração documentada do provider.</p>
  <pre><code># Exemplo de configuração não secreta da Connection
AIRFLOW_CONN_GOOGLE_CLOUD_DEFAULT='{
  "conn_type": "google_cloud_platform",
  "extra": {
    "project": "analytics-prod",
    "impersonation_chain": "af-sales-job@analytics-prod.iam.gserviceaccount.com"
  }
}'</code></pre>
  <p>O exemplo pressupõe que o ambiente do Airflow já tenha ADC válido para a identidade de origem e que ela possa impersonar a conta de destino. Não inclua <code>keyfile_dict</code> ou chave privada se a identidade gerenciada/federada for suficiente.</p>
  <pre><code>from airflow.providers.google.cloud.hooks.bigquery import BigQueryHook

def get_sales_client():
    hook = BigQueryHook(
        gcp_conn_id="google_cloud_default",
        use_legacy_sql=False,
    )
    return hook.get_client()</code></pre>
  <p class="note">O hook usa a Connection e o provider Google instalados no ambiente. A Connection não concede IAM: ela apenas informa como obter credenciais. O acesso efetivo depende dos bindings atribuídos à identidade que assina a requisição.</p>
 </div>

 <div class="panel">
  <h3>5. Workload Identity Federation: CI/CD sem chave JSON</h3>
  <p>Workload Identity Federation (WIF) permite que uma identidade externa, como um job do GitHub Actions, seja reconhecida pelo Google Cloud por meio de um provedor de identidade confiável. O workload troca um token externo por credenciais Google temporárias; opcionalmente, impersona uma service account dedicada.</p>
  <div class="flow">
   <div class="flow-step"><b>GitHub Actions</b><br>Job emite token OIDC com claims do repositório, branch e workflow.</div>
   <div class="flow-step"><b>Workload Identity Pool</b><br>Google valida emissor, audience e atributos mapeados.</div>
   <div class="flow-step"><b>Service Account</b><br>Identidade federada recebe autorização para impersonar uma conta dedicada.</div>
   <div class="flow-step"><b>GCP</b><br>Deploy executa com credenciais curtas e permissões delimitadas.</div>
  </div>
  <p>O mapeamento e as condições do provedor devem restringir o acesso ao repositório e às referências esperadas. Não confie apenas em um nome de branch escrito em texto livre: valide claims como organização, repositório, branch, ambiente e workflow conforme a estratégia de segurança do projeto.</p>
  <h4>Exemplo conceitual de GitHub Actions</h4>
  <pre><code>permissions:
  contents: read
  id-token: write

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - id: auth
        uses: google-github-actions/auth@v2
        with:
          workload_identity_provider: projects/123456789/locations/global/workloadIdentityPools/github-pool/providers/github
          service_account: airflow-deployer@platform-prod.iam.gserviceaccount.com

      - name: Deploy
        run: |
          gcloud storage ls gs://airflow-dags-prod/</code></pre>
  <p class="note">É um fragmento didático: substitua o identificador do provider e a service account pelos recursos reais. O provider deve confiar no issuer OIDC correto, validar audience/claims e ter um binding WIF restrito. A service account de deploy não deve receber automaticamente os privilégios de execução das DAGs.</p>
  <h4>Separar implantação de execução</h4>
  <ul>
   <li><code>af-deployer</code>: publica DAGs e configurações no destino autorizado; não precisa ler dados de produção.</li>
   <li><code>af-runtime</code>: identidade usada pelo ambiente Airflow; não precisa administrar IAM ou criar service accounts.</li>
   <li><code>af-sales-job</code>: acessa somente os dados necessários ao pipeline de vendas.</li>
   <li><code>af-dataproc-job</code>: identidade do workload Dataproc com acesso restrito a entradas, saídas e logs.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>6. Matriz de privilégios mínimos para os serviços de dados</h3>
  <p>A tabela é um ponto de partida para desenhar permissões, não uma receita universal. Operações exatas, APIs utilizadas, modo de execução e recursos de apoio podem exigir permissões adicionais. Valide o conjunto com logs de auditoria e testes de permissão.</p>
  <table>
   <thead><tr><th>Serviço / tarefa</th><th>Papéis comuns a avaliar</th><th>Escopo recomendado</th><th>Cuidados</th></tr></thead>
   <tbody>
    <tr><td>GCS — ler objetos</td><td><code>roles/storage.objectViewer</code></td><td>Bucket de origem.</td><td>Inclui leitura/listagem de objetos; não permite gravar.</td></tr>
    <tr><td>GCS — criar objetos</td><td><code>roles/storage.objectCreator</code></td><td>Bucket de destino.</td><td>Não equivale a permissão geral de leitura, exclusão ou substituição de objetos.</td></tr>
    <tr><td>GCS — atualizar/excluir</td><td>Avaliar <code>roles/storage.objectUser</code> ou papel customizado conforme operações.</td><td>Bucket específico.</td><td>Evite <code>objectAdmin</code> se a tarefa não precisa administrar todos os objetos.</td></tr>
    <tr><td>BigQuery — enviar jobs</td><td><code>roles/bigquery.jobUser</code></td><td>Projeto onde os jobs são executados.</td><td>Separar permissão de execução da permissão de leitura/escrita dos dados.</td></tr>
    <tr><td>BigQuery — ler dados</td><td><code>roles/bigquery.dataViewer</code></td><td>Dataset ou tabela necessária.</td><td>Evite conceder no projeto inteiro se apenas um dataset for necessário.</td></tr>
    <tr><td>BigQuery — gravar dados</td><td><code>roles/bigquery.dataEditor</code></td><td>Dataset de staging/target.</td><td>Considere custom role e separação entre staging e camada Gold.</td></tr>
    <tr><td>Secret Manager — ler segredo</td><td><code>roles/secretmanager.secretAccessor</code></td><td>Secret individual.</td><td>Não conceda acesso de leitura a todos os secrets do projeto sem justificativa.</td></tr>
    <tr><td>Dataproc — submeter job</td><td>Papéis Dataproc adequados à API/operação; avaliar papel de job submitter e permissões de uso de cluster.</td><td>Cluster/região/projeto necessários.</td><td>Separar quem submete do service account que executa o job; considerar GCS, logs e rede.</td></tr>
   </tbody>
  </table>
  <div class="callout"><b>BigQuery exige duas dimensões:</b> a identidade pode precisar de <code>bigquery.jobs.create</code> no projeto de execução e de permissões de dados no dataset/tabela consultado. Dar apenas BigQuery Job User não libera leitura dos dados; dar apenas Data Viewer não garante que a identidade possa criar jobs.</div>
  <h4>Secret Manager por segredo</h4>
  <pre><code>gcloud secrets add-iam-policy-binding sales-api-token \
  --project=security-prod \
  --member="serviceAccount:af-runtime@orchestration-prod.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"</code></pre>
  <p>Se apenas uma tarefa precisa ler o token, prefira que a identidade que executa essa tarefa seja a única autorizada. Lembre-se de que o runtime pode ter acesso indireto por meio de impersonation ou execução de código sob outra identidade.</p>
 </div>

 <div class="panel">
  <h3>7. Terraform: declarar identidades e permissões com escopo explícito</h3>
  <p>Infraestrutura como código permite revisar alterações de IAM, reproduzir ambientes e detectar privilégios excessivos em pull requests. Prefira recursos <code>_iam_member</code> quando deseja gerenciar um binding específico sem substituir toda a política do recurso.</p>
  <pre><code>resource "google_service_account" "airflow_runtime" {
  project      = var.orchestration_project_id
  account_id   = "af-runtime"
  display_name = "Airflow runtime"
}

resource "google_service_account" "sales_job" {
  project      = var.analytics_project_id
  account_id   = "af-sales-job"
  display_name = "Sales pipeline workload"
}

# A identidade do runtime pode impersonar somente a identidade do job.
resource "google_service_account_iam_member" "runtime_can_impersonate_sales" {
  service_account_id = google_service_account.sales_job.name
  role               = "roles/iam.serviceAccountTokenCreator"
  member             = "serviceAccount:${google_service_account.airflow_runtime.email}"
}

# Permitir criação de jobs no projeto de analytics.
resource "google_project_iam_member" "sales_job_bq_job_user" {
  project = var.analytics_project_id
  role    = "roles/bigquery.jobUser"
  member  = "serviceAccount:${google_service_account.sales_job.email}"
}

# Leitura limitada ao dataset necessário.
resource "google_bigquery_dataset_iam_member" "sales_job_dataset_reader" {
  project    = var.analytics_project_id
  dataset_id = google_bigquery_dataset.sales_raw.dataset_id
  role       = "roles/bigquery.dataViewer"
  member     = "serviceAccount:${google_service_account.sales_job.email}"
}

# Acesso a um único segredo.
resource "google_secret_manager_secret_iam_member" "runtime_secret_reader" {
  project   = var.security_project_id
  secret_id = google_secret_manager_secret.sales_api_token.secret_id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.airflow_runtime.email}"
}</code></pre>
  <p class="note">O HCL é um exemplo de desenho. Declare os recursos de dataset e secret, providers e variáveis correspondentes; confirme que os IDs e projetos são coerentes. Para GCS, use <code>google_storage_bucket_iam_member</code> no bucket específico. Não crie chaves de service account via Terraform como parte do fluxo padrão.</p>
  <h4>Exemplo de GCS por bucket</h4>
  <pre><code>resource "google_storage_bucket_iam_member" "sales_job_reads_bronze" {
  bucket = google_storage_bucket.bronze.name
  role   = "roles/storage.objectViewer"
  member = "serviceAccount:${google_service_account.sales_job.email}"
}

resource "google_storage_bucket_iam_member" "sales_job_writes_silver" {
  bucket = google_storage_bucket.silver.name
  role   = "roles/storage.objectCreator"
  member = "serviceAccount:${google_service_account.sales_job.email}"
}</code></pre>
  <p>Se o processo precisa substituir ou excluir objetos, valide a necessidade real e conceda a permissão correspondente conscientemente. <code>objectCreator</code> não é sinônimo de acesso completo ao bucket.</p>
 </div>

 <div class="panel">
  <h3>8. DAG de referência: GCS → BigQuery usando a identidade do job</h3>
  <p>O exemplo abaixo mostra o desenho da autenticação: a Connection <code>google_cloud_default</code> usa ADC da identidade de origem e impersona a service account <code>af-sales-job</code>. O worker não recebe uma chave JSON. A DAG coordena; os dados permanecem em GCS e BigQuery.</p>
  <pre><code>from datetime import datetime

from airflow.sdk import DAG
from airflow.providers.google.cloud.operators.bigquery import (
    BigQueryInsertJobOperator,
)
from airflow.providers.google.cloud.transfers.gcs_to_bigquery import (
    GCSToBigQueryOperator,
)

with DAG(
    dag_id="sales_bronze_to_silver_secure",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["security", "gcp", "iam"],
) as dag:

    load_bronze = GCSToBigQueryOperator(
        task_id="load_bronze",
        bucket="company-bronze-prod",
        source_objects=["sales/dt={{ ds }}/part-*.parquet"],
        destination_project_dataset_table=(
            "analytics-prod.staging.sales_{{ ds_nodash }}"
        ),
        source_format="PARQUET",
        write_disposition="WRITE_TRUNCATE",
        autodetect=True,
        gcp_conn_id="google_cloud_default",
    )

    merge_silver = BigQueryInsertJobOperator(
        task_id="merge_silver",
        gcp_conn_id="google_cloud_default",
        configuration={
            "query": {
                "query": """
                    MERGE `analytics-prod.silver.sales` T
                    USING `analytics-prod.staging.sales_{{ ds_nodash }}` S
                    ON T.order_id = S.order_id
                    WHEN MATCHED THEN UPDATE SET
                      amount = S.amount,
                      updated_at = CURRENT_TIMESTAMP()
                    WHEN NOT MATCHED THEN
                      INSERT (order_id, amount, updated_at)
                      VALUES (S.order_id, S.amount, CURRENT_TIMESTAMP())
                """,
                "useLegacySql": False,
            }
        },
    )

    load_bronze >> merge_silver</code></pre>
  <div class="note">Exemplo de referência didático: confirme os parâmetros e o comportamento dos operadores com a versão do provider Google instalada; o SQL pressupõe uma tabela staging criada para a partição lógica e colunas compatíveis. A DAG não declara IAM: a identidade que chega ao GCP deve ter leitura no bucket, criação de job no projeto e permissões de dados nos datasets envolvidos.</div>
  <h4>O que precisa estar concedido?</h4>
  <ol>
   <li>A identidade de origem do Airflow pode impersonar <code>af-sales-job</code> na própria service account-alvo.</li>
   <li><code>af-sales-job</code> pode ler os objetos no bucket Bronze.</li>
   <li><code>af-sales-job</code> pode criar BigQuery jobs no projeto de execução.</li>
   <li><code>af-sales-job</code> pode gravar na área staging e ler/escrever no dataset Silver conforme a operação MERGE.</li>
   <li>A identidade de runtime só lê secrets se houver necessidade concreta, como a configuração do Secrets Backend.</li>
  </ol>
 </div>

 <div class="panel">
  <h3>9. Dataproc: identidade de submissão não é identidade de execução</h3>
  <p>Ao orquestrar Dataproc, há pelo menos dois contextos de autorização: a identidade que chama a API para criar/submeter o job e a service account usada pelos recursos de computação para executar o processamento. Em ambientes gerenciados, há ainda service agents do Google.</p>
  <ul>
   <li>O Airflow precisa de permissões para a operação Dataproc específica: consultar cluster, submeter job ou acompanhar estado.</li>
   <li>A identidade de execução do cluster/job precisa ler os dados de entrada, gravar os resultados e acessar os recursos operacionais exigidos.</li>
   <li>O service agent do Dataproc deve manter os papéis gerenciados/documentados para o serviço; não o substitua pela service account da DAG.</li>
   <li>Evite que o worker do Airflow tenha permissão ampla de administração de clusters se só precisa submeter jobs a um cluster preexistente.</li>
   <li>Planeje logs, staging bucket, rede, imagens e artefatos como recursos com políticas próprias.</li>
  </ul>
  <div class="callout"><b>Armadilha comum:</b> “O Airflow consegue criar o cluster” não significa que o processo Spark consiga ler o bucket. A chamada de controle e a execução do workload são identidades e permissões diferentes.</div>
 </div>

 <div class="panel">
  <h3>10. Auditoria, diagnóstico e proteção contra escalada de privilégio</h3>
  <h4>Trilha de auditoria</h4>
  <ul>
   <li>Use Cloud Audit Logs para investigar quem acessou ou alterou recursos, políticas IAM e service accounts. Verifique a categoria de log aplicável: Admin Activity, Data Access ou System Event.</li>
   <li>Em impersonation, logs podem registrar a identidade de origem e a service account representada; preserve essa trilha ao analisar incidentes.</li>
   <li>Use Policy Troubleshooter para investigar por que um principal tem ou não determinada permissão.</li>
   <li>Use IAM Policy Analyzer para entender bindings efetivos e caminhos de acesso.</li>
   <li>Use IAM Recommender como sinal para revisão de privilégios, não como substituto de análise de impacto.</li>
  </ul>
  <h4>Controles organizacionais</h4>
  <ul>
   <li>Considere políticas organizacionais que restrinjam criação e upload de chaves de service account quando compatível com a operação.</li>
   <li>Monitore chaves existentes, datas de criação e uso; elimine chaves não utilizadas após validar dependências.</li>
   <li>Proteja a capacidade de anexar service accounts a recursos (<code>iam.serviceAccounts.actAs</code>) e de impersoná-las.</li>
   <li>Use IAM Conditions quando precisar restringir concessões por atributos/condições suportadas e bem testadas.</li>
   <li>Não coloque secrets em logs, variáveis de ambiente expostas em diagnósticos, XCom, argumentos de linha de comando ou metadados de execução.</li>
  </ul>
  <h4>Diagnóstico rápido de falhas</h4>
  <table>
   <thead><tr><th>Sintoma</th><th>Hipótese</th><th>Verificação</th></tr></thead>
   <tbody>
    <tr><td><code>403 Permission denied</code> no BigQuery</td><td>Falta jobUser no projeto ou permissão de dados no dataset/tabela.</td><td>Identifique principal efetivo, projeto do job e dataset acessado.</td></tr>
    <tr><td>Falha ao impersonar</td><td>Origem sem <code>getAccessToken</code> na conta-alvo ou cadeia incorreta.</td><td>Revise binding na service account e a ordem da cadeia.</td></tr>
    <tr><td>GCS 403 ao ler objeto</td><td>Permissão ausente no bucket, objeto em outro projeto ou principal diferente do esperado.</td><td>Verifique URI, bucket policy, identidade e herança.</td></tr>
    <tr><td>Secret Manager 403</td><td>Accessor ausente no secret ou backend usa outra identidade.</td><td>Confirme principal que faz a leitura e escopo do binding.</td></tr>
    <tr><td>Funciona local, falha no worker</td><td>ADC local do desenvolvedor não existe no ambiente de execução.</td><td>Inspecione identidade anexada/federada no worker; não copie credenciais pessoais.</td></tr>
   </tbody>
  </table>
 </div>

 <div class="panel">
  <h3>11. Laboratório prático — Airflow seguro em um Lakehouse GCP</h3>
  <p><b>Objetivo:</b> configurar duas identidades separadas e provar que o pipeline consegue ler Bronze e gravar Silver, mas não consegue acessar recursos fora do escopo autorizado.</p>
  <h4>Cenário</h4>
  <ul>
   <li>Projeto de orquestração: <code>orchestration-prod</code>.</li>
   <li>Projeto analítico: <code>analytics-prod</code>.</li>
   <li>Bucket Bronze: <code>company-bronze-prod</code>.</li>
   <li>Bucket Silver: <code>company-silver-prod</code>.</li>
   <li>Dataset staging e dataset Silver no BigQuery.</li>
   <li>Service accounts: <code>af-runtime</code> e <code>af-sales-job</code>.</li>
  </ul>
  <h4>Etapa A — criar identidades</h4>
  <pre><code>gcloud iam service-accounts create af-runtime \
  --project=orchestration-prod

gcloud iam service-accounts create af-sales-job \
  --project=analytics-prod</code></pre>
  <h4>Etapa B — autorizar impersonation no alvo</h4>
  <pre><code>gcloud iam service-accounts add-iam-policy-binding \
  af-sales-job@analytics-prod.iam.gserviceaccount.com \
  --project=analytics-prod \
  --member="serviceAccount:af-runtime@orchestration-prod.iam.gserviceaccount.com" \
  --role="roles/iam.serviceAccountTokenCreator"</code></pre>
  <h4>Etapa C — conceder acesso aos dados</h4>
  <pre><code># Job pode ler somente o bucket Bronze.
gcloud storage buckets add-iam-policy-binding \
  gs://company-bronze-prod \
  --member="serviceAccount:af-sales-job@analytics-prod.iam.gserviceaccount.com" \
  --role="roles/storage.objectViewer"

# Job pode gravar objetos no bucket Silver.
gcloud storage buckets add-iam-policy-binding \
  gs://company-silver-prod \
  --member="serviceAccount:af-sales-job@analytics-prod.iam.gserviceaccount.com" \
  --role="roles/storage.objectCreator"

# Job pode criar jobs no projeto de analytics.
gcloud projects add-iam-policy-binding analytics-prod \
  --member="serviceAccount:af-sales-job@analytics-prod.iam.gserviceaccount.com" \
  --role="roles/bigquery.jobUser"</code></pre>
  <p class="note">Conceda também as permissões de dados necessárias nos datasets staging e Silver. O comando de BigQuery Job User sozinho não libera leitura ou escrita de tabelas.</p>
  <h4>Etapa D — validar o acesso esperado e o negado</h4>
  <ol>
   <li>Configure a Connection Google Cloud para usar ADC e impersonar <code>af-sales-job</code>.</li>
   <li>Execute uma tarefa que leia um objeto de Bronze e confirme o resultado.</li>
   <li>Execute uma tarefa que tente ler um bucket confidencial não autorizado: ela deve falhar com negação de permissão.</li>
   <li>Execute uma query no dataset permitido e valide a saída.</li>
   <li>Tente ler um dataset fora do escopo: a negação deve ocorrer.</li>
   <li>Consulte os logs de auditoria e confirme as identidades de origem e alvo.</li>
   <li>Remova os grants temporários do laboratório e registre a evidência do teste.</li>
  </ol>
  <div class="callout"><b>Critério de sucesso:</b> sucesso não é “tudo funciona”. Sucesso é a tarefa autorizada funcionar e a tarefa fora do escopo falhar de forma previsível, com evidência auditável.</div>
 </div>

 <div class="panel">
  <h3>12. Exercícios e gabarito comentado</h3>
  <details><summary><b>Exercício 1 — ADC local funciona, worker recebe 403</b></summary>
   <p><b>Situação:</b> o desenvolvedor executa a DAG localmente e acessa BigQuery, mas o worker em produção falha com 403. Qual é o primeiro diagnóstico?</p>
   <p><b>Resposta esperada:</b> não presumir que o worker usa a identidade local do desenvolvedor. Identificar o principal efetivo no worker, verificar ADC/identidade anexada, eventual impersonation e os papéis no projeto do job e dataset. Corrigir IAM na identidade certa, não copiar o JSON do desenvolvedor.</p>
  </details>
  <details><summary><b>Exercício 2 — uma única service account para tudo</b></summary>
   <p><b>Situação:</b> a mesma conta implanta DAGs, lê todos os buckets, administra IAM e executa Dataproc. Quais são os riscos e a refatoração?</p>
   <p><b>Resposta esperada:</b> raio de impacto elevado e possibilidade de escalada de privilégio. Separar deployer, runtime, workload de dados e identidade de execução Dataproc; conceder permissões por recurso e operação; remover papéis amplos; proteger a capacidade de impersonar e anexar contas.</p>
  </details>
  <details><summary><b>Exercício 3 — BigQuery 403</b></summary>
   <p><b>Situação:</b> a conta tem BigQuery Job User no projeto, mas não consegue consultar a tabela.</p>
   <p><b>Resposta esperada:</b> Job User autoriza criação de jobs, não concede leitura dos dados. Conceder Data Viewer ou papel customizado no dataset/tabela necessário e validar também permissões de escrita se houver MERGE.</p>
  </details>
  <details><summary><b>Exercício 4 — GitHub Actions</b></summary>
   <p><b>Situação:</b> um repositório guarda uma chave JSON de deploy nos secrets. Como eliminar esse padrão?</p>
   <p><b>Resposta esperada:</b> configurar OIDC no GitHub, Workload Identity Pool/Provider com validação de claims e audience, binding restrito para uma service account deployer e permissões mínimas. Remover a chave antiga após migrar e verificar logs.</p>
  </details>
  <details><summary><b>Exercício 5 — Secret Manager</b></summary>
   <p><b>Situação:</b> todas as DAGs podem ler todos os secrets do projeto. Como reduzir o escopo?</p>
   <p><b>Resposta esperada:</b> revisar qual componente realmente consulta o secret; conceder Secret Accessor no recurso individual quando possível; separar identidade de runtime e de tarefa; verificar acesso indireto via impersonation e código executado.</p>
  </details>
 </div>

 <div class="panel quiz">
  <h3>13. Quiz — avaliação da aula 30</h3>
  <p>Escolha uma alternativa por questão e confira seu entendimento.</p>
  <div class="question"><b>1. O que ADC representa?</b>
   <label><input type="radio" name="q30a" value="a"> Um papel IAM que concede acesso total ao projeto.</label>
   <label><input type="radio" name="q30a" value="b"> Um mecanismo de descoberta de credenciais usado pelas bibliotecas Google.</label>
   <label><input type="radio" name="q30a" value="c"> Um arquivo JSON obrigatório em todo worker.</label>
   <button class="btn" type="button" onclick="checkA30('q30a','b','r30a')">Verificar</button><p class="result" id="r30a"></p>
  </div>
  <div class="question"><b>2. Qual permissão está associada à geração de token para impersonar uma service account?</b>
   <label><input type="radio" name="q30b" value="a"> <code>storage.objects.create</code></label>
   <label><input type="radio" name="q30b" value="b"> <code>iam.serviceAccounts.getAccessToken</code></label>
   <label><input type="radio" name="q30b" value="c"> <code>bigquery.tables.getData</code></label>
   <button class="btn" type="button" onclick="checkA30('q30b','b','r30b')">Verificar</button><p class="result" id="r30b"></p>
  </div>
  <div class="question"><b>3. Qual é a principal vantagem de Workload Identity Federation em CI/CD?</b>
   <label><input type="radio" name="q30c" value="a"> Elimina a necessidade de políticas IAM.</label>
   <label><input type="radio" name="q30c" value="b"> Permite usar credenciais temporárias baseadas em identidade federada, evitando chave JSON persistente.</label>
   <label><input type="radio" name="q30c" value="c"> Concede Owner automaticamente à pipeline.</label>
   <button class="btn" type="button" onclick="checkA30('q30c','b','r30c')">Verificar</button><p class="result" id="r30c"></p>
  </div>
  <div class="question"><b>4. BigQuery Job User, isoladamente, permite ler qualquer tabela do projeto?</b>
   <label><input type="radio" name="q30d" value="a"> Sim, porque autoriza jobs.</label>
   <label><input type="radio" name="q30d" value="b"> Não. A permissão de dados precisa ser concedida separadamente no escopo apropriado.</label>
   <label><input type="radio" name="q30d" value="c"> Sim, mas somente em tabelas particionadas.</label>
   <button class="btn" type="button" onclick="checkA30('q30d','b','r30d')">Verificar</button><p class="result" id="r30d"></p>
  </div>
  <div class="question"><b>5. Onde conceder Token Creator para uma cadeia simples de impersonation?</b>
   <label><input type="radio" name="q30e" value="a"> Na service account-alvo, para a identidade de origem, no menor escopo possível.</label>
   <label><input type="radio" name="q30e" value="b"> Sempre na organização inteira.</label>
   <label><input type="radio" name="q30e" value="c"> No bucket de dados.</label>
   <button class="btn" type="button" onclick="checkA30('q30e','a','r30e')">Verificar</button><p class="result" id="r30e"></p>
  </div>
  <div class="question"><b>6. Quem precisa de permissão para ler os objetos de entrada de um job Dataproc?</b>
   <label><input type="radio" name="q30f" value="a"> Necessariamente apenas a identidade que submeteu o job.</label>
   <label><input type="radio" name="q30f" value="b"> A identidade efetivamente usada pelo workload/cluster para acessar os objetos.</label>
   <label><input type="radio" name="q30f" value="c"> Qualquer usuário que tenha acesso à UI do Airflow.</label>
   <button class="btn" type="button" onclick="checkA30('q30f','b','r30f')">Verificar</button><p class="result" id="r30f"></p>
  </div>
  <div class="question"><b>7. Qual é o melhor critério para considerar o laboratório seguro?</b>
   <label><input type="radio" name="q30g" value="a"> Todas as operações, inclusive as não previstas, funcionam.</label>
   <label><input type="radio" name="q30g" value="b"> A operação autorizada funciona e as operações fora do escopo são negadas e auditáveis.</label>
   <label><input type="radio" name="q30g" value="c"> A service account tem Editor para evitar erros.</label>
   <button class="btn" type="button" onclick="checkA30('q30g','b','r30g')">Verificar</button><p class="result" id="r30g"></p>
  </div>
 </div>

 <div class="panel">
  <h3>14. Checklist de produção</h3>
  <ul class="checklist">
   <li>Identidades humanas, runtime, deploy e workloads estão separadas.</li>
   <li>ADC ou federação substitui chaves JSON persistentes sempre que suportado.</li>
   <li>Impersonation é concedida na service account-alvo e para principals específicos.</li>
   <li>Bindings IAM usam o menor escopo possível e não dependem de Owner/Editor.</li>
   <li>BigQuery job permissions e data permissions foram avaliadas separadamente.</li>
   <li>GCS read/write/delete estão separados conforme a necessidade real.</li>
   <li>Secret Accessor está limitado aos secrets necessários.</li>
   <li>Dataproc submitter, workload identity e service agents não foram confundidos.</li>
   <li>WIF valida issuer, audience e claims do workload externo.</li>
   <li>Cloud Audit Logs e ferramentas de troubleshooting estão disponíveis.</li>
   <li>Testes positivos e negativos foram executados com evidências registradas.</li>
   <li>Chaves antigas foram inventariadas, rotacionadas e revogadas após migração.</li>
  </ul>
  <div class="callout"><b>Próxima aula:</b> Aula 31 — Segurança de DAGs, Workers e Execução de Código. Vamos proteger o código executado, o isolamento entre workloads, imagens, dependências, containers, pools e o ambiente de execução.</div>
 </div>

 <div class="panel">
  <h3>15. Referências oficiais</h3>
  <ul>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/" target="_blank" rel="noopener">Apache Airflow 3.4.1 — documentação oficial</a>.</li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow-providers-google/stable/connections/gcp.html" target="_blank" rel="noopener">Google Cloud Connection — Google provider</a>.</li>
   <li><a href="https://cloud.google.com/iam/docs/service-account-impersonation" target="_blank" rel="noopener">Google Cloud IAM — Service account impersonation</a>.</li>
   <li><a href="https://cloud.google.com/iam/docs/service-account-permissions" target="_blank" rel="noopener">Google Cloud IAM — Roles for service account authentication</a>.</li>
   <li><a href="https://cloud.google.com/iam/docs/workload-identity-federation" target="_blank" rel="noopener">Google Cloud IAM — Workload Identity Federation</a>.</li>
   <li><a href="https://cloud.google.com/docs/authentication/application-default-credentials" target="_blank" rel="noopener">Google Cloud — Application Default Credentials</a>.</li>
   <li><a href="https://cloud.google.com/iam/docs/best-practices-service-accounts" target="_blank" rel="noopener">Google Cloud IAM — Best practices for service accounts</a>.</li>
   <li><a href="https://cloud.google.com/composer/docs/composer-3/access-control" target="_blank" rel="noopener">Cloud Composer 3 — Access control</a>.</li>
   <li><a href="https://cloud.google.com/secret-manager/docs/access-control" target="_blank" rel="noopener">Secret Manager — Access control</a>.</li>
   <li><a href="https://cloud.google.com/iam/docs/troubleshooting-access" target="_blank" rel="noopener">IAM — Troubleshoot access</a>.</li>
  </ul>
  <p class="note">As permissões exatas e os papéis disponíveis podem variar conforme serviço, versão, API e operação. Antes de aplicar em produção, valide a documentação específica do serviço, o principal efetivo e o escopo da política. Os comandos e snippets desta aula são material didático, não uma implantação executada no seu projeto GCP.</p>
 </div>
 
</section>
