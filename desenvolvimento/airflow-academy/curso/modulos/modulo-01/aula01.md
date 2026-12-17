<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula01">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 1 • AULA 01</div>
  <h2>O que é orquestração de dados e qual o papel do Apache Airflow?</h2>
  <p>Entenda por que pipelines de dados precisam de coordenação, como representar dependências entre etapas e onde o Apache Airflow se encaixa em uma arquitetura moderna.</p>
  <div class="lesson-meta"><span>60–75 minutos</span><span>Nível: iniciante</span><span>Teoria + exercício guiado</span><span>Sem instalação necessária</span></div>
 </div>
 <div class="lesson-layout">
  <article class="lesson-content">
   <h3>1. Objetivos de aprendizagem</h3>
   <p>Ao final desta aula, você deverá conseguir:</p>
   <ul>
    <li>Explicar o que é um workflow e o que significa orquestrar um processo.</li>
    <li>Diferenciar execução de uma tarefa, agendamento e orquestração.</li>
    <li>Identificar dependências entre etapas de um pipeline de dados.</li>
    <li>Explicar o papel do Apache Airflow sem confundi-lo com uma ferramenta de processamento ou armazenamento.</li>
    <li>Reconhecer cenários em que Airflow é uma boa escolha e situações em que outra tecnologia é mais adequada.</li>
   </ul>

   <h3>2. O problema: dados não chegam prontos para análise</h3>
   <p>Em uma plataforma de dados real, uma informação normalmente percorre várias etapas antes de ser consumida por uma área de negócio. Ela pode nascer em uma API, em um banco transacional, em arquivos enviados por parceiros ou em eventos produzidos por aplicações.</p>
   <p>Depois da captura, os dados precisam ser armazenados, validados, limpos, transformados, modelados e disponibilizados. Algumas etapas só podem começar quando outras terminarem com sucesso. Outras precisam aguardar um arquivo, uma janela de tempo ou a atualização de uma tabela.</p>
   <p>Esse encadeamento cria um <b>workflow</b>: um conjunto de atividades relacionadas, com uma ordem e regras de execução definidas.</p>
   <div class="keybox"><b>Ideia central</b><p>Um pipeline de dados não é apenas uma sequência de scripts. É um processo operacional com dependências, estados, horários, falhas possíveis, tentativas, observabilidade e regras de recuperação.</p></div>

   <h3>3. O que significa orquestrar?</h3>
   <p>Orquestração é coordenar a execução de diferentes tarefas para que um processo completo aconteça de maneira controlada. O orquestrador decide <i>quando</i> uma tarefa pode começar, <i>quais condições</i> precisam ser satisfeitas, <i>o que depende</i> do resultado de outra tarefa e <i>como reagir</i> quando algo falha.</p>
   <p>Imagine uma orquestra: cada músico executa sua parte, mas existe uma partitura e alguém coordena a entrada, a sequência e o ritmo. Em uma plataforma de dados, cada serviço especializado executa seu trabalho; o Airflow coordena a sequência.</p>
   <table class="compare">
    <thead><tr><th>Responsabilidade</th><th>Exemplo em dados</th></tr></thead>
    <tbody>
     <tr><td>Agendar</td><td>Iniciar a ingestão todos os dias ou em uma janela definida.</td></tr>
     <tr><td>Coordenar dependências</td><td>Executar a transformação Silver somente depois da ingestão Bronze.</td></tr>
     <tr><td>Controlar execução</td><td>Registrar se uma tarefa está aguardando, executando, concluída ou falhou.</td></tr>
     <tr><td>Tratar falhas</td><td>Repetir uma chamada de API após uma falha temporária, conforme política configurada.</td></tr>
     <tr><td>Observar</td><td>Consultar logs, duração e estado de cada execução.</td></tr>
     <tr><td>Recuperar</td><td>Reexecutar uma etapa ou uma janela de dados de forma controlada.</td></tr>
    </tbody>
   </table>

   <h3>4. Agendamento não é a mesma coisa que orquestração</h3>
   <p>Um agendador simples pode iniciar um script em determinado horário. Isso resolve o disparo, mas não necessariamente coordena um processo com muitas etapas, dependências, estados, tentativas e monitoramento.</p>
   <p>Por exemplo, um agendador do sistema operacional pode iniciar um script às 02h. Se a extração demorar mais do que o esperado, como o processo seguinte saberá se os dados estão prontos? Como distinguir uma falha temporária de uma falha definitiva? Como reexecutar apenas a etapa que falhou sem repetir tudo?</p>
   <p>Um orquestrador como Airflow oferece conceitos e mecanismos para modelar esse processo. Ele não elimina a necessidade de escrever tarefas confiáveis; fornece a estrutura para coordená-las.</p>

   <h3>5. O que é Apache Airflow?</h3>
   <p>Apache Airflow é uma plataforma open source para desenvolver, agendar e monitorar workflows, com definição de fluxos em Python. O workflow é representado por uma <b>DAG</b> — Directed Acyclic Graph, ou grafo acíclico direcionado — formada por tarefas e relações de dependência.</p>
   <p>Em termos práticos, você descreve o fluxo em código: quais tarefas existem, quais dependem de outras, quando o fluxo deve ser executado e quais regras se aplicam. O Airflow interpreta essa definição, agenda as tarefas e acompanha suas execuções.</p>
   <div class="keybox"><b>Definição para guardar</b><p>Airflow é o maestro do workflow: ele coordena a execução. O processamento pesado deve ser realizado por ferramentas apropriadas, como BigQuery, Spark/Dataproc ou serviços externos.</p></div>

   <h3>6. Exemplo: pipeline de ingestão e analytics no Google Cloud</h3>
   <p>Considere uma empresa que precisa atualizar diariamente seus indicadores comerciais. Os pedidos estão disponíveis em uma API e em um banco PostgreSQL.</p>
   <ol>
    <li><b>Ingestão:</b> um código de extração consulta as fontes e grava arquivos brutos diretamente no Cloud Storage.</li>
    <li><b>Validação:</b> uma tarefa verifica se os arquivos esperados existem, se o schema está correto e se a janela recebida faz sentido.</li>
    <li><b>Transformação:</b> Dataproc Serverless com PySpark ou BigQuery processa os dados e produz a camada Silver.</li>
    <li><b>Modelagem:</b> consultas e transformações produzem tabelas Gold no BigQuery.</li>
    <li><b>Disponibilização:</b> as tabelas ficam prontas para consumo no Looker ou em outra ferramenta de BI.</li>
   </ol>
   <p>O Airflow coordena essas etapas, acompanha o estado e aplica as regras de execução. A transferência dos arquivos e o processamento são executados pelos serviços e códigos especializados, não pelo próprio orquestrador.</p>
   <figure class="lesson-figure" id="aula01-pipeline">
    <a href="assets/ilustracoes/aula01-pipeline-google-cloud.png" target="_blank" rel="noopener" aria-label="Abrir o diagrama do pipeline em tamanho original, em nova aba">
     <img src="assets/ilustracoes/aula01-pipeline-google-cloud.png" width="1672" height="941" loading="lazy" decoding="async" alt="Pipeline de indicadores comerciais: API e PostgreSQL alimentam arquivos brutos no Cloud Storage; validação precede a camada Silver, seguida da Gold e da validação do resultado. O Airflow coordena as cinco tarefas, enquanto os serviços especializados executam as operações.">
    </a>
    <figcaption>
     <p><b>DAG: atualiza_indicadores_comerciais.</b> O Airflow coordena as dependências; os códigos e serviços especializados realizam a transferência e o processamento.</p>
     <p><a href="assets/ilustracoes/aula01-pipeline-google-cloud.png" target="_blank" rel="noopener">Abrir diagrama em tamanho original (nova aba)</a></p>
     <details><summary>Descrição textual do fluxo</summary><p><code>extrair_fontes</code> → <code>validar_arquivos</code> → <code>processar_silver</code> → <code>gerar_gold</code> → <code>validar_resultado</code>. A última tarefa confere o resultado antes de considerar a atualização concluída para consumo em BI.</p></details>
    </figcaption>
   </figure>
   <p>Esse desenho é apenas conceitual. Nas próximas aulas, você aprenderá como uma DAG representa essas relações e como o Airflow 3.x executa e acompanha cada tarefa.</p>

   <h3>7. O que Airflow faz — e o que não faz</h3>
   <table class="compare">
    <thead><tr><th>Airflow é adequado para</th><th>Airflow não deve ser tratado como</th></tr></thead>
    <tbody>
     <tr><td>Coordenar tarefas e dependências.</td><td>Um mecanismo de processamento distribuído de grandes volumes.</td></tr>
     <tr><td>Agendar workflows batch e reagir a eventos compatíveis.</td><td>Um banco de dados ou data warehouse.</td></tr>
     <tr><td>Disparar jobs em Spark, BigQuery e serviços cloud.</td><td>Um substituto para Spark, BigQuery ou ferramentas de armazenamento.</td></tr>
     <tr><td>Registrar estados, tentativas e logs das tarefas.</td><td>Uma plataforma de streaming de baixa latência por si só.</td></tr>
     <tr><td>Coordenar scripts, APIs e serviços externos.</td><td>Um local para guardar grandes datasets em XCom ou na memória das tasks.</td></tr>
    </tbody>
   </table>

   <h3>8. Quando usar — e quando avaliar alternativas</h3>
   <h4>Airflow costuma ser uma boa escolha quando:</h4>
   <ul>
    <li>O processo possui várias etapas com dependências claras.</li>
    <li>É necessário agendar, monitorar e reprocessar execuções.</li>
    <li>As tarefas integram sistemas diferentes e serviços especializados.</li>
    <li>O time precisa versionar workflows como código e revisar mudanças.</li>
   </ul>
   <h4>Avalie outras ferramentas ou arquiteturas quando:</h4>
   <ul>
    <li>O requisito principal é processamento contínuo de eventos em baixa latência — considere tecnologias de streaming.</li>
    <li>Existe apenas um script simples, sem dependências ou necessidade de monitoramento — um agendador mais simples pode bastar.</li>
    <li>O problema é transformação SQL dentro do warehouse — uma ferramenta de transformação como dbt pode complementar o Airflow; não é obrigatório colocar tudo em uma DAG.</li>
    <li>O requisito é uma aplicação transacional ou uma API online — Airflow não é um servidor de aplicações nem um motor de requisições síncronas.</li>
   </ul>

   <h3>9. Exercício guiado — desenhe seu primeiro workflow</h3>
   <p><b>Cenário:</b> todo dia, uma equipe precisa atualizar o painel de vendas. Os dados vêm de uma API de pedidos. O resultado deve estar no BigQuery até o início do expediente.</p>
   <ol>
    <li>Liste as atividades necessárias, da extração até a disponibilização.</li>
    <li>Identifique quais atividades dependem de outras.</li>
    <li>Defina o que deve acontecer se a API estiver indisponível.</li>
    <li>Defina como verificar se a carga foi concluída corretamente.</li>
    <li>Indique qual serviço executaria a transformação pesada.</li>
   </ol>
   <div class="keybox"><b>Uma solução possível</b><p>Extrair API → gravar raw no GCS → validar arquivos/schema → transformar com BigQuery ou Dataproc → validar tabelas Gold → notificar conclusão. O Airflow coordena e registra cada etapa; GCS armazena e BigQuery/Dataproc processam.</p></div>

   <h3>10. Verificação de aprendizagem</h3>
   <div class="quiz"><p>1. Qual é a principal responsabilidade do Apache Airflow?</p><label><input type="radio" name="q1" value="a"> Armazenar todos os dados do pipeline.</label><label><input type="radio" name="q1" value="b"> Coordenar, agendar e monitorar a execução de workflows.</label><label><input type="radio" name="q1" value="c"> Substituir o mecanismo de processamento Spark.</label><button onclick="checkQuiz('q1','b','f1')">Verificar resposta</button><div class="feedback" id="f1"></div></div>
   <div class="quiz"><p>2. Em um pipeline com GCS, Dataproc e BigQuery, quem deve processar grandes volumes?</p><label><input type="radio" name="q2" value="a"> O Scheduler do Airflow.</label><label><input type="radio" name="q2" value="b"> O XCom.</label><label><input type="radio" name="q2" value="c"> Serviços especializados, como Dataproc ou BigQuery.</label><button onclick="checkQuiz('q2','c','f2')">Verificar resposta</button><div class="feedback" id="f2"></div></div>
   <div class="quiz"><p>3. Qual afirmação diferencia melhor agendamento de orquestração?</p><label><input type="radio" name="q3" value="a"> Agendamento dispara uma execução; orquestração coordena tarefas, dependências e estados de um processo.</label><label><input type="radio" name="q3" value="b"> São exatamente a mesma coisa.</label><label><input type="radio" name="q3" value="c"> Orquestração serve apenas para executar SQL.</label><button onclick="checkQuiz('q3','a','f3')">Verificar resposta</button><div class="feedback" id="f3"></div></div>

   <h3>11. Resumo da aula</h3>
   <ul>
    <li>Workflows conectam atividades que precisam acontecer em uma ordem ou sob determinadas condições.</li>
    <li>Orquestração coordena dependências, execução, estados, falhas e observabilidade.</li>
    <li>Apache Airflow define workflows em Python e acompanha suas execuções.</li>
    <li>Airflow coordena; serviços especializados armazenam, transportam e processam os dados.</li>
    <li>O desenho correto começa por entender o processo e suas dependências, não por criar uma DAG sem contexto.</li>
   </ul>

   <figure class="lesson-figure" id="aula01-revisao-visual" aria-labelledby="aula01-revisao-visual-titulo">
    <h4 id="aula01-revisao-visual-titulo">Revisão visual: orquestração de dados</h4>
    <p>Use este guia para revisar os conceitos da aula e explicar, com suas palavras, o papel do Airflow em um pipeline.</p>
    <a href="assets/ilustracoes/aula01-guia-visual-orquestracao.png" target="_blank" rel="noopener" aria-label="Ampliar o infográfico de revisão da aula 01 em nova aba">
     <img src="assets/ilustracoes/aula01-guia-visual-orquestracao.png" width="1672" height="940" loading="lazy" decoding="async" alt="Guia visual de orquestração de dados: workflows conectam tarefas por dependências; agendamento define quando iniciar; o Airflow coordena a execução e delega operações a serviços especializados. Uma DAG representa tarefas e dependências sem ciclos. O guia também apresenta casos de uso e situações para avaliar alternativas.">
    </a>
    <figcaption>
     <p><a href="assets/ilustracoes/aula01-guia-visual-orquestracao.png" target="_blank" rel="noopener">Ampliar infográfico (nova aba)</a> · <a href="assets/ilustracoes/aula01-guia-visual-orquestracao.png" download>Baixar infográfico (.png)</a></p>
     <details><summary>Descrição textual do infográfico</summary>
      <ul>
       <li><b>Workflow:</b> tarefas conectadas por regras e dependências.</li>
       <li><b>Agendamento e orquestração:</b> definir quando iniciar é uma parte do processo; coordenar dependências, estados e falhas envolve o fluxo completo.</li>
       <li><b>DAG:</b> grafo direcionado sem ciclos. No exemplo, as tarefas seguem a sequência extrair → validar → transformar → publicar. Os nós representam tarefas, não estados de execução.</li>
       <li><b>Airflow como maestro:</b> coordena a execução e delega o processamento pesado a serviços especializados.</li>
       <li><b>Casos recomendados:</b> pipelines batch complexos, integração de múltiplos sistemas e workflows definidos como código.</li>
       <li><b>Alternativas:</b> avalie soluções apropriadas para processamento contínuo em tempo real, scripts isolados e respostas síncronas de APIs.</li>
      </ul>
     </details>
    </figcaption>
   </figure>

   <h3>12. Referências para aprofundamento</h3>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/" target="_blank" rel="noopener">Documentação oficial do Apache Airflow</a>.</li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/" target="_blank" rel="noopener">Core Concepts — conceitos fundamentais</a>.</li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html" target="_blank" rel="noopener">Best Practices — boas práticas</a>.</li>
   </ul>
   <div class="callout"><b>Próxima aula:</b> Conceitos fundamentais — DAGs, Tasks, DAG Runs e Task Instances. Você vai aprender a linguagem básica usada para descrever e acompanhar qualquer workflow no Airflow.</div>
  </article>
  <aside class="lesson-aside">
   <div class="aside-card"><b>Ficha da aula</b><p><b>Pré-requisitos:</b> familiaridade básica com processos de dados ajuda, mas não é obrigatória.</p><p><b>Tempo:</b> 60–75 minutos.</p><p><b>Formato:</b> leitura, análise de cenário e quiz.</p><p><b>Ferramentas:</b> nenhuma instalação nesta aula.</p></div>
   <div class="aside-card"><b>Vocabulário essencial</b><ul><li>Workflow: fluxo de atividades.</li><li>Orquestrador: coordena o fluxo.</li><li>Dependência: condição entre tarefas.</li><li>DAG: grafo acíclico direcionado.</li><li>Pipeline: processo de movimentação/transformação de dados.</li></ul></div>
   <div class="aside-card"><b>Critério de conclusão</b><p>Você consegue explicar a diferença entre agendamento e orquestração e desenhar um fluxo simples, identificando o que o Airflow coordena e o que os serviços de dados executam.</p></div>
  </aside>
 </div>
