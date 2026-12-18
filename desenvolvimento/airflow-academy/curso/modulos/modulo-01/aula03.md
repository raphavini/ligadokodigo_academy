<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula03">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 1 • AULA 03</div>
  <h2>Arquitetura do Apache Airflow 3.x</h2>
  <p>Entenda como os componentes do Airflow trabalham em conjunto para descobrir DAGs, agendar execuções, distribuir tarefas, acompanhar estados e oferecer uma interface segura de operação.</p>
  <div class="lesson-meta"><span>90 minutos</span><span>Nível: fundamentos técnicos</span><span>Arquitetura + fluxos + análise de falhas</span><span>Airflow 3.x</span></div>
 </div>
 <div class="lesson-layout">
  <article class="lesson-content">
   <h3>1. Objetivos de aprendizagem</h3>
   <p>Ao concluir esta aula, você deverá conseguir:</p>
   <ul>
    <li>Descrever os componentes obrigatórios e opcionais de uma instalação Airflow 3.x.</li>
    <li>Diferenciar API Server, Scheduler, DAG Processor, Executor, Worker e Triggerer.</li>
    <li>Explicar como uma DAG sai do arquivo de código e chega à execução de uma Task Instance.</li>
    <li>Entender o papel do Metadata Database e por que tarefas não devem acessá-lo diretamente.</li>
    <li>Identificar quais componentes precisam acessar o DAG Bundle.</li>
    <li>Relacionar sintomas operacionais a possíveis componentes com problema.</li>
   </ul>

   <h3>2. A visão geral: Airflow é um conjunto de serviços</h3>
   <p>Uma instalação pequena pode parecer um único aplicativo, mas o Airflow é composto por processos com responsabilidades distintas. Separar essas responsabilidades permite escalar partes específicas, limitar privilégios e evitar que o código escrito pelo autor de uma DAG seja executado em contextos que não precisam dele.</p>
   <p>Na arquitetura 3.x, a instalação mínima inclui <strong>API Server, Scheduler, DAG Processor, DAG Bundle e Metadata Database</strong>. Workers e Triggerer entram conforme o executor e os recursos utilizados. O Executor é configurado no Scheduler e define como as tarefas serão encaminhadas para execução.</p>
   <div class="callout"><strong>Modelo mental:</strong> o DAG Processor interpreta a definição; o Scheduler decide quando e quais tarefas estão prontas; o Executor encaminha o trabalho; o Worker executa; a API Server fornece a interface de controle e comunicação; o banco guarda o estado durável.</div>

   <h3>3. Componentes da arquitetura</h3>
   <h4>3.1 API Server</h4>
   <p>É a porta de entrada para a interface web e para a API REST. Usuários consultam DAGs, inspecionam execuções, visualizam logs disponibilizados pela instalação e acionam operações autorizadas. No Airflow 3, o API Server também participa do protocolo de execução das tarefas: workers e código de tarefa usam a Task Execution API para interagir com recursos e reportar estado.</p>
   <ul>
    <li>Hospeda a interface de usuário e expõe a API REST pública.</li>
    <li>Atende as interações da UI com os metadados.</li>
    <li>É o ponto de acesso dos workers à API de execução e aos recursos do Airflow.</li>
    <li>Não precisa ler nem executar diretamente os arquivos das DAGs.</li>
   </ul>
   <div class="callout warning"><strong>Não confunda:</strong> API Server não é o Scheduler. A API recebe e apresenta operações; o Scheduler é responsável por avaliar o que deve ser agendado e enviado para execução.</div>

   <h4>3.2 DAG Processor</h4>
   <p>É o componente responsável por processar os arquivos das DAGs. Ele carrega o código Python, constrói a representação da DAG, identifica tarefas e dependências e persiste a representação serializada no banco de metadados para que os demais componentes possam trabalhar com ela.</p>
   <ul>
    <li>Lê os arquivos a partir do DAG Bundle configurado.</li>
    <li>Importa e interpreta o código Python das DAGs.</li>
    <li>Detecta erros de importação e problemas de definição.</li>
    <li>Serializa a estrutura da DAG e publica os metadados necessários.</li>
   </ul>
   <p>O processamento é separado do Scheduler no Airflow 3. Isso melhora o isolamento: o Scheduler não precisa executar o código Python fornecido pelo autor da DAG para tomar decisões de agendamento.</p>

   <h4>3.3 DAG Bundle</h4>
   <p>É a origem versionada ou sincronizada dos arquivos de DAG. Por padrão, pode ser um diretório local, mas a arquitetura permite outras estratégias de distribuição. O DAG Processor precisa ler o bundle para interpretar as definições; os workers precisam obter a versão correta do código quando uma Task Instance for executada.</p>
   <p>Em ambientes distribuídos, é importante que o worker execute a versão de DAG correspondente àquela que o Scheduler selecionou para a execução. Bundles com versionamento, como uma origem Git configurada, ajudam a evitar divergências entre o código analisado e o código executado.</p>

   <h4>3.4 Scheduler</h4>
   <p>É o coordenador do ciclo de agendamento. Consulta os metadados, acompanha DAG Runs e Task Instances, verifica dependências e regras de execução e decide quais tarefas estão prontas para serem enviadas ao Executor.</p>
   <ul>
    <li>Identifica DAG Runs que precisam ser criadas conforme o timetable e as configurações da DAG.</li>
    <li>Verifica dependências, estados anteriores, pools, limites de concorrência e disponibilidade.</li>
    <li>Seleciona Task Instances elegíveis e as encaminha ao Executor.</li>
    <li>Monitora o progresso por meio dos estados registrados no banco.</li>
   </ul>
   <p>O Scheduler não deve ser entendido como o processo que executa toda a lógica de negócio da sua pipeline. Sua responsabilidade central é decidir e coordenar.</p>

   <h4>3.5 Executor</h4>
   <p>O Executor é a estratégia de execução configurada para o Scheduler. Ele recebe as tarefas selecionadas e define como serão iniciadas: localmente, por uma fila de workers ou em pods, por exemplo. A escolha do Executor influencia a topologia, a escalabilidade, a operação e os requisitos de infraestrutura.</p>
   <ul>
    <li><strong>LocalExecutor:</strong> executa tarefas em processos locais no ambiente do Scheduler. É simples, mas compartilha recursos da máquina.</li>
    <li><strong>CeleryExecutor:</strong> distribui tarefas por uma fila para workers Celery, permitindo escalar workers separadamente.</li>
    <li><strong>KubernetesExecutor:</strong> cria pods para executar tarefas, oferecendo isolamento e elasticidade no cluster Kubernetes.</li>
   </ul>
   <p>Esses exemplos representam estratégias diferentes, não uma escala automática de qualidade. A escolha depende do volume, perfil das tarefas, operação disponível, custo e requisitos de isolamento.</p>

   <h4>3.6 Workers</h4>
   <p>Workers são os ambientes/processos que executam as Task Instances encaminhadas pelo Executor. Em uma instalação local, a execução pode ocorrer na mesma máquina; em arquiteturas distribuídas, workers podem estar em outras máquinas ou em pods efêmeros.</p>
   <p>O worker precisa ter o código e as dependências necessários para executar a tarefa. Também precisa acessar os serviços externos envolvidos no trabalho, como GCS, BigQuery, bancos de dados ou APIs, com as credenciais e permissões apropriadas. No Airflow 3, para interagir com recursos do próprio Airflow durante a execução, o código de tarefa usa a Task SDK e a Task Execution API, em vez de abrir uma sessão no banco de metadados.</p>

   <h4>3.7 Triggerer</h4>
   <p>É um componente opcional que executa triggers assíncronos para tarefas deferrable. Em vez de manter um worker ocupado enquanto aguarda um evento ou uma condição externa, a tarefa pode entrar em estado deferred e deixar o Triggerer acompanhar a espera de forma assíncrona.</p>
   <p>Exemplo: aguardar a conclusão de um processamento externo, a chegada de um arquivo ou uma condição remota. Quando o evento acontece, o Triggerer sinaliza o Scheduler, que pode retomar a tarefa. Nem toda instalação precisa de Triggerer: ele é necessário quando você utiliza operadores e padrões que fazem defer.</p>

   <h4>3.8 Metadata Database</h4>
   <p>É o repositório transacional do estado operacional do Airflow. Armazena informações sobre DAGs, DAG Runs, Task Instances, agendamentos, variáveis, conexões e outros metadados. PostgreSQL e MySQL são opções comuns para instalações reais, conforme a matriz de suporte da versão.</p>
   <p>Não é o data lake nem o warehouse da empresa. Ele não deve ser usado para armazenar tabelas analíticas ou transportar grandes volumes de dados de negócio. Seu papel é manter os metadados que permitem ao Airflow coordenar o workflow.</p>

   <h3>4. Como os componentes trabalham juntos</h3>
   <p>Considere uma DAG que extrai dados de uma API, grava arquivos no Cloud Storage e dispara uma transformação no BigQuery. O fluxo conceitual é:</p>
   <figure class="lesson-figure" id="aula03-fluxo-componentes" aria-labelledby="aula03-fluxo-componentes-titulo">
    <h4 id="aula03-fluxo-componentes-titulo">Da definição da DAG à execução das tarefas</h4>
    <a href="assets/ilustracoes/aula03-fluxo-componentes.jpg" target="_blank" rel="noopener" aria-label="Abrir o fluxo dos componentes do Airflow em tamanho original, em nova aba">
     <img src="assets/ilustracoes/aula03-fluxo-componentes.jpg" width="2688" height="1512" loading="lazy" decoding="async" alt="Fluxo conceitual dos componentes do Airflow: autor, DAG Bundle, DAG Processor, Scheduler, Metadata Database, Executor, API Server, Triggerer e Workers; tarefas consultam uma API externa, gravam no Cloud Storage e disparam transformação no BigQuery.">
    </a>
    <figcaption>
     <p><a href="assets/ilustracoes/aula03-fluxo-componentes.jpg" target="_blank" rel="noopener">Ampliar diagrama (nova aba)</a> · <a href="assets/ilustracoes/aula03-fluxo-componentes.jpg" download>Baixar diagrama (.jpg)</a></p>
     <p><strong>Leitura do fluxo:</strong> o DAG Processor grava a representação serializada no banco de metadados; o Scheduler consulta esse estado, seleciona as Task Instances elegíveis e as entrega ao Executor. O API Server atende a comunicação de execução dos workers. As tarefas do exemplo seguem a sequência API → Cloud Storage → BigQuery, conforme as dependências definidas na DAG.</p>
     <details><summary>Descrição textual do fluxo</summary>
      <pre class="code-block"><code>Autor publica os arquivos da DAG
          |
          v
