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
   <pre><code>docker --version
docker compose version
docker info</code></pre>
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

   <h3>5. Baixando o Compose oficial</h3>
   <p>Para evitar copiar um YAML desatualizado ou omitir configurações importantes, vamos baixar o arquivo fornecido pela documentação oficial. Esta aula fixa a versão <b>Airflow 3.4.1</b> como referência do laboratório; em um curso publicado, registre sempre a versão exata utilizada.</p>
   <p><b>Linux, macOS ou terminal WSL:</b></p>
   <pre><code>mkdir -p airflow-academy-lab
cd airflow-academy-lab

curl -LfO https://airflow.apache.org/docs/apache-airflow/3.4.1/docker-compose.yaml

mkdir -p dags logs plugins config
printf "AIRFLOW_UID=50000\n" > .env</code></pre>
   <p><b>Windows PowerShell:</b></p>
   <pre><code>New-Item -ItemType Directory -Force airflow-academy-lab
Set-Location airflow-academy-lab

Invoke-WebRequest `
  -Uri "https://airflow.apache.org/docs/apache-airflow/3.4.1/docker-compose.yaml" `
  -OutFile "docker-compose.yaml"

New-Item -ItemType Directory -Force dags, logs, plugins, config
Set-Content -Path .env -Value "AIRFLOW_UID=50000"</code></pre>
   <p>O arquivo oficial define os serviços, redes, volumes, healthchecks e dependências. Abra-o no editor e localize os blocos <code>x-airflow-common</code> e <code>services</code>. Não altere tudo de uma vez: primeiro compreenda a configuração fornecida.</p>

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
   <pre><code>docker compose config --quiet</code></pre>
   <p>Se o comando retornar sem erro, o Compose conseguiu interpretar o YAML e resolver as variáveis disponíveis.</p>
   <p><b>Etapa 2 — inicializar o Airflow:</b></p>
   <pre><code>docker compose up airflow-init</code></pre>
   <p>Esse serviço executa a preparação inicial, incluindo as migrações necessárias do metadata database e a criação do usuário de acesso prevista pelo quick-start. Aguarde o processo terminar com código de saída zero. Não inicie o cluster ignorando falhas nessa etapa.</p>
   <p><b>Etapa 3 — subir os serviços:</b></p>
   <pre><code>docker compose up -d</code></pre>
   <p>O modo <code>-d</code> mantém os containers em segundo plano. Na primeira execução, o Docker pode precisar baixar imagens, portanto o tempo de espera depende da conexão e da máquina.</p>

   <h3>8. Conferindo a saúde dos containers</h3>
   <pre><code># Lista containers do projeto
docker compose ps

# Acompanha logs de todos os serviços
docker compose logs -f

# Acompanha apenas o Scheduler
docker compose logs -f airflow-scheduler

# Acompanha o DAG Processor
docker compose logs -f airflow-dag-processor

# Acompanha o API Server
docker compose logs -f airflow-apiserver</code></pre>
   <p>Procure estados <code>healthy</code> nos serviços que possuem healthcheck. Um container em execução (<code>Up</code>) não significa necessariamente que a aplicação dentro dele está pronta para receber requisições.</p>
   <p>Abra <code>http://localhost:8080</code> no navegador. No quick-start oficial, o usuário e a senha iniciais são <code>airflow</code> e <code>airflow</code>. São credenciais didáticas; não as use fora do laboratório.</p>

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

   <h3>10. Comandos úteis para o dia a dia</h3>
   <pre><code># Listar DAGs reconhecidas
docker compose exec airflow-scheduler airflow dags list

# Verificar informações da instalação
docker compose exec airflow-scheduler airflow info

# Ver logs recentes de um serviço
docker compose logs --tail=100 airflow-scheduler

# Reiniciar um serviço
docker compose restart airflow-scheduler

# Parar containers, preservando volumes
docker compose down

# Subir novamente
docker compose up -d</code></pre>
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
    <li>Volumes mantêm dados entre reinicializações; removê-los pode apagar o metadata database.</li>
    <li>O ambiente local serve para aprender e testar, não para ser promovido diretamente a produção.</li>
   </ul>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/howto/docker-compose/" target="_blank" rel="noopener">Documentação oficial — Running Airflow in Docker (3.4.1)</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/docker-compose.yaml" target="_blank" rel="noopener">Arquivo docker-compose.yaml oficial (3.4.1)</a></li>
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
