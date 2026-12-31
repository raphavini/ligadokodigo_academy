<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula05">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 1 • AULA 05</div>
  <h2>Preparando o ambiente local com Docker Compose</h2>
  <p>Monte um ambiente de desenvolvimento do Apache Airflow 3.x, entenda os serviços do Compose, prepare os diretórios, inicialize o banco de metadados e execute sua primeira DAG localmente.</p>
  <div class="lesson-meta"><span>90 minutos</span><span>Nível: iniciante</span><span>Laboratório prático</span><span>Airflow 3.x • Docker Compose</span></div>
 </div>
 <div class="lesson-layout">
  <article class="lesson-content">
   <h3>1. Objetivos de aprendizagem</h3>
   <ul>
    <li>Entender o papel do Docker, das imagens, dos containers, dos volumes e das redes.</li>
    <li>Preparar um ambiente local com Docker Engine/Desktop e Docker Compose v2.</li>
    <li>Identificar os serviços do Airflow 3.x no arquivo Compose oficial.</li>
    <li>Inicializar o metadata database e subir os componentes da plataforma.</li>
    <li>Publicar uma DAG no diretório local e acompanhar sua execução.</li>
    <li>Consultar logs, diagnosticar falhas e encerrar o ambiente sem apagar dados acidentalmente.</li>
   </ul>

   <h3>2. O que vamos construir</h3>
   <p>Neste laboratório vamos utilizar o quick-start oficial do Apache Airflow com <b>CeleryExecutor</b>. Ele é apropriado para aprendizagem e exploração local, pois demonstra uma arquitetura distribuída com Scheduler, DAG Processor, API Server, Worker, Triggerer, PostgreSQL e Redis.</p>
   <div class="callout warning"><b>Ambiente de aprendizagem, não produção</b><p>O Compose oficial de quick-start não oferece, por si só, as garantias de segurança, alta disponibilidade, gestão de segredos, backup, escalabilidade e operação exigidas em produção. Não exponha esse ambiente diretamente à internet nem reutilize suas credenciais padrão em serviços reais.</p></div>
   <div class="compare-grid">
    <div class="compare-card"><b>Componentes Airflow</b><p>API Server, Scheduler, DAG Processor, Worker, Triggerer e serviço de inicialização.</p></div>
    <div class="compare-card"><b>Dependências</b><p>PostgreSQL para metadados e Redis como broker de mensagens do CeleryExecutor.</p></div>
   </div>

   <h3>3. Pré-requisitos da máquina</h3>
   <p>Antes de começar, confirme:</p>
   <ul>
    <li>Docker Desktop atualizado no Windows/macOS ou Docker Engine no Linux.</li>
    <li>Docker Compose v2.14.0 ou superior.</li>
    <li>Virtualização habilitada quando exigida pelo sistema operacional.</li>
    <li>Pelo menos 4 GB de memória disponíveis para Docker; 8 GB é uma configuração mais confortável para o laboratório.</li>
    <li>Espaço em disco para imagens, containers, logs e volume do PostgreSQL.</li>
   </ul>
   <p>Verifique as versões no terminal:</p>
   <pre class="terminal-command"><code>docker --version</code></pre>
<pre class="terminal-command"><code>docker compose version</code></pre>
<pre class="terminal-command"><code>docker info</code></pre>
   <p>O comando deve usar <code>docker compose</code> (Compose V2), com espaço. O antigo executável <code>docker-compose</code> pertence ao Compose V1 e não deve ser a base deste curso.</p>
   <p><b>Windows:</b> recomendamos Docker Desktop com backend WSL 2 e executar os comandos dentro de uma distribuição Linux no WSL. Isso reduz diferenças de permissões e comportamento de volumes em relação a ambientes Linux.</p>

   <h3>4. Estrutura do projeto</h3>
   <p>Crie uma pasta de trabalho dedicada ao curso. A estrutura que usaremos é:</p>
   <pre><code>airflow-academy-lab/
├── dags/
│   └── aula05_primeira_dag.py
├── logs/
├── plugins/
├── config/
├── docker-compose.yaml
├── .env
└── .gitignore</code></pre>
   <p>Responsabilidade de cada diretório:</p>
   <table>
    <thead><tr><th>Caminho</th><th>Finalidade</th><th>Versionar?</th></tr></thead>
    <tbody>
     <tr><td><code>dags/</code></td><td>Código Python das DAGs.</td><td>Sim</td></tr>
     <tr><td><code>logs/</code></td><td>Logs locais de execução.</td><td>Não</td></tr>
     <tr><td><code>plugins/</code></td><td>Plugins customizados, quando necessários.</td><td>Sim</td></tr>
     <tr><td><code>config/</code></td><td>Configurações locais complementares.</td><td>Depende</td></tr>
     <tr><td><code>.env</code></td><td>Variáveis locais usadas pelo Compose.</td><td>Não, se houver segredos</td></tr>
     <tr><td><code>docker-compose.yaml</code></td><td>Definição declarativa dos serviços.</td><td>Sim</td></tr>
    </tbody>
   </table>

   <h3>5. Baixando o Compose oficial e preparando o .env</h3>
   <p>Este laboratório usa <b>Airflow 3.4.1</b> com o Compose oficial. Os comandos Linux desta aula são para <b>Bash em Linux ou WSL</b>; cada bloco de terminal contém um comando completo em uma única linha. Execute na ordem indicada. Tenha <code>curl</code> e <code>python3</code> instalados no host.</p>
