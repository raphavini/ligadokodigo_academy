<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula31">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 6 • AULA 31 • PROTEÇÃO DO CÓDIGO E DO RUNTIME</div>
  <h2>Segurança de DAGs, Workers e Execução de Código</h2>
  <p>Trate cada DAG como código executável, cada worker como uma fronteira de segurança e cada dependência como parte da superfície de ataque. Nesta aula, vamos proteger o ciclo de vida do código, reduzir o impacto de uma tarefa comprometida e entender com precisão o que o Airflow 3.4.1 isola — e o que ainda depende de decisões de arquitetura e operação.</p>
  <div class="lesson-meta"><span>120–150 minutos</span><span>Nível: avançado</span><span>Airflow 3.4.1</span><span>DAGs • Workers • Containers</span></div>
 </div>

 <div class="panel">
  <h3>Objetivos de aprendizagem</h3>
  <ul>
   <li>Reconhecer DAGs, plugins, operadores, triggers e dependências como código executável confiável.</li>
   <li>Entender a fronteira entre API Server, Scheduler, DAG Processor, Triggerer, Workers e Metadata DB no Airflow 3.</li>
   <li>Explicar por que o isolamento de workers não equivale a sandbox completo para autores de DAGs.</li>
   <li>Aplicar revisão de código, análise estática, proteção de branches e promoção controlada de DAG bundles.</li>
   <li>Endurecer containers, processos, sistema operacional, rede, volumes e imagens.</li>
   <li>Reduzir exposição de secrets, XCom, logs, variáveis de ambiente e arquivos temporários.</li>
   <li>Comparar os riscos operacionais de Local, Celery e Kubernetes Executors.</li>
   <li>Construir controles de segurança verificáveis em CI/CD e em produção.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>1. DAG não é apenas configuração: é código Python executável</h3>
  <p>Uma DAG contém código Python que o Airflow importa para descobrir e interpretar o workflow. Operadores, hooks, callbacks, timetables, sensores, triggers, plugins e bibliotecas importadas também executam código em componentes específicos. Portanto, permitir que alguém publique uma DAG é conceder a essa pessoa capacidade de executar código dentro de partes da plataforma.</p>
  <div class="callout"><b>Modelo de confiança:</b> no Airflow, autores de DAGs devem ser tratados como desenvolvedores com capacidade de executar código nos contextos em que as DAGs são processadas e executadas. Airflow não é um sandbox de código hostil.</div>
  <h4>Onde o código pode executar?</h4>
  <table>
   <thead><tr><th>Componente/contexto</th><th>Exemplos de código executado</th><th>Implicação de segurança</th></tr></thead>
   <tbody>
    <tr><td>DAG Processor</td><td>Importação de módulos, definição de DAGs, construção de operadores e leitura de configuração no parse.</td><td>O código de topo do arquivo é executado durante o parsing; não é um local para código não confiável.</td></tr>
    <tr><td>Scheduler</td><td>Orquestração e, dependendo do executor/configuração, execução local de tarefas.</td><td>Com Local Executor, tarefas podem executar na máquina do Scheduler.</td></tr>
    <tr><td>Worker</td><td>Callable de PythonOperator/TaskFlow, operadores, hooks e bibliotecas da tarefa.</td><td>O código pode acessar o que estiver disponível ao processo, container e identidade de runtime.</td></tr>
    <tr><td>Triggerer</td><td>Código assíncrono de triggers e dependências usadas por triggers.</td><td>Um trigger malicioso pode atuar no contexto do processo Triggerer.</td></tr>
    <tr><td>API Server</td><td>Rotas e componentes do servidor, integrações e código da instalação.</td><td>Não deve ser tratado como ambiente para executar código arbitrário de DAG.</td></tr>
   </tbody>
  </table>
  <h4>Exemplo de código de topo perigoso</h4>
  <pre><code># Evite: executa uma chamada remota durante o parsing da DAG.
import requests

response = requests.get("https://api.example.com/large-report")
REPORT = response.json()