</section>

<section class="panel lesson-complement" id="aula01-podcast" aria-labelledby="aula01-podcast-titulo">
 <div class="eyebrow">Material complementar · Aula 01</div>
 <h2 id="aula01-podcast-titulo">Podcast: A verdadeira função do Apache Airflow</h2>
 <p>Complemente o estudo da aula 01 com este episódio em áudio. A escuta é opcional e pode ser feita no seu ritmo.</p>
 <p class="small">Duração aproximada: 18 min 45 s · Formato M4A · 13,7 MB</p>
 <audio class="lesson-podcast-player" controls preload="none" aria-label="Podcast da aula 01: A verdadeira função do Apache Airflow">
  <source src="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula01-a-verdadeira-funcao-do-apache-airflow.m4a" type="audio/mp4">
  Seu navegador não oferece reprodução de áudio. Use o link abaixo para baixar o podcast.
 </audio>
 <p><a class="btn alt" href="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula01-a-verdadeira-funcao-do-apache-airflow.m4a" download target="_blank" rel="noopener">Baixar podcast da aula 01 (.m4a)</a></p>
 <p class="small">O áudio é carregado da hospedagem e exige conexão. Baixe o podcast para ouvi-lo offline.</p>
</section>

<section class="panel lesson-complement" id="aula01-video" aria-labelledby="aula01-video-titulo">
 <div class="eyebrow">Material complementar · Aula 01</div>
 <h2 id="aula01-video-titulo">Vídeo: Orquestração e Airflow</h2>
 <p>Assista ao vídeo como complemento ao estudo da aula 01. Você pode pausar e rever os trechos no seu ritmo.</p>
 <p class="small">Duração aproximada: 6 min 24 s · Vídeo no YouTube</p>
 <iframe class="lesson-video-player" width="560" height="315" src="https://www.youtube-nocookie.com/embed/Kfq5bwuS3H4?playsinline=1&amp;autoplay=0" title="Airflow Academy · Aula 01 — Orquestração de dados" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
 <p><a class="btn alt" href="https://youtu.be/Kfq5bwuS3H4" target="_blank" rel="noopener">Assistir no YouTube</a></p>
 <p class="small">A reprodução exige conexão com a internet. Se o player não carregar, use o link para assistir no YouTube.</p>
</section>