DAG Bundle (código + versão)
          |
          v
DAG Processor -- interpreta e serializa --> Metadata DB
                                              ^
                                              |
API Server <------ consulta/ações ------> Scheduler
    ^                                         |
    |                                         v
    |                                   Executor seleciona
    |                                         |
    |                                         v
    +---- Task Execution API <---------- Worker(s)
                 |                         |
                 |                         +--> API externa / GCS / BigQuery
                 |
                 +---- estados, heartbeats, XComs e recursos

Triggerer (quando necessário) acompanha tarefas deferred
          e sinaliza a retomada ao Scheduler</code></pre>
     </details>
    </figcaption>
   </figure>
   <p>O desenho é intencionalmente conceitual: os detalhes de comunicação variam conforme o Executor e o tipo de implantação. O ponto essencial é distinguir o plano de controle (definição, agendamento, estado e coordenação) do plano de execução (código da tarefa e chamadas aos sistemas externos).</p>

   <h3>5. O ciclo completo de uma Task Instance</h3>
   <ol>
    <li><strong>Descoberta:</strong> o DAG Processor encontra e interpreta a definição da DAG no bundle.</li>
    <li><strong>Disponibilidade:</strong> a estrutura serializada e os metadados ficam disponíveis para o Scheduler.</li>
    <li><strong>Agendamento:</strong> o Scheduler cria ou acompanha o DAG Run e avalia as dependências das tarefas.</li>
    <li><strong>Elegibilidade:</strong> quando as condições são satisfeitas e há capacidade, a Task Instance pode ser selecionada.</li>
    <li><strong>Despacho:</strong> o Scheduler entrega a execução ao Executor.</li>
    <li><strong>Execução:</strong> o ambiente Worker inicia o código da tarefa usando a versão de DAG e as dependências adequadas.</li>
    <li><strong>Comunicação:</strong> a tarefa interage com a Task Execution API para obter recursos do Airflow e reportar seu progresso.</li>
    <li><strong>Conclusão:</strong> o estado é persistido; o Scheduler reavalia as tarefas downstream e o estado do DAG Run.</li>
   </ol>

   <h3>6. Airflow 2.x versus Airflow 3.x: o que muda arquiteturalmente?</h3>
   <div class="table-wrap"><table><thead><tr><th>Aspecto</th><th>Airflow 2.x (visão tradicional)</th><th>Airflow 3.x</th></tr></thead><tbody>
    <tr><td>Interface web</td><td>Webserver dedicado</td><td>API Server fornece a UI e a API REST</td></tr>
    <tr><td>Processamento de DAGs</td><td>Tradicionalmente acoplado ao Scheduler em muitos deployments</td><td>DAG Processor separado e obrigatório</td></tr>
    <tr><td>Comunicação de tarefas</td><td>Arquitetura com maior proximidade e acesso interno ao banco</td><td>Task Execution API; workers não acessam diretamente o Metadata DB</td></tr>
    <tr><td>Origem do código</td><td>Distribuição de arquivos DAG conforme a topologia</td><td>DAG Bundles, com possibilidade de controlar versões do código</td></tr>
    <tr><td>Segurança</td><td>Maior cuidado para isolar código de DAG e componentes centrais</td><td>Separação reforçada entre processamento de DAG, API, Scheduler e execução</td></tr>
   </tbody></table></div>
   <p>Não interprete a tabela como se todas as instalações 2.x tivessem exatamente a mesma topologia. Ela resume a arquitetura tradicional e as mudanças centrais introduzidas na linha 3.x. Ao migrar, valide também compatibilidade de providers, operadores, plugins, autenticação e integrações.</p>

   <h3>7. O que não deve acontecer: limites e boas práticas</h3>
   <ul>
    <li>Não use o Metadata Database como banco de negócio ou destino analítico.</li>
    <li>Não faça uma tarefa transportar grandes DataFrames ou arquivos por XCom. Armazene o artefato em GCS, S3 ou outro storage e passe apenas uma referência pequena.</li>
    <li>Não coloque processamento pesado dentro do Scheduler ou do DAG Processor.</li>
    <li>Não suponha que o API Server executa suas tarefas: ele oferece interfaces de controle e comunicação.</li>
    <li>Não instale dependências somente no ambiente de autoria se elas também forem necessárias no Worker.</li>
    <li>Não conceda ao código de tarefa acesso amplo ao banco de metadados; utilize as interfaces suportadas e permissões mínimas.</li>
   </ul>
   <div class="callout"><strong>Aplicação no projeto integrador GCP:</strong> Airflow coordena a sequência; GCS armazena os arquivos; Dataproc executa transformações distribuídas quando necessário; BigQuery executa consultas e mantém as tabelas analíticas. O Scheduler não deve ler e processar grandes volumes de dados.</div>

   <h3>8. Diagnóstico: qual componente investigar?</h3>
   <div class="table-wrap"><table><thead><tr><th>Sintoma</th><th>Primeiro componente a investigar</th><th>Verificações iniciais</th></tr></thead><tbody>
    <tr><td>DAG não aparece ou apresenta erro de importação</td><td>DAG Processor / DAG Bundle</td><td>Logs de parsing, sintaxe, imports, dependências e sincronização do bundle.</td></tr>
    <tr><td>DAG aparece, mas o agendamento não ocorre</td><td>Scheduler</td><td>Agenda, pausa, timetable, dependências, limites de concorrência e logs.</td></tr>
    <tr><td>Task Instance fica queued por muito tempo</td><td>Executor / Workers / capacidade</td><td>Fila, slots, pools, workers ativos, recursos e conectividade.</td></tr>
    <tr><td>Task Instance inicia e falha durante a execução</td><td>Worker / código da tarefa</td><td>Log da tarefa, dependências, credenciais, rede, bundle e serviços externos.</td></tr>
    <tr><td>UI ou API não responde</td><td>API Server</td><td>Saúde do processo, autenticação, proxy, rede e conexão com metadados.</td></tr>
    <tr><td>Tarefas deferred não retomam</td><td>Triggerer</td><td>Triggerer ativo, logs, triggers e conectividade com o evento esperado.</td></tr>
    <tr><td>Erros de persistência ou indisponibilidade geral</td><td>Metadata Database</td><td>Conectividade, credenciais, espaço, conexões, locks e saúde do banco.</td></tr>
   </tbody></table></div>
   <p>Essas associações são pontos de partida, não diagnósticos definitivos. Um mesmo sintoma pode ter causas em mais de um componente. Sempre correlacione horário, DAG Run, Task Instance, logs e métricas.</p>

   <h3>9. Exercício guiado: rastreando uma execução</h3>
   <p>Imagine a DAG <code>carga_clientes_diaria</code>, com três tarefas:</p>
   <pre class="code-block"><code>extrair_api >> salvar_gcs >> carregar_bigquery</code></pre>
   <p>Uma execução foi disparada manualmente. A primeira tarefa concluiu; a segunda está em estado <code>queued</code>; a terceira ainda não iniciou.</p>
   <ol>
    <li>O DAG Processor é responsável por executar a extração? <strong>Não.</strong> Ele interpreta a definição da DAG.</li>
    <li>Quem decide se <code>salvar_gcs</code> está pronta para ser enviada? <strong>Scheduler</strong>, considerando dependências e capacidade.</li>
    <li>Quem encaminha a execução de acordo com a estratégia configurada? <strong>Executor</strong>.</li>
    <li>Quem executa o código que grava o arquivo? <strong>Worker</strong> ou o ambiente de execução correspondente ao Executor.</li>
    <li>Por que <code>carregar_bigquery</code> não iniciou? <strong>Porque depende de <code>salvar_gcs</code></strong> e ainda não está elegível.</li>
   </ol>
   <div class="callout"><strong>Desafio:</strong> se a tarefa está queued, não comece alterando o código Python. Primeiro investigue Executor, capacidade, filas, pools e disponibilidade dos Workers.</div>

   <h3>10. Avaliação rápida</h3>
   <div class="quiz">
    <p><strong>1. Qual componente interpreta os arquivos Python das DAGs e serializa sua estrutura?</strong></p>
    <label><input type="radio" name="a3q1" value="a"> API Server</label>
    <label><input type="radio" name="a3q1" value="b"> DAG Processor</label>
    <label><input type="radio" name="a3q1" value="c"> Worker</label>
    <button class="btn small" onclick="checkQuiz('a3q1','b','a3f1')">Verificar</button><p class="feedback" id="a3f1"></p>
   </div>
   <div class="quiz">
    <p><strong>2. Qual é a principal responsabilidade do Scheduler?</strong></p>
    <label><input type="radio" name="a3q2" value="a"> Executar transformações pesadas de dados</label>
    <label><input type="radio" name="a3q2" value="b"> Hospedar a interface web</label>
    <label><input type="radio" name="a3q2" value="c"> Avaliar agendamentos e dependências e encaminhar tarefas elegíveis</label>
    <button class="btn small" onclick="checkQuiz('a3q2','c','a3f2')">Verificar</button><p class="feedback" id="a3f2"></p>
   </div>
   <div class="quiz">
    <p><strong>3. No Airflow 3.x, como o código da tarefa deve interagir com recursos do Airflow durante a execução?</strong></p>
    <label><input type="radio" name="a3q3" value="a"> Abrindo uma sessão SQLAlchemy diretamente no Metadata DB</label>
    <label><input type="radio" name="a3q3" value="b"> Usando a Task SDK e a Task Execution API</label>
    <label><input type="radio" name="a3q3" value="c"> Gravando estados diretamente em arquivos locais</label>
    <button class="btn small" onclick="checkQuiz('a3q3','b','a3f3')">Verificar</button><p class="feedback" id="a3f3"></p>
   </div>
   <div class="quiz">
    <p><strong>4. Qual componente acompanha triggers de tarefas deferrable?</strong></p>
    <label><input type="radio" name="a3q4" value="a"> Triggerer</label>
    <label><input type="radio" name="a3q4" value="b"> DAG Processor</label>
    <label><input type="radio" name="a3q4" value="c"> Metadata Database</label>
    <button class="btn small" onclick="checkQuiz('a3q4','a','a3f4')">Verificar</button><p class="feedback" id="a3f4"></p>
   </div>
   <div class="quiz">
    <p><strong>5. Em uma arquitetura distribuída, qual componente executa o código da Task Instance?</strong></p>
    <label><input type="radio" name="a3q5" value="a"> API Server</label>
    <label><input type="radio" name="a3q5" value="b"> Worker (ou ambiente de execução correspondente)</label>
    <label><input type="radio" name="a3q5" value="c"> Metadata Database</label>
    <button class="btn small" onclick="checkQuiz('a3q5','b','a3f5')">Verificar</button><p class="feedback" id="a3f5"></p>
   </div>

   <h3>11. Resumo da aula</h3>
   <ul>
    <li><strong>DAG Bundle:</strong> disponibiliza o código e sua versão.</li>
    <li><strong>DAG Processor:</strong> interpreta e serializa as DAGs.</li>
    <li><strong>Scheduler:</strong> avalia agenda, dependências e elegibilidade.</li>
    <li><strong>Executor:</strong> aplica a estratégia de encaminhamento e execução.</li>
    <li><strong>Worker:</strong> executa o código das tarefas.</li>
    <li><strong>API Server:</strong> oferece UI, API REST e interface de execução.</li>
    <li><strong>Triggerer:</strong> acompanha tarefas deferrable.</li>
    <li><strong>Metadata DB:</strong> mantém o estado operacional do Airflow.</li>
   </ul>
   <figure class="lesson-figure" id="aula03-revisao-visual" aria-labelledby="aula03-revisao-visual-titulo">
    <h4 id="aula03-revisao-visual-titulo">Revisão visual: arquitetura do Airflow 3.x</h4>
    <p>Relacione os componentes à sequência de execução e use o quadro de diagnóstico para revisar por onde começar uma investigação.</p>
    <a href="assets/ilustracoes/aula03-arquitetura-airflow3.png" target="_blank" rel="noopener" aria-label="Abrir o infográfico de arquitetura do Airflow 3.x em tamanho original, em nova aba">
     <img src="assets/ilustracoes/aula03-arquitetura-airflow3.png" width="2720" height="1530" loading="lazy" decoding="async" alt="Infográfico sobre a arquitetura do Apache Airflow 3.x: componentes, oito etapas entre descoberta da DAG e conclusão da tarefa, comparação com Airflow 2.x e pontos iniciais para diagnóstico de falhas.">
    </a>
    <figcaption>
     <p><a href="assets/ilustracoes/aula03-arquitetura-airflow3.png" target="_blank" rel="noopener">Ampliar infográfico (nova aba)</a> · <a href="assets/ilustracoes/aula03-arquitetura-airflow3.png" download>Baixar infográfico (.png)</a></p>
     <p><strong>Como ler o resumo:</strong> DAG Bundles podem oferecer versionamento, conforme a implementação; uma pasta local não garante versões históricas. O parsing no Airflow 2.x podia ser separado em algumas configurações. Na conclusão de uma tarefa, o Scheduler reavalia as downstream: elas só ficam elegíveis quando suas regras de execução e demais condições são atendidas.</p>
     <details><summary>Descrição textual do infográfico</summary>
      <p>O DAG Processor lê o código do bundle e disponibiliza a estrutura serializada no Metadata Database. O Scheduler acompanha os DAG Runs e avalia dependências, regras e capacidade. O Executor aplica a estratégia de execução e o ambiente Worker executa a Task Instance. Durante a execução, a Task SDK e a Task Execution API oferecem acesso suportado aos recursos do Airflow, sem acesso direto do código de tarefa ao banco de metadados. O API Server oferece UI e APIs; o Triggerer acompanha esperas assíncronas de tarefas deferrable.</p>
      <p>Para diagnosticar: DAG ausente ou erro de importação indica investigar DAG Processor e bundle; agendamento parado, Scheduler; tarefa queued, Executor, workers, pools e capacidade; falha durante execução, código, dependências, credenciais e rede; UI ou API indisponível, API Server e sua infraestrutura. São hipóteses iniciais que devem ser correlacionadas aos logs.</p>
     </details>
    </figcaption>
   </figure>
   <h3>12. Referências oficiais</h3>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/overview.html" target="_blank" rel="noopener">Architecture Overview — Airflow 3.x</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/installation/upgrading_to_airflow3.html" target="_blank" rel="noopener">Upgrading to Airflow 3 — mudanças arquiteturais</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/administration-and-deployment/dagfile-processing.html" target="_blank" rel="noopener">DAG File Processing</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/executor/index.html" target="_blank" rel="noopener">Executors</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/authoring-and-scheduling/deferring.html" target="_blank" rel="noopener">Deferrable Operators & Triggers</a></li>
   </ul>
   <div class="callout success"><strong>Critério de conclusão:</strong> você consegue desenhar o caminho entre o arquivo da DAG e a execução de uma Task Instance, explicar o papel de cada componente e indicar por onde começaria a investigar uma falha de parsing, agendamento, execução ou interface.</div>
  </article>
  <aside class="lesson-aside">
   <div class="aside-card"><b>Roteiro sugerido</b><ul><li>10 min — visão geral e responsabilidades.</li><li>25 min — componentes centrais.</li><li>15 min — fluxo de execução.</li><li>15 min — diferenças 2.x e 3.x.</li><li>15 min — diagnóstico e boas práticas.</li><li>10 min — exercício e avaliação.</li></ul></div>
   <div class="aside-card"><b>Conceitos-chave</b><p>API Server • DAG Bundle • DAG Processor • Scheduler • Executor • Worker • Triggerer • Metadata DB • Task Execution API.</p></div>
   <div class="aside-card"><b>Critério de conclusão</b><p>Você sabe explicar quem interpreta, quem agenda, quem encaminha, quem executa e quem acompanha o estado de uma tarefa no Airflow 3.x.</p></div>
  </aside>
 </div>