# A DAG pode ser parseada repetidamente por processos de controle.
# Rede, I/O pesado e efeitos colaterais aqui degradam a plataforma.</code></pre>
  <p>Prefira manter o topo da DAG leve: imports necessários, declaração de tarefas e configuração estática. Coloque chamadas de rede, leitura de dados, consultas e processamento dentro da execução da tarefa, com timeout, retry e tratamento de falhas adequados.</p>
 </div>

 <div class="panel">
  <h3>2. Fronteiras de confiança no Airflow 3.4.1</h3>
  <p>O Airflow 3 melhorou a separação entre workers e o banco de metadados. O código de tarefa no worker se comunica com o API Server por meio da Task Execution API, autenticada com JWT, em vez de receber acesso direto ao metadata database. Essa melhoria é importante, mas não significa isolamento completo entre autores ou entre tarefas.</p>
  <div class="flow">
   <div class="flow-step"><b>UI / CLI / clientes</b><br>Chamadas autenticadas à API pública.</div>
   <div class="flow-step"><b>API Server</b><br>Valida identidade e atende API pública e Execution API.</div>
   <div class="flow-step"><b>Worker / Task</b><br>Usa Execution API com token JWT; não deve receber credenciais do metadata DB.</div>
   <div class="flow-step"><b>Control plane</b><br>Scheduler, DAG Processor e Triggerer mantêm responsabilidades e acessos próprios.</div>
   <div class="flow-step"><b>Metadata DB</b><br>Recebe conexões dos componentes de controle que precisam dele.</div>
  </div>
  <h4>O que a arquitetura garante — e o que não garante</h4>
  <ul>
   <li><b>Workers:</b> no modelo Airflow 3, tarefas usam a Execution API; o worker não deve ter credenciais diretas do metadata DB.</li>
   <li><b>DAG Processor e Triggerer:</b> executam código enviado por autores de DAG e ainda podem ter acesso direto ao metadata DB no desenho documentado. As proteções contra acesso acidental não são uma sandbox contra autor malicioso.</li>
   <li><b>Execution API:</b> JWT autentica a comunicação, mas o token de execução não representa uma política completa de autorização por DAG para todos os recursos compartilhados.</li>
   <li><b>Task scope <code>ti:self</code>:</b> limita certas operações de estado entre task instances, mas não deve ser interpretado como isolamento completo por DAG, por equipe ou por workload.</li>
   <li><b>Multi-team:</b> o recurso experimental pode oferecer separação em partes da UI/API e de recursos escopados, mas a documentação 3.4.1 ressalta limitações de isolamento no nível de execução.</li>
  </ul>
  <div class="callout"><b>Decisão arquitetural:</b> se autores de DAGs não são igualmente confiáveis, não dependa apenas de RBAC, de pastas separadas ou de <code>run_as_user</code>. Considere instalações separadas, control planes separados ou isolamento de execução desenhado e operado explicitamente.</div>
  <p class="note">A documentação oficial descreve que código de DAG pode executar no DAG Processor, Workers e Triggerer. Também descreve limitações de isolamento de autores e recursos compartilhados. Consulte a seção Security Model nas referências desta aula antes de desenhar um modelo multi-tenant.</p>
 </div>

 <div class="panel">
  <h3>3. O ciclo seguro de publicação de DAGs</h3>
  <p>O caminho mais importante para reduzir risco é controlar quem pode alterar código que será executado pela plataforma. Uma DAG não deve chegar ao ambiente produtivo por cópia manual, edição direta no filesystem ou upload irrestrito.</p>
  <div class="flow">
   <div class="flow-step"><b>1. Pull Request</b><br>Alteração rastreável, autor identificado e revisão obrigatória.</div>
   <div class="flow-step"><b>2. CI</b><br>Lint, testes, validação de imports, análise de segredos e dependências.</div>
   <div class="flow-step"><b>3. Aprovação</b><br>CODEOWNERS e revisão por responsável da plataforma/dados.</div>
   <div class="flow-step"><b>4. Artefato imutável</b><br>Bundle ou imagem versionada e identificável.</div>
   <div class="flow-step"><b>5. Promoção</b><br>Dev → Homologação → Produção, com aprovação e rollback.</div>
  </div>
  <h4>Controles mínimos no repositório</h4>
  <ul>
   <li>Branch protection: bloquear push direto em branches protegidas e exigir pull request.</li>
   <li>CODEOWNERS: exigir aprovação dos responsáveis por DAGs, dependências, imagens e infraestrutura.</li>
   <li>Checks obrigatórios: testes, lint, verificação de segredos e políticas de segurança.</li>
   <li>Ambientes protegidos: aprovação para deploy em produção e credenciais de deploy separadas.</li>
   <li>Releases rastreáveis: commit SHA, versão do bundle, imagem e resultado de CI associados à implantação.</li>
   <li>Rollback: manter versão anterior aprovada e procedimento de reversão testado.</li>
  </ul>
  <h4>Exemplo de CODEOWNERS</h4>
  <pre><code># CODEOWNERS
/dags/                 @data-platform
/plugins/              @airflow-platform
/requirements*.txt     @airflow-platform @security
/Dockerfile            @airflow-platform
/helm/                 @platform-infra
/terraform/            @cloud-foundation</code></pre>
  <h4>Exemplo de workflow de validação</h4>
  <pre><code>name: validate-airflow-code

on:
  pull_request:
    paths:
      - "dags/**"
      - "plugins/**"
      - "requirements*.txt"