<div class="callout"><b>Dica Prática — estrutura em um único comando</b><p>Crie as quatro pastas e os três arquivos da raiz, já entrando no projeto. <code>touch</code> preserva o conteúdo de arquivos existentes; o YAML ainda estará vazio até o download seguinte.</p><pre class="terminal-command"><code>mkdir -p ~/airflow-academy-lab/{dags,logs,plugins,config} &amp;&amp; cd ~/airflow-academy-lab &amp;&amp; touch docker-compose.yaml .env .gitignore</code></pre></div>
   <p>Baixe o arquivo da versão fixada. Se você já personalizou o YAML, guarde uma cópia antes: o download substitui o arquivo local.</p>
<pre class="terminal-command"><code>curl -Lf https://airflow.apache.org/docs/apache-airflow/3.4.1/docker-compose.yaml -o docker-compose.yaml</code></pre>
<div class="callout"><b>Dica Prática — AIRFLOW_UID e FERNET_KEY</b><p>No Linux/WSL, <code>AIRFLOW_UID=$(id -u)</code> faz o container usar o UID do seu usuário. O Compose usa o grupo 0. Execute como seu usuário habitual, sem <code>sudo</code>; o UID não deve ser 0. A expressão Python abaixo gera 32 bytes aleatórios e os codifica em Base64 seguro para URL, formato de uma chave Fernet.</p><pre class="terminal-command"><code>if ! grep -q '^AIRFLOW_UID=' .env; then printf 'AIRFLOW_UID=%s\n' "$(id -u)" &gt;&gt; .env; fi; if ! grep -q '^FERNET_KEY=.' .env; then fernet_value=$(python3 -c 'import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())') &amp;&amp; test -n "$fernet_value" &amp;&amp; sed -i '/^FERNET_KEY=/d' .env &amp;&amp; printf 'FERNET_KEY=%s\n' "$fernet_value" &gt;&gt; .env; fi</code></pre><p>Esse comando acrescenta as variáveis ausentes e preserva uma chave existente. Não repita linhas manualmente com <code>echo ... &gt;&gt; .env</code>: chaves duplicadas confundem o diagnóstico. Se já houver duplicatas, edite o arquivo mantendo um único valor correto de cada variável.</p></div>
<div class="callout warning"><b>Por que a chave Fernet é necessária?</b><p>Na versão do Compose usada aqui, <code>AIRFLOW__CORE__FERNET_KEY</code> recebe <code>${FERNET_KEY}</code> do <code>.env</code>. Sem ela, o Compose pode mostrar <code>The "FERNET_KEY" variable is not set</code> e substituir a variável por vazio, mesmo com <code>--quiet</code>. Criar a variável só tem efeito se o YAML realmente a encaminhar para o Airflow.</p><p>A Fernet protege campos sensíveis persistidos, como senhas e extras de Connections e valores de Variables no banco de metadados; ela não criptografa todo o banco. Todos os componentes precisam usar a mesma chave. Guarde o <code>.env</code> com segurança: trocar ou perder a chave pode impedir a leitura de segredos já gravados. Não gere outra chave a cada boot; uma rotação exige o procedimento documentado pelo Airflow.</p></div>
   <p>Evite versionar os segredos e os logs locais. Em um projeto novo, acrescente as entradas abaixo e restrinja a leitura do arquivo de ambiente:</p>
<pre class="terminal-command"><code>printf '\n.env\nlogs/\n__pycache__/\n*.pyc\n' &gt;&gt; .gitignore &amp;&amp; chmod 600 .env</code></pre>
   <p><b>Windows PowerShell nativo:</b> prefira os comandos Bash no WSL para manter as mesmas regras de UID/permissões do laboratório. Se usar o terminal nativo, os comandos equivalentes abaixo criam apenas arquivos ausentes e usam UID 50000. Requerem Python disponível como <code>python</code>.</p>
