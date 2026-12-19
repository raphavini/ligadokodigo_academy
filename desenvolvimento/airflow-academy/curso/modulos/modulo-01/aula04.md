<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula04">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 1 • AULA 04</div>
  <h2>O que mudou no Apache Airflow 3.x?</h2>
  <p>Conheça as mudanças de arquitetura, APIs, agendamento e integrações que afetam quem desenvolve, mantém e migra pipelines. O objetivo é entender não apenas o que mudou, mas por que essas mudanças existem e como se preparar.</p>
  <div class="lesson-meta"><span>60 minutos</span><span>Nível: iniciante a intermediário</span><span>Teoria + comparação + exercício</span><span>Airflow 3.x</span></div>
 </div>
 <div class="lesson-layout">
  <article class="lesson-content">
   <h3>1. Objetivos de aprendizagem</h3>
   <p>Ao final desta aula, você deverá conseguir:</p>
   <ul>
    <li>Explicar a motivação por trás das principais mudanças do Airflow 3.</li>
    <li>Adotar <code>airflow.sdk</code> como interface pública para autoria de DAGs e tarefas.</li>
    <li>Entender a Task Execution API e por que tarefas não devem acessar diretamente o banco de metadados.</li>
    <li>Reconhecer Assets, DAG Bundles, versionamento de DAGs e mudanças de CLI.</li>
    <li>Identificar incompatibilidades comuns ao migrar de Airflow 2.x.</li>
    <li>Montar um plano seguro de migração e validação.</li>
   </ul>

   <h3>2. Por que o Airflow 3 existe?</h3>
   <p>O Airflow 3 representa uma evolução arquitetural importante. O projeto buscou separar melhor a definição dos workflows, os serviços centrais e o ambiente em que as tarefas são executadas. Isso reduz o acoplamento entre o código das DAGs e os detalhes internos da plataforma.</p>
   <p>Essa separação favorece isolamento, segurança, portabilidade e a possibilidade de executar tarefas em ambientes diferentes daqueles que hospedam o Scheduler e o API Server. A mudança não significa que todo pipeline automaticamente ficará mais rápido: os benefícios aparecem quando a arquitetura e as integrações são utilizadas corretamente.</p>

   <div class="callout"><b>Ideia central</b><p>Airflow 3 não é apenas uma troca de versão. É uma mudança de contrato: autores de DAGs devem usar interfaces públicas, e tarefas devem conversar com os serviços do Airflow por interfaces suportadas, em vez de depender de detalhes internos.</p></div>

   <h3>3. Nova interface pública: <code>airflow.sdk</code></h3>
   <p>No Airflow 2, era comum importar objetos de módulos internos, por exemplo <code>airflow.models</code> ou <code>airflow.decorators</code>. No Airflow 3, a interface recomendada e pública para autoria de DAGs é o namespace <code>airflow.sdk</code>.</p>
   <div class="compare-grid">
    <div class="compare-card"><b>Estilo legado (Airflow 2)</b><pre><code>from airflow import DAG
from airflow.decorators import task</code></pre><p>Imports distribuídos por módulos históricos do core.</p></div>
    <div class="compare-card"><b>Interface pública (Airflow 3)</b><pre><code>from airflow.sdk import DAG, task</code></pre><p>Contrato explícito e desacoplado dos módulos internos.</p></div>
   </div>
   <p>Exemplo de DAG usando a interface atual:</p>
   <pre><code>from datetime import datetime
from airflow.sdk import dag, task

@dag(
    dag_id="exemplo_airflow_3",
    schedule="@daily",
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=["academy", "migracao"],
)
def pipeline():
    @task
    def extrair():
        return {"registros": 120}

    @task
    def validar(resultado):
        assert resultado["registros"] > 0

    validar(extrair())