permissions:
  contents: read

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install validation tools
        run: |
          python -m pip install --upgrade pip
          pip install ruff bandit pip-audit

      - name: Lint
        run: ruff check dags plugins

      - name: Static security checks
        run: bandit -r dags plugins

      - name: Dependency audit
        run: pip-audit</code></pre>
  <p class="note">Este workflow é um ponto de partida. Para validar DAGs, instale as versões compatíveis de Apache Airflow e providers em um ambiente de CI controlado e use constraints adequadas à versão Python/Airflow. Não instale simplesmente a versão mais recente de todos os pacotes em produção sem validar compatibilidade.</p>
 </div>

 <div class="panel">
  <h3>4. Parsing seguro: evite efeitos colaterais e código dinâmico</h3>
  <p>O DAG Processor importa os arquivos para descobrir DAGs. O código no escopo global pode ser executado muitas vezes, em processos diferentes e antes de uma task começar. Trate parsing como uma operação frequente e sensível.</p>
  <h4>Anti-patterns</h4>
  <ul>
   <li>Chamar APIs externas, bancos ou serviços cloud no topo do arquivo.</li>
   <li>Executar <code>subprocess</code>, shell ou comandos de sistema durante import.</li>
   <li>Carregar arquivos grandes, fazer scans de diretórios ou computar datasets durante parsing.</li>
   <li>Usar <code>eval</code>, <code>exec</code> ou imports dinâmicos com entrada controlada pelo usuário.</li>
   <li>Construir código Python a partir de Params, Variables, Connection extras ou dados recebidos de API.</li>
   <li>Inserir credenciais, tokens, dados pessoais ou conteúdo confidencial em mensagens de erro e logs.</li>
  </ul>
  <h4>Antes e depois</h4>
  <pre><code># RUIM: I/O externo durante parsing.
import requests
from airflow.sdk import DAG

config = requests.get("https://config.internal/api/dag").json()

# MELHOR: configuração estática no parse; I/O dentro de uma task.
from datetime import datetime
from airflow.sdk import DAG, task

with DAG(
    dag_id="secure_api_ingestion",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
):
    @task
    def fetch_data():
        import requests

        response = requests.get(
            "https://api.example.com/data",
            timeout=30,
        )
        response.raise_for_status()
        return {"status": "fetched"}

    fetch_data()</code></pre>
  <p>O exemplo mostra a localização do I/O, não uma implementação completa de autenticação ou ingestão. Em produção, use Connection/Hook, autenticação adequada, limites de resposta, retries, validação de schema e armazenamento externo para payloads grandes.</p>
 </div>

 <div class="panel">
  <h3>5. Inputs, templates e execução de comandos</h3>
  <p>Dados de entrada podem vir de Params, API, arquivos, Variables, Connections, XCom, templates Jinja e sistemas externos. Trate-os como não confiáveis até validar tipo, formato, tamanho e domínio permitido.</p>
  <h4>Risco: command injection</h4>
  <pre><code># RUIM: interpolar dado externo em shell.
bash_command = f"process_file.sh {dag_run.conf['filename']}"

# MELHOR: validar caminho e evitar shell quando possível.
from pathlib import Path
import subprocess