<pre class="terminal-command"><code>New-Item -ItemType Directory -Force airflow-academy-lab | Out-Null; Set-Location airflow-academy-lab; New-Item -ItemType Directory -Force dags,logs,plugins,config | Out-Null; 'docker-compose.yaml','.env','.gitignore' | ForEach-Object { if (-not (Test-Path -LiteralPath $_)) { New-Item -ItemType File -Path $_ | Out-Null } }</code></pre>
<pre class="terminal-command"><code>Invoke-WebRequest -Uri "https://airflow.apache.org/docs/apache-airflow/3.4.1/docker-compose.yaml" -OutFile "docker-compose.yaml"</code></pre>
<pre class="terminal-command"><code>if (-not (Select-String -Path .env -Pattern '^AIRFLOW_UID=' -Quiet)) { Add-Content -Path .env -Value 'AIRFLOW_UID=50000' }; if (-not (Select-String -Path .env -Pattern '^FERNET_KEY=' -Quiet)) { $fernetValue = python -c "import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())"; if ($LASTEXITCODE -ne 0) { throw 'Falha ao gerar a chave Fernet' }; Add-Content -Path .env -Value "FERNET_KEY=$fernetValue" }; Add-Content -Path .gitignore -Value '.env','logs/','__pycache__/','*.pyc' </code></pre>
   <p>Abra o YAML e localize <code>x-airflow-common</code>, seu bloco <code>environment</code> e <code>services</code>. Confira o mapeamento Fernet antes de continuar. Não execute <code>docker compose config</code> sem cuidado ao compartilhar saídas: a configuração expandida pode revelar segredos.</p>

   <h3>6. Lendo o docker-compose.yaml</h3>
   <p>O Compose descreve o estado desejado do ambiente. Ele não é um script sequencial tradicional: define serviços e relações para que o Docker Compose crie e conecte os containers.</p>
   <table>
    <thead><tr><th>Serviço</th><th>Comando / função</th></tr></thead>
    <tbody>
     <tr><td><code>postgres</code></td><td>Armazena o metadata database do Airflow.</td></tr>
     <tr><td><code>redis</code></td><td>Broker que encaminha mensagens do Scheduler para os Workers no CeleryExecutor.</td></tr>
     <tr><td><code>airflow-apiserver</code></td><td>Interface web e endpoints da API, publicada localmente na porta 8080.</td></tr>
     <tr><td><code>airflow-scheduler</code></td><td>Agenda e coordena a criação/liberação das Task Instances.</td></tr>
     <tr><td><code>airflow-dag-processor</code></td><td>Descobre e faz parsing dos arquivos de DAG.</td></tr>
     <tr><td><code>airflow-worker</code></td><td>Executa tarefas distribuídas pelo CeleryExecutor.</td></tr>
     <tr><td><code>airflow-triggerer</code></td><td>Gerencia tarefas deferrable e seus eventos assíncronos.</td></tr>
     <tr><td><code>airflow-init</code></td><td>Prepara diretórios e executa inicialização/migrações do banco.</td></tr>
    </tbody>
   </table>
   <p>O YAML usa âncoras e aliases para reutilizar configuração comum. Por exemplo, <code>x-airflow-common</code> centraliza imagem, variáveis de ambiente, volumes e usuário. Isso evita repetir a mesma configuração em cada serviço Airflow.</p>
   <p>Observe também:</p>
   <ul>
    <li><b>Volumes:</b> sincronizam diretórios do host com os containers, permitindo editar DAGs sem reconstruir a imagem.</li>
    <li><b>depends_on + healthcheck:</b> ajudam a ordenar a inicialização, aguardando dependências saudáveis ou concluídas.</li>
    <li><b>Variáveis:</b> configuram executor, conexão com PostgreSQL, broker Redis, autenticação e API de execução.</li>
    <li><b>Portas:</b> apenas a interface que precisamos acessar deve ser publicada no host.</li>
   </ul>

   <h3>7. Inicializando o ambiente</h3>
   <p>Execute os comandos na pasta que contém o arquivo <code>docker-compose.yaml</code>.</p>
   <p><b>Etapa 1 — validar a configuração:</b></p>
   <pre class="terminal-command"><code>docker compose config --quiet</code></pre>
   <p>Sem saída e com código de saída zero é o resultado esperado. Isso valida a configuração do Compose, não a saúde dos serviços. Avisos de variável ausente ainda exigem correção no <code>.env</code>; <code>--quiet</code> não os transforma em configuração válida para o laboratório.</p>
   <p><b>Etapa 2 — inicializar o Airflow:</b></p>
   <pre class="terminal-command"><code>docker compose up airflow-init</code></pre>
   <p>Esse serviço executa a preparação inicial, incluindo as migrações necessárias do metadata database e a criação do usuário de acesso prevista pelo quick-start. Aguarde o processo terminar com código de saída zero. Não inicie o cluster ignorando falhas nessa etapa.</p>
   <p><b>Etapa 3 — subir os serviços:</b></p>
   <pre class="terminal-command"><code>docker compose up -d</code></pre>
   <p>O modo <code>-d</code> mantém os containers em segundo plano. Na primeira execução, o Docker pode precisar baixar imagens, portanto o tempo de espera depende da conexão e da máquina.</p>

   <h3>8. Conferindo a saúde dos containers</h3>
   <pre class="terminal-command"><code>docker compose ps</code></pre>