pipeline()</code></pre>
   <p>O ponto principal não é a sintaxe do decorator: é a dependência de uma API pública, com compromisso de estabilidade documentado. Evite importar classes internas apenas porque elas estão disponíveis no ambiente.</p>

   <h3>4. Task Execution API: tarefas desacopladas do banco</h3>
   <p>Uma mudança estrutural do Airflow 3 é a separação entre o código da tarefa e o banco de metadados. Em vez de acessar tabelas ou sessões SQLAlchemy diretamente, o runtime da tarefa utiliza a Task Execution API para operações como atualização de estado, heartbeat, leitura de recursos e comunicação de XComs.</p>
   <ul>
    <li><b>Antes:</b> implementações customizadas podiam depender de objetos internos e acesso direto ao banco.</li>
    <li><b>Agora:</b> a tarefa utiliza o Task SDK e os mecanismos suportados pelo Airflow.</li>
    <li><b>Resultado esperado:</b> menor acoplamento, melhor isolamento e maior flexibilidade para execução remota.</li>
   </ul>
   <div class="callout warning"><b>Atenção</b><p>Não construa uma integração nova consultando diretamente as tabelas do metadata database. Para automações externas, prefira a Stable REST API ou o cliente Python oficial. Dentro das tarefas, utilize o Task SDK e o contexto disponibilizado pelo Airflow.</p></div>

   <h3>5. Assets substituem o conceito de Datasets?</h3>
   <p>Airflow 2.4 introduziu Datasets para agendamento orientado a dados. No Airflow 3, o conceito evolui para <b>Assets</b>, com semântica e capacidades ampliadas. Assets representam recursos produzidos ou consumidos por workflows e permitem expressar dependências orientadas à atualização desses recursos.</p>
   <div class="compare-grid">
    <div class="compare-card"><b>Airflow 2.x — Dataset</b><p>Representa um recurso identificado por URI e pode disparar DAGs quando atualizado.</p><pre><code>from airflow.datasets import Dataset

dados = Dataset(
    "gs://lake/raw/vendas"
)</code></pre></div>
    <div class="compare-card"><b>Airflow 3.x — Asset</b><p>Conceito ampliado, integrado ao modelo de eventos e à interface pública.</p><pre><code>from airflow.sdk import Asset