def process_file(filename: str):
    allowed_dir = Path("/data/incoming").resolve()
    candidate = (allowed_dir / filename).resolve()

    if allowed_dir not in candidate.parents:
        raise ValueError("Caminho fora do diretório permitido")

    subprocess.run(
        ["/opt/jobs/process_file", str(candidate)],
        check=True,
        timeout=300,
        shell=False,
    )</code></pre>
  <p>Validação de caminho deve considerar symlinks, nomes absolutos, traversal e as permissões do filesystem. O exemplo reduz riscos, mas não substitui uma política de diretórios e permissões no container.</p>
  <h4>Regras práticas</h4>
  <ul>
   <li>Prefira argumentos estruturados e <code>shell=False</code> em chamadas Python de subprocesso.</li>
   <li>Use allowlists para nomes de tabelas, buckets, datasets, endpoints e comandos permitidos.</li>
   <li>Não aceite um nome de conexão arbitrário vindo de input sem validação: a escolha de Connection pode alterar o destino e a credencial usada.</li>
   <li>Não construa SQL por concatenação de valores externos. Use parâmetros de query para valores e allowlists para identificadores.</li>
   <li>Defina limites para payload, tempo de execução, número de tentativas e concorrência.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>6. Segredos, ambiente e processo</h3>
  <p>Uma task deve receber somente os segredos de que precisa, pelo menor tempo possível. Não imprima credenciais, não as retorne em XCom e não as grave em arquivos temporários sem proteção e limpeza.</p>
  <h4>Locais comuns de vazamento</h4>
  <table>
   <thead><tr><th>Superfície</th><th>Risco</th><th>Controle</th></tr></thead>
   <tbody>
    <tr><td>Logs</td><td>Token, senha, URL assinada ou payload sensível aparece em stdout/stderr.</td><td>Redação de logs, não imprimir headers, limitar payloads e revisar exceções.</td></tr>
    <tr><td>XCom</td><td>Credencial ou dataset inteiro fica armazenado como metadado.</td><td>Somente metadados e ponteiros; nunca secrets ou grandes volumes.</td></tr>
    <tr><td>Environment</td><td>Variáveis podem ser herdadas por subprocessos e aparecer em diagnósticos.</td><td>Injetar apenas o necessário, reduzir escopo e restringir acesso ao processo.</td></tr>
    <tr><td>Filesystem</td><td>Arquivos de configuração, caches, dumps ou temporários são lidos por outros processos.</td><td>Volumes dedicados, permissões restritas, limpeza e criptografia quando aplicável.</td></tr>
    <tr><td>Exceptions</td><td>Mensagens de erro incluem URL com token ou parâmetros secretos.</td><td>Sanitizar mensagens e não incluir conteúdo sensível em exceções.</td></tr>
    <tr><td>Third-party APIs</td><td>Dados são enviados para destino inesperado por dependência ou código malicioso.</td><td>Allowlist de destinos, egress control e revisão de dependências.</td></tr>
   </tbody>
  </table>
  <h4>Airflow 3: configuração por componente</h4>
  <p>A documentação de segurança do Airflow 3.4.1 recomenda restringir a disponibilidade de configuração sensível aos componentes que realmente precisam dela. Por exemplo, workers não devem receber credenciais de conexão direta ao metadata DB nem a chave de assinatura JWT quando não precisam dessas informações. O API Server, Scheduler, DAG Processor e Triggerer têm necessidades diferentes.</p>
  <ul>
   <li>Metadata DB connection: apenas componentes que precisam conectar diretamente ao banco.</li>
   <li>JWT signing/validation material: somente componentes que precisam emitir ou validar tokens conforme o fluxo de autenticação.</li>
   <li>Credenciais de serviços externos: limitar aos componentes e tarefas que realmente as utilizam, considerando as funcionalidades de Secrets Backend e Execution API.</li>
   <li>Fernet key: necessária aos componentes que precisam criptografar/descriptografar valores protegidos pelo mecanismo do Airflow.</li>
  </ul>
  <div class="callout"><b>Não faça uma alteração isolada de configuração em produção:</b> a remoção de uma credencial de um componente pode afetar funcionalidades específicas. Use a matriz de configuração sensível da documentação da versão 3.4.1 e teste o fluxo completo de cada componente antes da implantação.</div>
 </div>

 <div class="panel">
  <h3>7. Hardening de workers e containers</h3>
  <p>O worker executa código de tarefas. Se uma task for comprometida, o objetivo é limitar o que ela consegue ler, alterar, acessar pela rede e afetar no host ou em outras execuções.</p>
  <h4>Controles no container</h4>
  <ul>
   <li>Executar como usuário não-root; evitar UID 0.</li>
   <li>Filesystem raiz somente leitura quando compatível; usar volumes graváveis apenas para diretórios necessários.</li>
   <li>Remover Linux capabilities não necessárias; considerar <code>no-new-privileges</code>.</li>
   <li>Aplicar seccomp e AppArmor/SELinux conforme a plataforma.</li>
   <li>Limitar CPU, memória, PIDs, ephemeral storage e duração de execução.</li>
   <li>Não montar Docker socket, diretórios do host, credenciais do nó ou arquivos de configuração administrativos dentro do worker.</li>
   <li>Separar volumes temporários e aplicar limpeza após a execução.</li>
   <li>Usar imagens mínimas, versionadas por digest e reconstruídas com frequência.</li>
  </ul>
  <h4>Exemplo ilustrativo de contexto de segurança Kubernetes</h4>
  <pre><code>apiVersion: v1
kind: Pod
metadata:
  name: airflow-task-example