<pre class="terminal-command"><code>docker compose logs -f</code></pre>
<pre class="terminal-command"><code>docker compose logs -f airflow-scheduler</code></pre>
<pre class="terminal-command"><code>docker compose logs -f airflow-dag-processor</code></pre>
<pre class="terminal-command"><code>docker compose logs -f airflow-apiserver</code></pre>
   <p>Procure estados <code>healthy</code> nos serviços que possuem healthcheck. Um container em execução (<code>Up</code>) não significa necessariamente que a aplicação dentro dele está pronta para receber requisições.</p>
   <p>Abra <code>http://localhost:8080</code> no navegador. No quick-start oficial, o usuário e a senha iniciais são <code>airflow</code> e <code>airflow</code>. São credenciais didáticas; não as use fora do laboratório.</p>

<div class="callout warning"><b>Resolução de Problemas — primeiro boot e healthchecks</b><p>No laboratório relatado, o <code>airflow-apiserver</code> levou perto de dois minutos para iniciar o Uvicorn. Esse tempo varia conforme CPU, memória, disco e inicialização. Se o healthcheck esgotar suas tentativas antes de o serviço responder, o Compose pode mostrar <code>dependency failed to start: container ... is unhealthy</code> e deixar o <code>airflow-worker</code> sem iniciar, pois ele depende de um API Server saudável.</p><p>Também é possível ver Scheduler, Triggerer ou DAG Processor como <code>(unhealthy)</code> no Docker e, depois, encontrar seus heartbeats como <code>healthy</code> no endpoint. O Docker executa um comando local com seu próprio timeout; o endpoint consulta o estado informado ao Airflow. Confira os horários e o resultado da sonda antes de concluir que é um falso negativo.</p><pre class="terminal-command"><code>docker compose ps -a</code></pre><pre class="terminal-command"><code>curl http://localhost:8080/api/v2/monitor/health</code></pre><pre class="terminal-command"><code>docker compose logs --tail=100 airflow-apiserver</code></pre><pre class="terminal-command"><code>docker inspect --format '{{json .State.Health}}' "$(docker compose ps -q airflow-scheduler)"</code></pre><p>Leia os campos <code>status</code> do JSON e os heartbeats recentes. Um HTTP 200 apenas confirma que a requisição foi atendida; não garante que todos os componentes estão saudáveis. Esse endpoint não verifica se o worker Celery está aceitando tarefas. Se houver timeout nas sondas, confira recursos, logs e o <code>healthcheck.test</code>; não desative os checks para esconder uma falha real.</p><p>Se o serviço estiver funcional e a sonda for curta para sua máquina, ajuste no YAML apenas os serviços afetados, por exemplo <code>start_period: 120s</code>, <code>timeout: 30s</code> e <code>retries: 5</code>, mantendo o teste original. Esses valores são um ponto de partida, não uma garantia. Valide e recrie o serviço para aplicar mudanças no Compose; <code>restart</code> não aplica a configuração alterada.</p><pre class="terminal-command"><code>docker compose config --quiet &amp;&amp; docker compose up -d airflow-apiserver</code></pre></div>
<div class="callout"><b>Dica Prática — iniciar somente o worker após validar as dependências</b><p>Confirme que <code>airflow-init</code> terminou com <b>Exited (0)</b> e que PostgreSQL, Redis e API Server já estão prontos. O init é um serviço de execução única; não deve ficar rodando. Primeiro tente a inicialização normal do worker:</p><pre class="terminal-command"><code>docker compose ps -a airflow-init postgres redis airflow-apiserver airflow-worker</code></pre><pre class="terminal-command"><code>docker compose up -d airflow-worker</code></pre><p>Se o Compose insistir em aguardar/reprocessar dependências apesar de o init já ter concluído com sucesso, e você tiver confirmado que elas estão operacionais, inicie só o worker:</p><pre class="terminal-command"><code>docker compose up -d --no-deps airflow-worker</code></pre><pre class="terminal-command"><code>docker compose ps airflow-worker</code></pre><pre class="terminal-command"><code>docker compose logs --tail=100 airflow-worker</code></pre><p><code>--no-deps</code> pula as dependências do Compose: não inicializa o banco nem corrige um API Server indisponível. Use apenas para essa recuperação pontual. Se o init falhou, resolva a falha primeiro.</p></div>

   <h3>9. Publicando a primeira DAG</h3>
   <p>Crie o arquivo <code>dags/aula05_primeira_dag.py</code> com o conteúdo abaixo. O exemplo utiliza a interface pública <code>airflow.sdk</code> do Airflow 3.x:</p>
   <pre><code>from datetime import datetime

from airflow.sdk import dag, task