dados = Asset(
    "gs://lake/raw/vendas"
)</code></pre></div>
   </div>
   <p>Em migrações, revise imports, declarações de outlets/inlets, acesso a eventos e DAGs consumidoras. Não faça apenas uma substituição textual: valide a semântica do evento e o comportamento do agendamento.</p>

   <h3>6. DAG Bundles e versionamento de DAGs</h3>
   <p>O Airflow 3 fortalece a forma como o código das DAGs é disponibilizado e identificado ao longo do tempo. <b>DAG Bundles</b> permitem organizar e fornecer o código das DAGs a partir de fontes configuradas, em vez de pressupor um único diretório compartilhado. Isso é relevante para deployments com repositórios, sincronização e estratégias de publicação distintas.</p>
   <p>O versionamento de DAGs registra mudanças na estrutura dos workflows, como alteração de dependências e tarefas. Esse histórico ajuda a interpretar execuções antigas e dá suporte a operações como backfills com maior rastreabilidade.</p>
   <p>Na prática, planeje:</p>
   <ul>
    <li>Como o código chega ao ambiente de parsing e execução.</li>
    <li>Como uma versão publicada é identificada e promovida entre ambientes.</li>
    <li>Como investigar uma execução que foi criada com uma versão anterior da DAG.</li>
    <li>Como armazenar dependências e código customizado de forma reproduzível.</li>
   </ul>

   <h3>7. Mudanças em componentes e comandos</h3>
   <p>Algumas mudanças são visíveis na operação da plataforma e em scripts de administração.</p>
   <table>
    <thead><tr><th>Área</th><th>Airflow 2.x</th><th>Airflow 3.x</th><th>Impacto</th></tr></thead>
    <tbody>
     <tr><td>Interface web</td><td>Webserver</td><td>API Server</td><td>Atualizar comandos e configuração de serviços.</td></tr>
     <tr><td>Parsing de DAGs</td><td>Podia estar integrado ao Scheduler</td><td>DAG Processor independente</td><td>Provisionar e monitorar o processo separado.</td></tr>
     <tr><td>CLI remota</td><td>Comandos concentrados no CLI <code>airflow</code></td><td>CLI local e <code>airflowctl</code> para operações remotas</td><td>Revisar scripts e automações.</td></tr>
     <tr><td>Inicialização/migração do banco</td><td><code>db init</code> / <code>db upgrade</code></td><td><code>db migrate</code></td><td>Atualizar procedimentos operacionais.</td></tr>
     <tr><td>Executor sequencial</td><td><code>SequentialExecutor</code></td><td>Removido</td><td>Usar alternativa adequada, como LocalExecutor.</td></tr>
    </tbody>
   </table>
   <p>O antigo Webserver foi substituído pelo API Server, que serve a interface web e endpoints de API. O DAG Processor deve ser executado separadamente. Em ambientes de desenvolvimento e produção, esses processos precisam estar contemplados no deployment e na observabilidade.</p>

   <h3>8. Mudanças de comportamento que podem surpreender</h3>
   <ul>
    <li><b>Catchup:</b> o padrão de <code>catchup_by_default</code> passou a ser <code>False</code>. Não presuma que períodos anteriores serão processados automaticamente.</li>
    <li><b>Timetables:</b> o padrão de interpretação de cron mudou; revise se seu workflow depende de intervalos de dados ou de disparos em horários específicos.</li>
    <li><b>Contexto:</b> variáveis históricas como <code>execution_date</code> e diversos atalhos de datas foram removidos. Prefira <code>logical_date</code>, <code>data_interval_start</code> e <code>data_interval_end</code>, conforme a necessidade.</li>
    <li><b>SLAs:</b> o mecanismo antigo de SLAs foi removido. Reavalie alertas e requisitos de prazo usando os recursos disponíveis na versão adotada.</li>
    <li><b>SubDAGs:</b> foram removidas; use TaskGroups para organizar tarefas sem criar DAGs aninhadas.</li>
    <li><b>Providers:</b> operadores antes incluídos no core foram movidos para providers, incluindo componentes do provider Standard. Instale e fixe versões compatíveis explicitamente.</li>
   </ul>
   <div class="callout"><b>Não confunda</b><p>TaskGroup é uma forma de organização visual e lógica de tarefas dentro da mesma DAG. Ele não cria um workflow independente nem substitui uma DAG filha em termos de isolamento operacional.</p></div>

   <h3>9. Estratégia de migração de Airflow 2.x para 3.x</h3>
   <p>Uma migração segura deve ser tratada como projeto de compatibilidade, não como simples atualização de imagem Docker.</p>
   <ol>
    <li><b>Inventariar:</b> listar DAGs, plugins, operadores customizados, hooks, providers, conexões, variáveis e integrações externas.</li>
    <li><b>Fixar a referência:</b> identificar a versão exata do Airflow 2.x e os providers utilizados.</li>
    <li><b>Auditar imports:</b> substituir imports internos por interfaces públicas e revisar operadores movidos para providers.</li>
    <li><b>Auditar comportamentos:</b> revisar catchup, cron/timetables, variáveis de contexto, SLAs e SubDAGs.</li>
    <li><b>Revisar integrações:</b> eliminar acesso direto ao metadata database e adotar Task SDK, REST API ou cliente oficial.</li>
    <li><b>Testar em ambiente isolado:</b> validar parsing, execução, retries, sensores, XCom, pools, conexões e backfills.</li>
    <li><b>Planejar rollout:</b> fazer backup, validar o procedimento de migração do banco, definir janela e plano de rollback compatível.</li>
    <li><b>Monitorar:</b> acompanhar falhas de parsing, filas, latência do Scheduler, workers, logs e comportamento das DAGs após a mudança.</li>
   </ol>
   <div class="callout warning"><b>Regra de produção</b><p>Não teste uma migração diretamente no metadata database de produção. Faça ensaios com cópia controlada, confira as notas da versão-alvo e siga o procedimento oficial de upgrade. Downgrade do banco não deve ser presumido como seguro.</p></div>

   <h3>10. Laboratório conceitual: checklist de compatibilidade</h3>
   <p>Considere uma plataforma Airflow 2.x que possui DAGs com imports antigos, SubDAGs, operadores Python, acesso customizado ao banco e DAGs consumidoras de Datasets. Antes de atualizar, marque os pontos que precisam de revisão:</p>
   <div class="checklist">
    <label><input type="checkbox"> Atualizar autoria de DAGs para <code>airflow.sdk</code>.</label>
    <label><input type="checkbox"> Instalar e fixar providers necessários, inclusive o Standard Provider quando aplicável.</label>
    <label><input type="checkbox"> Substituir SubDAGs por TaskGroups ou redesenhar o fluxo.</label>
    <label><input type="checkbox"> Migrar Datasets para Assets e validar eventos consumidores.</label>
    <label><input type="checkbox"> Remover acesso direto ao metadata database do código de tarefas.</label>
    <label><input type="checkbox"> Revisar variáveis de contexto e lógica de datas.</label>
    <label><input type="checkbox"> Revisar catchup, cron e comportamento de timetable.</label>
    <label><input type="checkbox"> Atualizar serviços, CLI, DAG Processor e API Server.</label>
    <label><input type="checkbox"> Executar testes de parsing, integração e execução ponta a ponta.</label>
   </div>

   <h3>11. Avaliação rápida</h3>
   <details><summary><b>1. Qual namespace deve ser priorizado para autoria de DAGs no Airflow 3?</b></summary><p><b>Resposta:</b> <code>airflow.sdk</code>. Ele é a interface pública principal para autores de DAGs e execução de tarefas.</p></details>
   <details><summary><b>2. Uma tarefa precisa consultar diretamente o metadata database para ler uma Variable?</b></summary><p><b>Resposta:</b> Não. Utilize as interfaces suportadas pelo Task SDK e o contexto de execução. Para integração externa, use a Stable REST API ou o cliente oficial.</p></details>
   <details><summary><b>3. O que substitui SubDAGs para agrupar tarefas?</b></summary><p><b>Resposta:</b> TaskGroups. Eles organizam tarefas dentro da mesma DAG, sem criar um workflow filho independente.</p></details>
   <details><summary><b>4. O que deve ser revisto ao migrar Datasets para Assets?</b></summary><p><b>Resposta:</b> Imports, definição dos recursos, eventos, outlets/inlets e comportamento das DAGs consumidoras. Não basta trocar o nome da classe.</p></details>
   <details><summary><b>5. Atualizar a imagem Docker é suficiente para migrar para Airflow 3?</b></summary><p><b>Resposta:</b> Não. É necessário revisar código, providers, configurações, componentes, integrações, banco e comportamento de agendamento, além de testar o ambiente.</p></details>

   <h3>12. Resumo da aula</h3>
   <ul>
    <li>Airflow 3 reforça uma arquitetura orientada a serviços e interfaces públicas.</li>
    <li><code>airflow.sdk</code> é o caminho recomendado para autoria de DAGs.</li>
    <li>A Task Execution API evita dependência direta do banco de metadados pelo código das tarefas.</li>
    <li>Assets ampliam o modelo de agendamento orientado a dados introduzido por Datasets.</li>
    <li>DAG Bundles, versionamento, API Server e DAG Processor fazem parte da nova abordagem operacional.</li>
    <li>Migração exige inventário, revisão de compatibilidade, testes e rollout controlado.</li>
   </ul>

   <figure class="lesson-figure" id="aula04-revisao-visual" aria-labelledby="aula04-revisao-visual-titulo">
    <h4 id="aula04-revisao-visual-titulo">Revisão visual: o que mudou no Airflow 3.x?</h4>
    <p>Use o mapa para relacionar as novas interfaces, os componentes e os pontos de atenção da migração estudados nesta aula.</p>
    <a href="assets/ilustracoes/aula04-mudancas-airflow3.png" target="_blank" rel="noopener" aria-label="Abrir o infográfico sobre as mudanças do Airflow 3.x em tamanho original, em nova aba">
     <img src="assets/ilustracoes/aula04-mudancas-airflow3.png" width="2720" height="1530" loading="lazy" decoding="async" alt="Infográfico das mudanças do Apache Airflow 3.x: airflow.sdk, Task Execution API, Assets, DAG Bundles, versionamento, comparação com Airflow 2.x e etapas de inventário, refatoração, testes e rollout.">
    </a>
    <figcaption>
     <p><a href="assets/ilustracoes/aula04-mudancas-airflow3.png" target="_blank" rel="noopener">Ampliar infográfico (nova aba)</a> · <a href="assets/ilustracoes/aula04-mudancas-airflow3.png" download>Baixar infográfico (.png)</a></p>
     <p><strong>Como ler o resumo:</strong> a coluna 2.x representa uma topologia tradicional; o parsing já podia ser separado em algumas instalações. O versionamento estrutural registra mudanças da DAG, enquanto a reprodução do código depende também do bundle e das dependências disponíveis. Os três passos de migração condensam o roteiro do item 9: inclua compatibilidade de providers, ensaio isolado, backup e plano de retorno, além da migração do banco.</p>
     <details><summary>Descrição textual do infográfico</summary>
      <p>A arquitetura separa responsabilidades de controle, agendamento e execução. A autoria utiliza as interfaces públicas de airflow.sdk, e a Task Execution API oferece ao código das tarefas acesso suportado aos recursos do Airflow sem acessar diretamente o Metadata Database. O API Server substitui o Webserver, e o DAG Processor opera separadamente.</p>
      <p>Assets ampliam o modelo de agendamento orientado a dados antes representado por Datasets. DAG Bundles organizam a entrega do código; os recursos de versionamento ajudam a acompanhar mudanças. Na migração, revise imports, providers, eventos, comportamento de catchup, datas de contexto, SubDAGs e o mecanismo antigo de SLAs.</p>
      <p>A sequência resumida é inventariar e auditar, refatorar e testar, depois migrar e acompanhar o rollout. TaskGroups organizam tarefas dentro de uma DAG e não reproduzem automaticamente o isolamento de uma SubDAG. O comando de migração do banco é apenas uma parte do procedimento completo.</p>
     </details>
    </figcaption>
   </figure>
   <h3>Referências oficiais</h3>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/installation/upgrading_to_airflow3.html" target="_blank" rel="noopener">Guia oficial de upgrade para Airflow 3</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/public-airflow-interface.html" target="_blank" rel="noopener">Public Interface do Airflow 3+</a></li>
    <li><a href="https://airflow.apache.org/docs/task-sdk/stable/" target="_blank" rel="noopener">Apache Airflow Task SDK</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/release_notes.html" target="_blank" rel="noopener">Release Notes do Airflow</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/assets.html" target="_blank" rel="noopener">Assets e agendamento orientado a dados</a></li>
   </ul>
  </article>
  <aside class="lesson-aside">
   <div class="aside-card"><b>Roteiro sugerido</b><p>10 min: motivação e interfaces.</p><p>15 min: Task SDK e Execution API.</p><p>15 min: Assets, Bundles e versionamento.</p><p>10 min: mudanças operacionais.</p><p>10 min: migração e avaliação.</p></div>
   <div class="aside-card"><b>Conceito-chave</b><p>Prefira interfaces públicas e contratos suportados. Evite acoplamento a módulos internos e ao banco de metadados.</p></div>
   <div class="aside-card"><b>Critério de conclusão</b><p>Você consegue explicar as principais mudanças do Airflow 3 e montar um checklist de migração para um ambiente 2.x.</p></div>
  </aside>
 </div>