spec:
  automountServiceAccountToken: false
  securityContext:
    runAsNonRoot: true
    runAsUser: 50000
    runAsGroup: 0
    seccompProfile:
      type: RuntimeDefault
  containers:
    - name: base
      image: registry.example.com/airflow-task@sha256:REPLACE_WITH_DIGEST
      securityContext:
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: true
        capabilities:
          drop:
            - ALL
      resources:
        requests:
          cpu: "250m"
          memory: "512Mi"
        limits:
          cpu: "1"
          memory: "2Gi"</code></pre>
  <p class="note">Manifesto ilustrativo, não um Pod completo pronto para executar uma task do Airflow. O UID/GID, volumes, diretórios temporários, probes, rede e integração com executor precisam ser compatíveis com a imagem e a configuração reais. Em Kubernetes, a política de admissão do cluster deve impedir workloads privilegiados e configurações proibidas.</p>
  <h4>Imagens e dependências</h4>
  <ul>
   <li>Fixar a imagem base e dependências; evitar tags mutáveis como <code>latest</code>.</li>
   <li>Gerar SBOM e executar scan de vulnerabilidades na imagem e nas bibliotecas Python.</li>
   <li>Assinar artefatos e validar origem/proveniência quando a cadeia de ferramentas permitir.</li>
   <li>Instalar dependências no build da imagem, não dinamicamente durante a execução de uma DAG.</li>
   <li>Não permitir que autores de DAG instalem pacotes arbitrários no worker em runtime.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>8. Executor e isolamento: Local, Celery e Kubernetes</h3>
  <table>
   <thead><tr><th>Executor</th><th>Modelo de execução</th><th>Risco/limitação relevante</th><th>Medida de contenção</th></tr></thead>
   <tbody>
    <tr><td>Local Executor</td><td>Tasks executam localmente na máquina do Scheduler.</td><td>Código de DAG pode afetar a máquina e recursos do Scheduler.</td><td>Usar somente quando autores são altamente confiáveis; separar host e reduzir permissões.</td></tr>
    <tr><td>Celery Executor</td><td>Tasks são distribuídas a processos/workers Celery.</td><td>Tasks no mesmo worker podem compartilhar usuário, filesystem, ambiente e recursos; não presumir isolamento entre tarefas.</td><td>Separar filas/worker pools por nível de confiança, identidade, container/host e acesso a secrets.</td></tr>
    <tr><td>Kubernetes Executor</td><td>Uma task pode executar em Pod dedicado.</td><td>Pod dedicado não é automaticamente sandbox; pode compartilhar node, rede, service account e permissões.</td><td>Pod security, namespaces, NetworkPolicy, identidade workload, quotas e políticas de admissão.</td></tr>
   </tbody>
  </table>
  <div class="callout"><b>Importante:</b> Kubernetes Executor pode oferecer uma fronteira de isolamento operacional mais forte quando corretamente configurado, mas não torna DAGs hostis seguras por si só. O cluster, a rede, as credenciais e o control plane continuam fazendo parte da análise.</div>
  <h4>Sobre <code>run_as_user</code></h4>
  <p><code>run_as_user</code> pode executar a tarefa sob outro usuário Unix quando a implantação oferece suporte e configura corretamente o mecanismo de impersonation. Porém, a DAG precisa ser importada antes que o valor definido na própria DAG/tarefa possa ser conhecido. Portanto, <code>run_as_user</code> não confina o código de topo do arquivo durante o parsing e não é um sandbox para o autor da DAG.</p>
 </div>

 <div class="panel">
  <h3>9. Rede e exfiltração de dados</h3>
  <p>Uma task comprometida pode tentar enviar dados para um destino externo, consultar serviços internos ou acessar metadata endpoints. Controles de rede reduzem a superfície de ataque e o impacto de código malicioso.</p>
  <ul>
   <li>Permitir egress somente para APIs, endpoints e serviços necessários.</li>
   <li>Bloquear acesso desnecessário a metadata endpoints e serviços administrativos do cluster/host.</li>
   <li>Separar redes de control plane, workers, bancos, serviços de dados e ferramentas administrativas.</li>
   <li>Restringir DNS e destinos externos quando a arquitetura permitir.</li>
   <li>Usar TLS e validação de certificados para conexões externas.</li>
   <li>Registrar fluxos de rede e investigar destinos incomuns, picos de saída e conexões inesperadas.</li>
  </ul>
  <h4>Exemplo conceitual de NetworkPolicy</h4>
  <pre><code>apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: airflow-worker-egress
  namespace: airflow
spec:
  podSelector:
    matchLabels:
      component: worker
  policyTypes:
    - Egress
  egress:
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: airflow
      ports:
        - protocol: TCP
          port: 8793
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: data-services
      ports:
        - protocol: TCP
          port: 443</code></pre>
  <p class="note">Política conceitual: ajuste selectors, DNS, API Server, Execution API, logs remotos, banco e endpoints de dados para sua arquitetura. Uma NetworkPolicy só produz o efeito esperado se o CNI do cluster implementar enforcement. Não aplique um deny-all sem mapear dependências e plano de recuperação.</p>
 </div>

 <div class="panel">
  <h3>10. XCom, logs e artefatos: não transformar metadados em vazamento</h3>
  <p>XCom é apropriado para pequenos metadados de coordenação: identificadores, status, contagens, partições e caminhos de objetos. Não é um cofre de segredos nem um canal de transporte de grandes datasets.</p>
  <pre><code># Bom: enviar um ponteiro para o objeto no GCS.
from airflow.sdk import task

@task
def publish_manifest():
    return {
        "bucket": "company-bronze-prod",
        "object": "sales/dt=2026-12-17/manifest.json",
        "record_count": 12500,
    }