@dag(
    dag_id="aula05_primeira_dag",
    description="Primeira DAG executada no ambiente Docker Compose",
    schedule=None,
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=["airflow-academy", "laboratorio"],
)
def primeira_dag():

    @task
    def etapa_inicio():
        print("Ambiente Airflow pronto!")
        return "dados simulados"

    @task
    def etapa_processamento(valor):
        resultado = valor.upper()
        print(f"Resultado: {resultado}")
        return resultado

    @task
    def etapa_fim(resultado):
        print(f"Pipeline finalizado: {resultado}")

    etapa_fim(etapa_processamento(etapa_inicio()))


primeira_dag()</code></pre>
   <p>Como <code>schedule=None</code>, a DAG não será executada automaticamente por calendário. Depois que o DAG Processor identificar o arquivo e a DAG aparecer na interface, ative-a se necessário e dispare uma execução manual.</p>
   <p>Na interface:</p>
   <ol>
    <li>Localize <code>aula05_primeira_dag</code>.</li>
    <li>Abra os detalhes da DAG.</li>
    <li>Acione o disparo manual de uma execução.</li>
    <li>Observe o Graph ou Grid e confirme a sequência das três tarefas.</li>
    <li>Abra os logs de cada tarefa e identifique as mensagens impressas.</li>
   </ol>

<div class="callout"><b>Dica Prática — bind mount, permissões e importação</b><p>A pasta <code>dags/</code> é um bind mount: salvar um arquivo no host o disponibiliza no container sem rebuild nem reinício do Airflow. A descoberta e o parsing são periódicos; a DAG pode levar algum tempo para aparecer na interface. Confira o caminho dentro do DAG Processor:</p><pre class="terminal-command"><code>docker compose exec airflow-dag-processor ls -l /opt/airflow/dags/aula05_primeira_dag.py</code></pre><pre class="terminal-command"><code>docker compose exec airflow-dag-processor sh -c 'test -r /opt/airflow/dags/aula05_primeira_dag.py &amp;&amp; echo "Arquivo legivel pelo usuario do container"'</code></pre><pre class="terminal-command"><code>docker compose exec airflow-dag-processor airflow dags list-import-errors</code></pre><p>Um arquivo criado com <code>sudo</code> pode ficar como <code>root:root</code>. Isso não é suficiente, sozinho, para bloquear o Airflow: o problema aparece quando as permissões do arquivo ou dos diretórios impedem leitura/travessia pelo usuário do container. No Linux/WSL, corrija o dono e o grupo do arquivo conhecido:</p><pre class="terminal-command"><code>sudo chown "$(id -u):0" ~/airflow-academy-lab/dags/aula05_primeira_dag.py</code></pre><pre class="terminal-command"><code>chmod u+rw,g+r ~/airflow-academy-lab/dags/aula05_primeira_dag.py</code></pre><p>Se vários arquivos do seu laboratório estiverem afetados, revise o caminho antes da correção recursiva; use somente a pasta <code>dags/</code> deste projeto:</p><pre class="terminal-command"><code>sudo chown -R "$(id -u):0" ~/airflow-academy-lab/dags/</code></pre><p>Garanta também permissão de travessia nos diretórios. Não use <code>chmod 777</code> como solução geral. Se o arquivo estiver legível mas a DAG não aparecer, verifique os erros de importação e os logs do DAG Processor; ausência de erros ainda não comprova que um arquivo ignorado ou montado no local errado foi descoberto.</p></div>
<div class="callout"><b>Dica Prática — Log de Auditoria não é Log de Tarefa</b><p>O <b>Log de Auditoria</b> registra ações e eventos operacionais, como <code>trigger_dag_run</code>, <code>patch_dag</code> e <code>stuck in queued reschedule</code>. Ele ajuda a entender quem alterou o quê e quando; não é a saída dos <code>print()</code> da tarefa. A aba Events de uma DAG também pode reunir outros tipos de eventos: confira o contexto da tela.</p><p>Para abrir os <b>logs de execução</b>, entre na DAG, escolha uma execução e clique no quadradinho de status da tarefa na grade (verde se terminou com sucesso; outras cores indicam outros estados). Nos detalhes dessa <b>Task Instance</b>, abra <b>Logs</b>. Como alternativa, use <b>Instâncias de Tarefa / Task Instances</b>, selecione a tarefa de uma execução específica e então a aba <b>Logs</b>. Confira o run ID e a tentativa exibida.</p><p><b>Caminho de navegação:</b> DAG → execução específica → célula da tarefa → Logs. No exemplo, procure “Ambiente Airflow pronto!”, “Resultado:” e “Pipeline finalizado:”. Se a tarefa nunca chegou ao worker, pode não haver log de execução; nesse caso, investigue Scheduler e Worker pelo terminal.</p></div>

   <h3>10. Comandos úteis para o dia a dia</h3>
   <pre class="terminal-command"><code>docker compose exec airflow-scheduler airflow dags list</code></pre>