</section>

<section class="panel lesson-complement" id="aula03-podcast" aria-labelledby="aula03-podcast-titulo">
 <div class="eyebrow">Material complementar · Aula 03</div>
 <h2 id="aula03-podcast-titulo">Podcast: Arquitetura interna do Apache Airflow 3</h2>
 <p>Reforce o papel dos componentes e acompanhe o caminho entre a definição da DAG e a execução das tarefas. Use o áudio para revisar após a leitura.</p>
 <p class="small">Duração aproximada: 16 min 44 s · Áudio em português</p>
 <audio class="lesson-podcast-player" controls preload="none" aria-label="Podcast da aula 03: Arquitetura interna do Apache Airflow 3">
  <source src="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula03-arquitetura-interna-do-apache-airflow-3.m4a" type="audio/mp4">
  Seu navegador não oferece reprodução de áudio. Use o link abaixo para baixar o podcast.
 </audio>
 <p><a class="btn alt" href="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula03-arquitetura-interna-do-apache-airflow-3.m4a" download target="_blank" rel="noopener">Baixar podcast da aula 03 (.m4a)</a></p>
 <p class="small">O áudio é carregado da hospedagem e exige conexão. Baixe o podcast para ouvi-lo offline.</p>
</section>

<section class="panel lesson-complement" id="aula03-video" aria-labelledby="aula03-video-titulo">
 <div class="eyebrow">Material complementar · Aula 03</div>
 <h2 id="aula03-video-titulo">Vídeo: Arquitetura do Apache Airflow 3</h2>
 <p>Assista ao vídeo como complemento ao estudo da aula 03. Pause e retome o infográfico para relacionar cada componente à sua responsabilidade.</p>
 <p class="small">Duração aproximada: 7 min 53 s · Vídeo no YouTube</p>
 <iframe class="lesson-video-player" width="560" height="315" src="https://www.youtube-nocookie.com/embed/fw01ry_StqM?playsinline=1&amp;autoplay=0" title="Airflow Aula 03 | Arquitetura do Apache Airflow 3" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
 <p><a class="btn alt" href="https://youtu.be/fw01ry_StqM" target="_blank" rel="noopener">Assistir no YouTube</a></p>
 <p class="small">A reprodução exige conexão com a internet. Se o player não carregar, use o link para assistir no YouTube.</p>
</section>