# Evite retornar token, senha, conteúdo de arquivo ou DataFrame inteiro.</code></pre>
  <h4>Política para logs</h4>
  <ul>
   <li>Não registrar headers <code>Authorization</code>, cookies, tokens, senhas ou URLs assinadas.</li>
   <li>Não imprimir Connection completa, Variables sensíveis ou objetos de configuração indiscriminadamente.</li>
   <li>Sanitizar dados pessoais e payloads de APIs antes de registrar.</li>
   <li>Restringir quem pode ler logs remotos e definir retenção conforme a política da organização.</li>
   <li>Tratar logs de falha, stack traces e artefatos de debug como possíveis fontes de informação sensível.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>11. Laboratório — pipeline com revisão, worker isolado e negação de acesso</h3>
  <p><b>Objetivo:</b> criar um fluxo de entrega controlado para uma DAG que lê arquivos Bronze e grava metadados de processamento, com execução em um worker de privilégios mínimos.</p>
  <h4>Cenário</h4>
  <ul>
   <li>Repositório Git com diretório <code>dags/</code> e dependências fixadas.</li>
   <li>Pull Request obrigatório, CODEOWNERS e checks de CI.</li>
   <li>Airflow 3.4.1 em ambiente de laboratório.</li>
   <li>Worker executando como usuário não-root, sem credenciais de metadata DB.</li>
   <li>Identidade GCP da Aula 30, com acesso apenas ao bucket/dataset necessários.</li>
   <li>Bucket confidencial separado, que a task não deve conseguir ler.</li>
  </ul>
  <h4>Etapa A — política de repositório</h4>
  <ol>
   <li>Proteja a branch principal contra push direto.</li>
   <li>Exija uma aprovação de responsável pelo diretório <code>dags/</code>.</li>
   <li>Configure Ruff, Bandit, pip-audit e testes como checks obrigatórios.</li>
   <li>Impeça deploy se qualquer check obrigatório falhar.</li>
  </ol>
  <h4>Etapa B — validar o código da DAG</h4>
  <pre><code>python -m compileall -q dags