<pre class="terminal-command"><code>docker compose exec airflow-scheduler airflow info</code></pre>
<pre class="terminal-command"><code>docker compose logs --tail=100 airflow-scheduler</code></pre>
<pre class="terminal-command"><code>docker compose restart airflow-scheduler</code></pre>
<pre class="terminal-command"><code>docker compose down</code></pre>
<pre class="terminal-command"><code>docker compose up -d</code></pre>
   <div class="callout warning"><b>Cuidado com volumes</b><p><code>docker compose down</code> remove containers e redes do projeto, mas preserva os volumes nomeados. Já <code>docker compose down --volumes</code> remove também os volumes, incluindo o volume do PostgreSQL. Isso apaga o banco local e o histórico do laboratório. Use apenas quando quiser realmente recomeçar do zero.</p></div>

   <h3>11. Solução de problemas comuns</h3>
   <table>
    <thead><tr><th>Sintoma</th><th>Possível causa</th><th>Primeira investigação</th></tr></thead>
    <tbody>
     <tr><td>Containers reiniciando</td><td>Memória insuficiente, erro de configuração ou dependência indisponível.</td><td><code>docker compose logs --tail=200 nome-do-serviço</code></td></tr>
     <tr><td>Porta 8080 ocupada</td><td>Outro processo já utiliza a porta local.</td><td>Verifique o processo e altere o mapeamento de portas no Compose, se necessário.</td></tr>
     <tr><td>DAG não aparece</td><td>Erro de sintaxe/import, parsing ainda em andamento ou diretório não montado.</td><td>Consulte logs do <code>airflow-dag-processor</code>.</td></tr>
     <tr><td>Permissão negada em logs</td><td>UID/GID ou permissões dos diretórios no host.</td><td>Revise <code>AIRFLOW_UID</code> e permissões; não resolva com permissões abertas indiscriminadamente.</td></tr>
     <tr><td>Postgres unhealthy</td><td>Volume inconsistente, falta de recursos ou configuração inválida.</td><td>Consulte logs do serviço <code>postgres</code>.</td></tr>
     <tr><td>Task fica queued</td><td>Worker indisponível, broker ou dependências com problema.</td><td>Verifique Worker, Redis, Scheduler e logs relacionados.</td></tr>
    </tbody>
   </table>
   <p>Diagnostique antes de apagar volumes. A exclusão do volume pode eliminar evidências úteis e o histórico do banco.</p>