</section>

<section class="panel lesson-complement" id="aula04-podcast" aria-labelledby="aula04-podcast-titulo">
 <div class="eyebrow">Material complementar · Aula 04</div>
 <h2 id="aula04-podcast-titulo">Podcast: A nova arquitetura do Airflow 3</h2>
 <p>Revise as mudanças de arquitetura, as interfaces públicas e os cuidados de migração apresentados na aula 04.</p>
 <p class="small">Duração aproximada: 20 min 08 s · Áudio em português</p>
 <audio class="lesson-podcast-player" controls preload="none" aria-label="Podcast da aula 04: A nova arquitetura do Airflow 3">
  <source src="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula04-a-nova-arquitetura-do-airflow-3.m4a" type="audio/mp4">
  Seu navegador não oferece reprodução de áudio. Use o link abaixo para baixar o podcast.
 </audio>
 <p><a class="btn alt" href="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula04-a-nova-arquitetura-do-airflow-3.m4a" download target="_blank" rel="noopener">Baixar podcast da aula 04 (.m4a)</a></p>
 <p class="small">O áudio é carregado da hospedagem e exige conexão. Baixe o podcast para ouvi-lo offline.</p>
</section>

<section class="panel lesson-complement" id="aula04-video" aria-labelledby="aula04-video-titulo">
 <div class="eyebrow">Material complementar · Aula 04</div>
 <h2 id="aula04-video-titulo">Vídeo: O que mudou no Apache Airflow 3</h2>
 <p>Revise as novidades do Airflow 3 e os pontos de atenção para migrar de uma instalação 2.x. Pause o vídeo para relacionar cada mudança ao conteúdo da aula.</p>
 <p class="small">Duração aproximada: 7 min 58 s · Vídeo no YouTube</p>
 <iframe class="lesson-video-player" width="560" height="315" src="https://www.youtube-nocookie.com/embed/TYgSKXNkoow?playsinline=1&amp;autoplay=0" title="Airflow Aula 04 | O que mudou no Apache Airflow 3" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
 <p><a class="btn alt" href="https://youtu.be/TYgSKXNkoow" target="_blank" rel="noopener">Assistir no YouTube</a></p>
 <p class="small">A reprodução exige conexão com a internet. Se o player não carregar, use o link para assistir no YouTube.</p>
</section>