ruff check dags
bandit -r dags
pip-audit</code></pre>
  <p>Execute a validação em ambiente de CI com dependências e versões fixadas. Uma análise estática não prova ausência de vulnerabilidades; use-a como uma camada de defesa.</p>
  <h4>Etapa C — validar o runtime</h4>
  <ol>
   <li>Confirme que o processo da task não executa como root.</li>
   <li>Confirme que o worker não recebeu <code>AIRFLOW__DATABASE__SQL_ALCHEMY_CONN</code> nem arquivos que contenham credenciais diretas do metadata DB.</li>
   <li>Confirme que não há Docker socket, diretórios administrativos ou chaves JSON montadas.</li>
   <li>Confirme que o worker acessa apenas os endpoints de rede necessários.</li>
   <li>Confirme que os logs não exibem secrets e que XCom contém apenas ponteiros/metadados.</li>
  </ol>
  <h4>Etapa D — teste positivo e negativo</h4>
  <ol>
   <li>Execute a DAG autorizada para ler o arquivo de entrada do bucket Bronze.</li>
   <li>Grave o resultado no destino autorizado.</li>
   <li>Execute um teste separado que tente ler o bucket confidencial não autorizado.</li>
   <li>Confirme que a tentativa é negada por IAM, sem fallback para credenciais mais privilegiadas.</li>
   <li>Registre logs, identidade efetiva, commit SHA e resultado dos testes.</li>
  </ol>
  <div class="callout"><b>Critério de sucesso:</b> a DAG aprovada executa apenas as operações autorizadas; o pipeline de CI bloqueia alterações sem aprovação; o worker não possui credenciais de control plane; o acesso fora do escopo falha; e as evidências permitem reconstruir o que foi implantado e executado.</div>
 </div>

 <div class="panel">
  <h3>12. Exercícios e gabarito comentado</h3>
  <details><summary><b>Exercício 1 — autor de DAG não confiável</b></summary>
   <p><b>Situação:</b> uma organização permite que equipes externas publiquem DAGs no mesmo ambiente Airflow. É suficiente criar roles RBAC diferentes e pastas separadas?</p>
   <p><b>Resposta:</b> não. RBAC organiza o acesso à UI/API, mas não transforma código de DAG em código isolado. A documentação 3.4.1 descreve limitações de isolamento de autores e componentes compartilhados. Para grupos com níveis de confiança diferentes, considere ambientes/instalações separados e fronteiras de execução independentes.</p>
  </details>
  <details><summary><b>Exercício 2 — variável em parsing</b></summary>
   <p><b>Situação:</b> uma DAG consulta uma API no topo do arquivo para descobrir a lista de tabelas.</p>
   <p><b>Resposta:</b> mover a chamada para uma task ou para um processo de geração de configuração controlado. Parsing deve ser rápido, previsível e sem efeitos colaterais. Use timeouts, retries e validação de dados na execução da tarefa.</p>
  </details>
  <details><summary><b>Exercício 3 — run_as_user</b></summary>
   <p><b>Situação:</b> a equipe acredita que definir <code>run_as_user</code> impede o autor de executar código malicioso durante o parsing.</p>
   <p><b>Resposta:</b> incorreto. A DAG é importada antes que o valor definido nela possa ser aplicado à execução da task. run_as_user não isola o parsing nem é sandbox do arquivo da DAG.</p>
  </details>
  <details><summary><b>Exercício 4 — Celery Worker compartilhado</b></summary>
   <p><b>Situação:</b> tarefas de equipes com níveis diferentes de confiança rodam no mesmo worker Celery.</p>
   <p><b>Resposta:</b> não presumir isolamento entre tasks. Separar pools/filas e workers por confiança, restringir filesystem, secrets, identidade e rede. Quando a separação for requisito forte, considerar ambientes distintos ou execução em Pods com políticas de segurança rigorosas.</p>
  </details>
  <details><summary><b>Exercício 5 — XCom com token</b></summary>
   <p><b>Situação:</b> uma task retorna um token OAuth para a próxima task.</p>
   <p><b>Resposta:</b> não transportar o token via XCom. A próxima task deve obter sua própria credencial pelo mecanismo de identidade/Secrets Backend autorizado. XCom deve carregar metadados não sensíveis e ponteiros.</p>
  </details>
 </div>

 <div class="panel quiz">
  <h3>13. Quiz — avaliação da aula 31</h3>
  <p>Escolha uma alternativa por questão e confira seu entendimento.</p>
  <div class="question"><b>1. Por que autores de DAGs devem ser considerados pessoas com capacidade de executar código?</b>
   <label><input type="radio" name="q31a" value="a"> Porque DAGs são apenas arquivos YAML declarativos.</label>
   <label><input type="radio" name="q31a" value="b"> Porque o código Python é importado e executado em componentes como DAG Processor, Workers e Triggerer.</label>
   <label><input type="radio" name="q31a" value="c"> Porque todo autor recebe automaticamente Owner no GCP.</label>
   <button class="btn" type="button" onclick="checkA31('q31a','b','r31a')">Verificar</button><p class="result" id="r31a"></p>
  </div>
  <div class="question"><b>2. O que a melhoria de segurança do Airflow 3 oferece aos workers?</b>
   <label><input type="radio" name="q31b" value="a"> Acesso direto e irrestrito ao metadata database.</label>
   <label><input type="radio" name="q31b" value="b"> Comunicação com o API Server pela Task Execution API, sem credenciais diretas do metadata DB no worker devidamente configurado.</label>
   <label><input type="radio" name="q31b" value="c"> Isolamento total entre todas as DAGs e equipes.</label>
   <button class="btn" type="button" onclick="checkA31('q31b','b','r31b')">Verificar</button><p class="result" id="r31b"></p>
  </div>
  <div class="question"><b>3. <code>run_as_user</code> protege o código de topo da DAG durante o parsing?</b>
   <label><input type="radio" name="q31c" value="a"> Sim, sempre.</label>
   <label><input type="radio" name="q31c" value="b"> Não. A DAG precisa ser importada antes de aplicar a identidade da task.</label>
   <label><input type="radio" name="q31c" value="c"> Sim, desde que use XCom.</label>
   <button class="btn" type="button" onclick="checkA31('q31c','b','r31c')">Verificar</button><p class="result" id="r31c"></p>
  </div>
  <div class="question"><b>4. Qual prática reduz risco de command injection?</b>
   <label><input type="radio" name="q31d" value="a"> Interpolar qualquer valor externo em shell command.</label>
   <label><input type="radio" name="q31d" value="b"> Usar argumentos estruturados, validação allowlist e <code>shell=False</code> quando possível.</label>
   <label><input type="radio" name="q31d" value="c"> Registrar o comando completo com tokens para facilitar debug.</label>
   <button class="btn" type="button" onclick="checkA31('q31d','b','r31d')">Verificar</button><p class="result" id="r31d"></p>
  </div>
  <div class="question"><b>5. Um Pod dedicado no Kubernetes garante sandbox completo?</b>
   <label><input type="radio" name="q31e" value="a"> Sim, independentemente de configuração.</label>
   <label><input type="radio" name="q31e" value="b"> Não. É necessário proteger identidade, rede, filesystem, capabilities, node e políticas do cluster.</label>
   <label><input type="radio" name="q31e" value="c"> Sim, se o nome do Pod for único.</label>
   <button class="btn" type="button" onclick="checkA31('q31e','b','r31e')">Verificar</button><p class="result" id="r31e"></p>
  </div>
  <div class="question"><b>6. Qual é o uso adequado de XCom?</b>
   <label><input type="radio" name="q31f" value="a"> Transportar tokens e datasets inteiros.</label>
   <label><input type="radio" name="q31f" value="b"> Transportar pequenos metadados e ponteiros para dados armazenados externamente.</label>
   <label><input type="radio" name="q31f" value="c"> Guardar a chave JWT do ambiente.</label>
   <button class="btn" type="button" onclick="checkA31('q31f','b','r31f')">Verificar</button><p class="result" id="r31f"></p>
  </div>
  <div class="question"><b>7. Qual medida é mais importante antes de aceitar DAGs de terceiros?</b>
   <label><input type="radio" name="q31g" value="a"> Permitir upload direto para produção.</label>
   <label><input type="radio" name="q31g" value="b"> Revisão obrigatória, CI, aprovação por responsáveis e isolamento compatível com o nível de confiança.</label>
   <label><input type="radio" name="q31g" value="c"> Dar acesso admin temporário a todos os autores.</label>
   <button class="btn" type="button" onclick="checkA31('q31g','b','r31g')">Verificar</button><p class="result" id="r31g"></p>
  </div>
 </div>

 <div class="panel">
  <h3>14. Checklist de segurança de DAGs e Workers</h3>
  <ul class="checklist">
   <li>Autores de DAGs são identificados, aprovados e considerados executores de código confiável.</li>
   <li>PR, branch protection, CODEOWNERS e checks de CI são obrigatórios.</li>
   <li>DAG parsing não executa rede, subprocessos, I/O pesado ou efeitos colaterais.</li>
   <li>Inputs, templates, caminhos, SQL e comandos são validados e parametrizados.</li>
   <li>Workers não recebem credenciais diretas do metadata DB nem material JWT desnecessário.</li>
   <li>Configurações e secrets são limitados por componente e função.</li>
   <li>Containers executam sem root, com capabilities removidas e recursos limitados.</li>
   <li>Imagens e dependências são fixadas, verificadas e atualizadas.</li>
   <li>Docker socket, credenciais do host e volumes administrativos não são montados nos workers.</li>
   <li>Rede e egress são limitados ao necessário.</li>
   <li>Logs e XCom não carregam secrets nem payloads confidenciais.</li>
   <li>O modelo de executor foi escolhido considerando o nível de confiança dos autores e tarefas.</li>
   <li>Testes positivos e negativos verificam acessos permitidos e negados.</li>
   <li>Limitações de isolamento do Airflow 3.4.1 estão documentadas e aceitas pelo responsável de segurança.</li>
  </ul>
  <div class="callout"><b>Próxima aula:</b> Aula 32 — Ambientes, Configurações e Segregação Dev, Homologação e Produção. Vamos organizar ambientes, projetos GCP, configurações, promoção de DAGs, parâmetros e controles de mudança.</div>
 </div>

 <div class="panel">
  <h3>15. Referências oficiais</h3>
  <ul>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/security/security_model.html" target="_blank" rel="noopener">Airflow 3.4.1 — Security Model</a>: capacidades dos autores de DAG, trust boundaries, JWT e limitações de isolamento.</li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/security/index.html" target="_blank" rel="noopener">Airflow 3.4.1 — Security</a>.</li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/configurations-ref.html" target="_blank" rel="noopener">Airflow 3.4.1 — Configuration Reference</a>.</li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/dag-run.html" target="_blank" rel="noopener">Airflow 3.4.1 — DAG Runs</a>.</li>
   <li><a href="https://kubernetes.io/docs/concepts/security/pod-security-standards/" target="_blank" rel="noopener">Kubernetes — Pod Security Standards</a>.</li>
   <li><a href="https://kubernetes.io/docs/concepts/services-networking/network-policies/" target="_blank" rel="noopener">Kubernetes — Network Policies</a>.</li>
   <li><a href="https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners" target="_blank" rel="noopener">GitHub — About CODEOWNERS</a>.</li>
   <li><a href="https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches" target="_blank" rel="noopener">GitHub — Protected branches</a>.</li>
   <li><a href="https://bandit.readthedocs.io/en/latest/" target="_blank" rel="noopener">Bandit — Python security linter</a>.</li>
   <li><a href="https://pip-audit.readthedocs.io/en/stable/" target="_blank" rel="noopener">pip-audit — Python dependency vulnerability scanner</a>.</li>
  </ul>
  <p class="note">A documentação de segurança do Airflow é a referência normativa para o comportamento da versão 3.4.1. Controles de container, Kubernetes, rede e CI/CD dependem da plataforma de implantação e precisam ser validados no ambiente real. Os exemplos desta aula são didáticos e não representam uma implantação ou teste de penetração executado.</p>
 </div>
 
</section>