<div class="callout warning"><b>Resolução de Problemas — tarefa travada em queued</b><p>Neste laboratório com CeleryExecutor, um dos primeiros suspeitos é o <code>airflow-worker</code> que não iniciou após a falha de healthcheck do API Server. A tarefa pode permanecer na fila sem gerar logs. O timeout padrão <code>scheduler.task_queued_timeout</code> é 600 segundos (10 minutos); depois disso, pode haver reagendamento ou falha. <code>stuck in queued reschedule</code> é um sintoma desse caminho de recuperação, não a causa.</p><p>A mensagem <code>finished with state failed, but the task instance's state attribute is queued</code> também indica divergência de estado; ela não comprova, sozinha, que o worker parou. Confira:</p><pre class="terminal-command"><code>docker compose ps airflow-worker</code></pre><pre class="terminal-command"><code>docker compose logs --tail=100 airflow-worker</code></pre><pre class="terminal-command"><code>docker compose logs --tail=100 airflow-scheduler</code></pre><pre class="terminal-command"><code>docker compose ps redis</code></pre><p>Se o worker não estiver rodando, inicie-o pelo procedimento da seção 8 e espere ficar pronto. Se ele estiver ativo, investigue a conexão com Redis, filas Celery, capacidade do executor/worker, falta de memória e reinícios. Não aumente o timeout antes de entender por que nenhuma tarefa é consumida.</p><p>Após corrigir a causa, examine a execução antiga para evitar duplicidade: ela ainda pode ser consumida pelo worker recém-iniciado. Quando ela estiver encerrada e não houver tarefa ativa, dispare uma <b>nova execução manual</b> da DAG didática e confira o novo run ID. Ela deve sair de queued, passar por running e produzir os logs de cada etapa. Não marque tarefas como sucesso só para liberar a tela.</p></div>

   <h3>12. Exercício prático e critérios de conclusão</h3>
   <p>Execute o laboratório do início ao fim e marque cada etapa:</p>
   <div class="checklist">
    <label><input type="checkbox"> Verifiquei Docker e Docker Compose v2.</label>
    <label><input type="checkbox"> Criei a estrutura de diretórios do projeto.</label>
    <label><input type="checkbox"> Baixei o Compose oficial da versão 3.4.1.</label>
    <label><input type="checkbox"> Entendi o papel dos serviços PostgreSQL, Redis, API Server, Scheduler, DAG Processor, Worker e Triggerer.</label>
    <label><input type="checkbox"> Executei <code>docker compose config --quiet</code> sem erros.</label>
    <label><input type="checkbox"> Executei <code>docker compose up airflow-init</code> até a conclusão.</label>
    <label><input type="checkbox"> Subi o ambiente com <code>docker compose up -d</code>.</label>
    <label><input type="checkbox"> Acessei a interface em <code>http://localhost:8080</code>.</label>
    <label><input type="checkbox"> Publiquei e executei a DAG de exemplo.</label>
    <label><input type="checkbox"> Consultei logs e parei o ambiente preservando os volumes.</label>
   </div>
   <p><b>Desafio:</b> altere a DAG para adicionar uma quarta tarefa que valide o resultado final. Execute novamente e observe como o grafo e as Task Instances mudam.</p>

   <h3>13. Avaliação rápida</h3>
   <details><summary><b>1. Qual é o papel do PostgreSQL neste laboratório?</b></summary><p><b>Resposta:</b> Armazenar o metadata database do Airflow: metadados de DAGs, execuções, tarefas, conexões e outros registros operacionais. Não é o destino obrigatório dos dados de negócio processados pelos pipelines.</p></details>
   <details><summary><b>2. Por que o Compose utiliza Redis?</b></summary><p><b>Resposta:</b> Porque o ambiente utiliza CeleryExecutor, e o Redis atua como broker de mensagens entre o Scheduler e os Workers.</p></details>
   <details><summary><b>3. Qual serviço faz parsing dos arquivos de DAG?</b></summary><p><b>Resposta:</b> O DAG Processor. Ele é um componente separado na arquitetura Airflow 3.x.</p></details>
   <details><summary><b>4. O que acontece ao executar <code>docker compose down --volumes</code>?</b></summary><p><b>Resposta:</b> Além dos containers e redes, os volumes nomeados do projeto são removidos. O volume do PostgreSQL pode ser apagado, eliminando o banco local e seu histórico.</p></details>
   <details><summary><b>5. O quick-start oficial com Docker Compose é adequado para produção?</b></summary><p><b>Resposta:</b> Não. É um ambiente de aprendizagem e exploração. Produção exige desenho de segurança, disponibilidade, segredos, backups, observabilidade, capacidade e operação adequados.</p></details>

   <h3>14. Resumo e referências</h3>
   <ul>
    <li>Docker Compose descreve e executa um conjunto de serviços relacionados.</li>
    <li>O ambiente oficial de quick-start demonstra uma arquitetura Celery com Redis e PostgreSQL.</li>
    <li>Airflow 3.x precisa do API Server e do DAG Processor como componentes separados.</li>
    <li>Fernet e UID devem ser configurados antes do primeiro boot; preserve a chave entre reinicializações.</li>
    <li>Healthcheck, heartbeat e consumo de tarefas pelo worker são verificações diferentes.</li>
    <li>Logs de tarefa pertencem a uma execução e tentativa específicas; auditoria registra eventos.</li>
    <li>Volumes mantêm dados entre reinicializações; removê-los pode apagar o metadata database.</li>
    <li>O ambiente local serve para aprender e testar, não para ser promovido diretamente a produção.</li>
   </ul>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/howto/docker-compose/" target="_blank" rel="noopener">Documentação oficial — Running Airflow in Docker (3.4.1)</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/docker-compose.yaml" target="_blank" rel="noopener">Arquivo docker-compose.yaml oficial (3.4.1)</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/security/secrets/fernet.html" target="_blank" rel="noopener">Fernet e rotação de chaves — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/logging-monitoring/check-health.html" target="_blank" rel="noopener">Saúde dos componentes — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/troubleshooting.html" target="_blank" rel="noopener">Queued e divergência de estado — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/ui.html" target="_blank" rel="noopener">Interface e logs de instâncias — Airflow 3.4.1</a></li>
    <li><a href="https://docs.docker.com/compose/" target="_blank" rel="noopener">Documentação do Docker Compose</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/howto/docker-compose/index.html" target="_blank" rel="noopener">Quick-start Docker da documentação estável</a></li>
   </ul>
  </article>
  <aside class="lesson-aside">
   <div class="aside-card"><b>Roteiro sugerido</b><p>10 min: pré-requisitos e arquitetura.</p><p>15 min: estrutura e leitura do Compose.</p><p>15 min: inicialização e healthchecks.</p><p>25 min: primeira DAG.</p><p>15 min: logs, troubleshooting e desafio.</p><p>10 min: revisão.</p></div>
   <div class="aside-card"><b>Ambiente utilizado</b><p>Airflow 3.4.1 • CeleryExecutor • PostgreSQL • Redis • Docker Compose v2.</p></div>
   <div class="aside-card"><b>Critério de conclusão</b><p>Você consegue iniciar o ambiente do zero, explicar o papel de cada container, executar uma DAG e diagnosticar os problemas mais comuns.</p></div>
  </aside>
 </div>
</section>


<section class="panel lesson-complement" id="aula05-infografico" aria-labelledby="aula05-revisao-visual-titulo">
 <div class="eyebrow">Revisão visual · Aula 05</div>
 <figure class="lesson-figure" id="aula05-revisao-visual" aria-labelledby="aula05-revisao-visual-titulo">
  <h2 id="aula05-revisao-visual-titulo">Ambiente local com Docker Compose</h2>
  <p>Depois de estudar a aula, use este mapa para revisar os conceitos e relacioná-los ao laboratório.</p>
  <a href="assets/ilustracoes/aula05-ambiente-docker-compose.png" target="_blank" rel="noopener" aria-label="Abrir infográfico da aula 05 em tamanho original, em nova aba">
   <img src="assets/ilustracoes/aula05-ambiente-docker-compose.png" width="2720" height="1530" loading="lazy" decoding="async" alt="Infográfico em três colunas: preparação do ambiente e diretórios; serviços Airflow, PostgreSQL e Redis; persistência, publicação da DAG e diagnóstico.">
  </a>
  <figcaption>
   <p><a href="assets/ilustracoes/aula05-ambiente-docker-compose.png" target="_blank" rel="noopener">Ampliar infográfico (nova aba)</a> · <a href="assets/ilustracoes/aula05-ambiente-docker-compose.png" download>Baixar infográfico (.png)</a></p>
   <p><strong>Como ler o resumo:</strong> A arquitetura com Celery e Redis corresponde ao quick-start desta aula; outros Executors usam topologias diferentes. Reserve ao menos 4 GB para o Docker, idealmente 8 GB. A remoção de dados citada na imagem refere-se a docker compose down --volumes: ele remove volumes nomeados do projeto e anônimos, mas não apaga diretórios do host montados por bind mount nem volumes externos.</p>
   <details><summary>Descrição textual do infográfico</summary>
    <p>Prepare Docker Compose v2, memória disponível e as pastas dags, logs, plugins e config, com o arquivo .env na raiz.</p>
    <p>Inicialize o banco com airflow-init antes de subir os serviços. API Server, Scheduler, DAG Processor e workers têm funções diferentes; PostgreSQL guarda metadados e Redis atua como broker na topologia Celery.</p>
    <p>Confira a saúde dos serviços, coloque a DAG na pasta configurada e acompanhe a execução pela interface e pelos logs. Revise a configuração dos volumes antes de remover o ambiente: o banco local pode ser perdido.</p>
   </details>
   <p class="small">Para conferir os detalhes: <a href="https://airflow.apache.org/docs/apache-airflow/stable/howto/docker-compose/" target="_blank" rel="noopener">Docker Compose do Airflow</a> · <a href="https://docs.docker.com/reference/cli/docker/compose/down/" target="_blank" rel="noopener">Remoção de volumes no Compose</a>.</p>
  </figcaption>
 </figure>
</section>

<section class="panel lesson-complement" id="aula05-video" aria-labelledby="aula05-video-titulo">
 <div class="eyebrow">Material complementar · Aula 05</div>
 <h2 id="aula05-video-titulo">Vídeo: Ambiente local com Docker Compose</h2>
 <p>Revise a preparação do ambiente local. Acompanhe o roteiro escrito e execute os comandos no seu laboratório.</p>
 <p class="small">Duração aproximada: 7 min · Vídeo no YouTube</p>
 <iframe class="lesson-video-player" width="560" height="315" src="https://www.youtube-nocookie.com/embed/neKfcQ4IVyc?playsinline=1&amp;autoplay=0" title="Airflow Aula 05 | Ambiente local com Docker Compose" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
 <p><a class="btn alt" href="https://youtu.be/neKfcQ4IVyc" target="_blank" rel="noopener">Assistir no YouTube</a></p>
 <p class="small">A reprodução exige conexão com a internet. Se o player não carregar, use o link para assistir no YouTube.</p>
</section>


<section class="panel lesson-complement" id="aula05-podcast" aria-labelledby="aula05-podcast-titulo">
 <div class="eyebrow">Material complementar · Aula 05</div>
 <h2 id="aula05-podcast-titulo">Podcast: Airflow 3 no Docker Compose do zero</h2>
 <p>Use o áudio para revisar os conceitos da aula e retome o roteiro escrito para praticar os exemplos.</p>
 <p class="small">Duração aproximada: 16 min 13 s · Áudio em português</p>
 <audio class="lesson-podcast-player" controls preload="none" aria-label="Podcast da aula 05: Airflow 3 no Docker Compose do zero">
  <source src="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula05-airflow-3-no-docker-compose-do-zero.m4a" type="audio/mp4">
  Seu navegador não oferece reprodução de áudio. Use o link abaixo para baixar o podcast.
 </audio>
 <p><a class="btn alt" href="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula05-airflow-3-no-docker-compose-do-zero.m4a" download target="_blank" rel="noopener">Baixar podcast da aula 05 (.m4a)</a></p>
 <p class="small">O áudio é carregado da hospedagem e exige conexão. Baixe o podcast para ouvi-lo offline.</p>
</section>
