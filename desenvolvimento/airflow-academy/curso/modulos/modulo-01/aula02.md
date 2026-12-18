<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula02">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 1 • AULA 02</div>
  <h2>Conceitos fundamentais: DAGs, Tasks, DAG Runs e Task Instances</h2>
  <p>Aprenda a linguagem operacional do Apache Airflow: como um workflow é descrito, como suas tarefas se relacionam e como cada execução ganha identidade, estado e histórico.</p>
  <div class="lesson-meta"><span>70 minutos</span><span>Nível: iniciante</span><span>Teoria + leitura de código + exercício</span><span>Airflow 3.x</span></div>
 </div>
 <div class="lesson-layout">
  <article class="lesson-content">
   <h3>1. Objetivos de aprendizagem</h3>
   <p>Ao concluir esta aula, você deverá conseguir:</p>
   <ul>
    <li>Explicar o que é uma DAG e por que ela precisa ser acíclica e direcionada.</li>
    <li>Diferenciar a definição de uma DAG de uma execução concreta dessa DAG.</li>
    <li>Distinguir Task de Task Instance e identificar a chave lógica de uma instância.</li>
    <li>Descrever como dependências determinam a ordem e a possibilidade de paralelismo.</li>
    <li>Reconhecer os principais estados de Task Instances e o significado do estado de uma DAG Run.</li>
    <li>Identificar a diferença entre TaskFlow, Operators e Sensors.</li>
    <li>Ler um exemplo simples de DAG escrito com a API pública `airflow.sdk` do Airflow 3.x.</li>
   </ul>

   <h3>2. A visão geral: definição, execução e instâncias</h3>
   <p>O primeiro passo para compreender o Airflow é separar quatro conceitos que parecem semelhantes, mas representam níveis diferentes do modelo de execução.</p>
   <table class="compare">
    <thead><tr><th>Conceito</th><th>O que representa</th><th>Pergunta que responde</th></tr></thead>
    <tbody>
     <tr><td><b>DAG</b></td><td>A definição do workflow: tarefas, identificadores, dependências e configuração de agendamento.</td><td>Qual processo foi modelado?</td></tr>
     <tr><td><b>Task</b></td><td>Uma unidade lógica de trabalho declarada dentro da DAG.</td><td>Qual etapa precisa ser executada?</td></tr>
     <tr><td><b>DAG Run</b></td><td>Uma execução específica da definição da DAG, associada a um contexto temporal e a um identificador de execução.</td><td>Qual execução deste workflow está acontecendo?</td></tr>
     <tr><td><b>Task Instance</b></td><td>A execução de uma Task dentro de uma DAG Run específica.</td><td>Qual é o estado desta etapa nesta execução?</td></tr>
    </tbody>
   </table>
   <div class="keybox"><b>Regra mental</b><p>A DAG é o projeto do fluxo; a DAG Run é uma ocorrência desse fluxo; a Task é uma etapa definida no projeto; e a Task Instance é a ocorrência daquela etapa dentro de uma execução específica.</p></div>

   <h3>3. DAG: Directed Acyclic Graph</h3>
   <p>DAG é a sigla para <i>Directed Acyclic Graph</i>, ou grafo direcionado acíclico. O nome descreve duas propriedades fundamentais:</p>
   <ul>
    <li><b>Direcionado:</b> as relações possuem sentido. Se a tarefa A precisa terminar antes de B, representamos A → B. Isso não significa automaticamente que B também seja predecessora de A.</li>
    <li><b>Acíclico:</b> não pode existir um caminho de dependências que retorne à tarefa de origem. Um ciclo como A → B → C → A não tem uma ordem válida de execução.</li>
   </ul>
   <p>Uma DAG contém tarefas e arestas. As tarefas são os nós; as dependências são as arestas. A DAG não é, por si só, uma sequência rígida e linear: tarefas independentes podem executar em paralelo, desde que existam recursos e limites de concorrência disponíveis.</p>
   <figure class="lesson-figure" id="aula02-dag-exemplo" aria-labelledby="aula02-dag-exemplo-titulo">
    <h4 id="aula02-dag-exemplo-titulo">Exemplo de DAG: extrações e consolidação</h4>
    <a href="assets/ilustracoes/aula02-exemplo-dag.svg" target="_blank" rel="noopener" aria-label="Abrir o desenho da DAG em tamanho original, em nova aba">
     <img src="assets/ilustracoes/aula02-exemplo-dag.svg" width="960" height="460" loading="lazy" decoding="async" alt="Três tarefas independentes, extrair_pedidos, extrair_clientes e extrair_produtos, convergem em consolidar_dados. Depois da consolidação, a tarefa publicar_gold pode executar.">
    </a>
    <figcaption>
     <p><a href="assets/ilustracoes/aula02-exemplo-dag.svg" target="_blank" rel="noopener">Ampliar diagrama (nova aba)</a> · <a href="assets/ilustracoes/aula02-exemplo-dag.svg" download>Baixar diagrama (.svg)</a></p>
     <details><summary>Descrição textual do fluxo</summary>
      <p>As três extrações não dependem umas das outras. consolidar_dados depende das três; publicar_gold depende da consolidação. As setas representam dependências entre tarefas.</p>
      <div class="codebox">extrair_pedidos  ──┐
extrair_clientes ──┼──&gt; consolidar_dados ──&gt; publicar_gold
extrair_produtos ──┘</div>
     </details>
    </figcaption>
   </figure>
   <p>Neste exemplo, as três extrações não precisam aguardar umas pelas outras. A consolidação, por outro lado, depende das três. A publicação só pode começar depois da consolidação.</p>
   <h4>O que a DAG define?</h4>
   <ul>
    <li>Um identificador estável, normalmente chamado `dag_id`.</li>
    <li>As tarefas que fazem parte do workflow e seus `task_id`.</li>
    <li>As relações upstream e downstream entre as tarefas.</li>
    <li>Parâmetros de execução, como `schedule`, `start_date`, `catchup` e limites de runs ativas.</li>
    <li>Configurações e metadados úteis para documentar e operar o fluxo.</li>
   </ul>
   <p>A DAG descreve <b>o que pode executar e sob quais relações</b>. Ela não é o processo de dados em si e não deve conter grandes volumes de dados em memória. A execução real das tarefas será tratada pelos componentes de execução do Airflow e, quando aplicável, por serviços externos.</p>

   <h3>4. Task: a unidade lógica de trabalho</h3>
   <p>Uma Task representa uma etapa do workflow. Exemplos: consultar uma API, validar um arquivo, iniciar um job no Dataproc, executar uma consulta no BigQuery ou enviar uma notificação.</p>
   <p>É importante entender que a Task descreve o trabalho, mas não significa que o código esteja sendo executado naquele momento. A definição da Task pertence à DAG; a execução concreta pertence a uma Task Instance.</p>
   <h4>Três formas comuns de declarar tarefas</h4>
   <table class="compare">
    <thead><tr><th>Tipo</th><th>Descrição</th><th>Quando considerar</th></tr></thead>
    <tbody>
     <tr><td><b>TaskFlow (`@task`)</b></td><td>Uma função Python decorada que o Airflow transforma em tarefa.</td><td>Para lógica Python autoral e passagem simples de pequenos resultados entre tarefas.</td></tr>
     <tr><td><b>Operator</b></td><td>Uma classe reutilizável que encapsula uma operação, como executar SQL ou chamar um serviço.</td><td>Quando um provider já oferece uma integração pronta e bem definida.</td></tr>
     <tr><td><b>Sensor</b></td><td>Um tipo especializado de Operator cuja finalidade é aguardar uma condição ou evento.</td><td>Quando o fluxo depende da chegada de um arquivo, da existência de um objeto ou de uma condição externa.</td></tr>
    </tbody>
   </table>
   <p>Na prática, um Operator é uma espécie de modelo para construir tarefas. Quando ele é instanciado dentro de uma DAG, cria-se uma Task. Uma função decorada com `@task` também vira uma Task. Os conceitos se encontram internamente, mas é útil manter essa distinção para escolher a abstração correta.</p>
   <div class="keybox"><b>Não confunda Task com processo Python permanente</b><p>Uma Task não fica continuamente executando dentro do Scheduler. O Airflow coordena quando a instância está pronta; a execução é encaminhada conforme o Executor e a infraestrutura configurada.</p></div>

   <h3>5. Dependências: upstream, downstream e paralelismo</h3>
   <p>As dependências dizem ao Airflow quais tarefas precisam ser consideradas antes que outra possa executar. Para uma tarefa específica:</p>
   <ul>
    <li><b>Upstream:</b> tarefas que vêm antes dela e das quais ela depende.</li>
    <li><b>Downstream:</b> tarefas que vêm depois e dependem dela.</li>
   </ul>
   <p>Considere a expressão `extrair >> validar >> transformar`. Ela define uma cadeia: validar depende de extrair; transformar depende de validar. Também é possível declarar ramificações e convergências. A ordem não é definida pela posição visual das linhas no arquivo Python, e sim pelas relações construídas no grafo.</p>
   <div class="codebox">extrair >> validar
validar >> [transformar_vendas, transformar_clientes]
[transformar_vendas, transformar_clientes] >> publicar</div>
   <p>As duas transformações podem ficar elegíveis para execução após `validar` terminar com sucesso. Elas não necessariamente executarão ao mesmo tempo: concorrência global, pools, limites da DAG, disponibilidade de workers e capacidade do Executor também influenciam.</p>
   <h4>Dependência não é transferência de dados</h4>
   <p>Uma aresta informa ordem e condição de execução. Ela não copia automaticamente um DataFrame, arquivo ou objeto Python de uma tarefa para outra. Para pequenos metadados, o Airflow oferece XCom; para arquivos e grandes conjuntos de dados, prefira armazenamento externo, como GCS, e passe apenas uma referência ou URI entre as tarefas. O TaskFlow pode automatizar a passagem de pequenos valores por XCom, mas não transforma XCom em armazenamento de datasets.</p>

   <figure class="lesson-figure" id="aula02-dependencias" aria-labelledby="aula02-dependencias-titulo">
    <h4 id="aula02-dependencias-titulo">Guia visual: dependências e paralelismo</h4>
    <a href="assets/ilustracoes/aula02-dependencias-paralelismo.png" target="_blank" rel="noopener" aria-label="Ampliar o infográfico de dependências e paralelismo em nova aba">
     <img src="assets/ilustracoes/aula02-dependencias-paralelismo.png" width="1536" height="1024" loading="lazy" decoding="async" alt="Upstream e downstream indicam dependências entre tarefas. Após extrair e validar, transformar_vendas e transformar_clientes podem executar em paralelo antes de publicar, respeitando os limites de concorrência. Dependências não copiam dados; XCom transporta pequenos metadados e arquivos ficam em armazenamento externo.">
    </a>
    <figcaption>
     <p>Na regra de disparo padrão, a conclusão bem-sucedida de validar pode liberar as duas transformações. A execução simultânea também depende dos recursos disponíveis e dos limites configurados.</p>
     <p><a href="assets/ilustracoes/aula02-dependencias-paralelismo.png" target="_blank" rel="noopener">Ampliar infográfico (nova aba)</a> · <a href="assets/ilustracoes/aula02-dependencias-paralelismo.png" download>Baixar infográfico (.png)</a></p>
     <details><summary>Descrição textual do infográfico</summary><p>Na cadeia sequencial, extrair precede validar, que precede transformar. Na ramificação, validar precede transformar_vendas e transformar_clientes; publicar depende das duas transformações. Upstream indica as tarefas anteriores das quais uma tarefa depende; downstream indica as tarefas posteriores que dependem dela. As arestas expressam dependências, não a transferência automática de arquivos ou DataFrames. Use XCom para pequenos metadados e referências a arquivos em armazenamento externo, como GCS.</p></details>
    </figcaption>
   </figure>

   <h3>6. DAG Run: uma execução específica do workflow</h3>
   <p>Cada vez que uma DAG é executada, o Airflow cria uma DAG Run. Isso pode acontecer por agendamento, acionamento manual ou integração por API/evento compatível. Uma mesma DAG pode ter várias DAG Runs, inclusive simultâneas, conforme sua configuração e os limites de concorrência.</p>
   <p>Imagine uma DAG diária chamada `lakehouse_pedidos`. Ela é executada para processar diferentes janelas de dados:</p>
   <table class="compare">
    <thead><tr><th>DAG</th><th>DAG Run</th><th>Contexto ilustrativo</th></tr></thead>
    <tbody>
     <tr><td>`lakehouse_pedidos`</td><td>Run A</td><td>Intervalo de dados de 14/dez a 15/dez.</td></tr>
     <tr><td>`lakehouse_pedidos`</td><td>Run B</td><td>Intervalo de dados de 15/dez a 16/dez.</td></tr>
     <tr><td>`lakehouse_pedidos`</td><td>Run C</td><td>Execução manual para investigar ou reprocessar um período.</td></tr>
    </tbody>
   </table>
   <p>As execuções são entidades distintas. Uma falha em uma DAG Run não significa que todas as demais falharam. Isso permite observar, corrigir e reprocessar períodos específicos, desde que as tarefas sejam desenhadas para isso com segurança e idempotência.</p>
   <h4>Identidade temporal: logical date e data interval</h4>
   <p>Uma DAG Run possui um identificador próprio (`run_id`) e informações temporais. A <b>logical date</b> identifica logicamente a execução no contexto do agendamento; não deve ser interpretada automaticamente como o horário real em que o código começou. O <b>data interval</b> representa a janela de dados que aquela execução deve tratar.</p>
   <p>Em uma DAG diária, uma execução pode começar depois da meia-noite e processar o intervalo do dia anterior. Por isso, em pipelines orientados a dados, não use simplesmente o relógio da máquina para decidir qual período carregar. A Aula 02 apresenta essa distinção; a Aula 03/04 e o módulo de semântica temporal vão aprofundar `logical_date`, `data_interval_start` e `data_interval_end`.</p>
   <div class="keybox"><b>Ideia essencial</b><p>Horário em que a tarefa executou, logical date e período de dados processado são conceitos diferentes. Separá-los evita cargas duplicadas, lacunas e confusão em backfills.</p></div>

   <h3>7. Task Instance: a execução de uma tarefa dentro de uma DAG Run</h3>
   <p>Quando uma DAG Run é criada, cada Task definida na DAG passa a ter uma instância associada àquela execução. Essa instância é a Task Instance (TI). É nela que o Airflow acompanha estado, tentativas, duração, logs e outros detalhes do ciclo de vida.</p>
   <p>Exemplo: a Task `extrair_pedidos` da DAG `lakehouse_pedidos` terá uma Task Instance na Run A e outra Task Instance na Run B. A definição da Task é a mesma, mas as instâncias pertencem a execuções e intervalos diferentes.</p>
   <div class="codebox">DAG: lakehouse_pedidos
  Task: extrair_pedidos

  DAG Run A (intervalo 14/dez → 15/dez)
    └── Task Instance: extrair_pedidos / Run A
        └── state: success

  DAG Run B (intervalo 15/dez → 16/dez)
    └── Task Instance: extrair_pedidos / Run B
        └── state: failed</div>
   <p>Uma forma prática de pensar na identidade de uma Task Instance é a combinação de DAG, tarefa, execução e, quando aplicável, índice de mapeamento. Em tarefas mapeadas dinamicamente, uma Task pode gerar várias instâncias indexadas dentro da mesma DAG Run. O `try_number` representa tentativas de execução e não deve ser confundido com uma nova DAG Run.</p>
   <h4>Por que essa distinção importa?</h4>
   <ul>
    <li>Uma Task pode ter sucesso em uma Run e falhar em outra.</li>
    <li>Uma falha de Task Instance pode ser repetida sem necessariamente recriar toda a DAG Run.</li>
    <li>Os logs e o diagnóstico devem ser associados à instância e à tentativa corretas.</li>
    <li>Uma execução histórica pode ser reprocessada sem alterar a definição conceitual da DAG.</li>
   </ul>

   <h3>8. Estados de execução: o que o Airflow está dizendo?</h3>
   <p>Os estados permitem entender em que ponto uma Task Instance está. O caminho mais comum é:</p>
   <div class="codebox">none → scheduled → queued → running → success
                              │        ├── failed
                              │        ├── skipped
                              │        └── up_for_retry → scheduled</div>
   <p>Esse é um fluxo simplificado. Existem estados adicionais para sensores, tarefas adiadas, tarefas removidas e interações humanas. Os estados mais importantes para começar são:</p>
   <table class="compare">
    <thead><tr><th>Estado</th><th>Significado prático</th></tr></thead>
    <tbody>
     <tr><td><code>none</code></td><td>A instância ainda não foi liberada para execução; dependências podem não estar satisfeitas.</td></tr>
     <tr><td><code>scheduled</code></td><td>O Scheduler avaliou que as condições foram atendidas e a tarefa está pronta para ser encaminhada.</td></tr>
     <tr><td><code>queued</code></td><td>A tarefa foi encaminhada ao Executor e aguarda capacidade de execução.</td></tr>
     <tr><td><code>running</code></td><td>A tarefa está em execução.</td></tr>
     <tr><td><code>success</code></td><td>A tarefa terminou com sucesso.</td></tr>
     <tr><td><code>failed</code></td><td>A execução falhou e não está aguardando uma nova tentativa automática.</td></tr>
     <tr><td><code>up_for_retry</code></td><td>A tentativa falhou, mas ainda há tentativas configuradas; a tarefa será elegível novamente.</td></tr>
     <tr><td><code>skipped</code></td><td>A tarefa foi intencionalmente ignorada, por exemplo, por branching ou regra de fluxo.</td></tr>
     <tr><td><code>upstream_failed</code></td><td>Uma dependência upstream falhou e a regra de disparo não permite continuar.</td></tr>
     <tr><td><code>up_for_reschedule</code></td><td>Um sensor liberou o slot de worker e aguarda uma nova verificação.</td></tr>
     <tr><td><code>deferred</code></td><td>A tarefa adiou sua execução e aguarda um Trigger/condição sem manter um worker ocupado.</td></tr>
    </tbody>
   </table>
   <p>O estado exato disponível depende do tipo de tarefa e do recurso utilizado. Para esta aula, concentre-se em saber diferenciar espera por dependência, espera por capacidade, execução, sucesso, falha, retry e skip.</p>
   <h4>Estados da DAG Run</h4>
   <p>A DAG Run possui seu próprio estado, que não é simplesmente uma cópia do estado de qualquer tarefa individual. Em termos gerais, ela é considerada concluída quando suas tarefas terminais (as folhas do grafo) chegam a estados finais. A Run termina como `success` quando todas as tarefas folha terminam em `success` ou `skipped`; termina como `failed` quando alguma tarefa folha termina em `failed` ou `upstream_failed`.</p>
   <p>Há uma sutileza importante: regras de disparo personalizadas (`trigger_rule`) podem alterar quais tarefas executam após falhas ou skips. Uma tarefa final de limpeza com regra `all_done`, por exemplo, pode terminar com sucesso mesmo quando uma etapa anterior falhou. Por isso, uma DAG Run pode exigir análise do grafo e das regras, não apenas olhar uma única task. O tema será aprofundado na aula de branching e trigger rules.</p>

   <h3>9. Exemplo prático: primeira DAG com TaskFlow API</h3>
   <p>O exemplo abaixo representa um fluxo pequeno de ingestão. A primeira tarefa simula a extração e retorna uma referência de arquivo; a segunda valida a referência; a terceira publica um resultado. É um exemplo didático: não realiza chamadas reais ao GCS nem processa dados de produção.</p>
   <div class="codebox">import pendulum

from airflow.sdk import dag, task


@dag(
    dag_id="aula02_conceitos_fundamentais",
    description="Exemplo didático de DAG, tasks e dependências",
    schedule="@daily",
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
    max_active_runs=1,
    tags=["airflow-academy", "fundamentos"],
)
def pipeline_pedidos():

    @task
    def extrair_pedidos() -> str:
        caminho = "gs://meu-bucket/raw/pedidos/data.json"
        print(f"Arquivo de origem: {caminho}")
        return caminho

    @task
    def validar_arquivo(uri: str) -> str:
        if not uri.startswith("gs://"):
            raise ValueError("A referência precisa apontar para o GCS")
        print("Referência validada")
        return uri

    @task
    def publicar_resultado(uri_validada: str) -> None:
        print(f"Pronto para processar o arquivo: {uri_validada}")

    arquivo = extrair_pedidos()
    arquivo_validado = validar_arquivo(arquivo)
    publicar_resultado(arquivo_validado)


pipeline_pedidos()</div>
   <h4>Leia o código por partes</h4>
   <ol>
    <li><b>`@dag`:</b> transforma a função `pipeline_pedidos` em uma definição de DAG. O `dag_id` é o identificador do workflow.</li>
    <li><b>`schedule`:</b> solicita uma execução diária. `catchup=False` evita criar automaticamente todas as execuções históricas desde a data inicial quando a DAG é ativada.</li>
    <li><b>`@task`:</b> transforma funções Python em tarefas do Airflow.</li>
    <li><b>Chamadas às funções:</b> ao chamar as funções decoradas durante a construção da DAG, você declara as tarefas e suas relações; não está executando imediatamente o corpo de cada função no momento em que o arquivo é interpretado.</li>
    <li><b>Valores retornados:</b> a saída de `extrair_pedidos()` é conectada à entrada de `validar_arquivo()`. O TaskFlow cria a relação de dependência e usa XCom para transportar esse pequeno valor.</li>
    <li><b>Encadeamento:</b> `publicar_resultado()` depende da conclusão de `validar_arquivo()`.</li>
   </ol>
   <div class="callout"><b>Nota de versão:</b> este material usa a API pública `airflow.sdk`, apropriada para autoria de DAGs no Airflow 3.x. O ambiente de laboratório deverá fixar a versão do Airflow e dos providers. Não misture imports antigos de exemplos do Airflow 2.x sem verificar a compatibilidade.</div>

   <h3>10. O que acontece quando a DAG é executada?</h3>
   <ol>
    <li>O Airflow identifica a definição da DAG e suas tarefas.</li>
    <li>Uma DAG Run é criada por agendamento ou acionamento.</li>
    <li>O Scheduler avalia as dependências e os limites de execução.</li>
    <li>Quando uma Task Instance está elegível, ela é encaminhada ao Executor.</li>
    <li>O ambiente de execução inicia o trabalho e o Airflow acompanha o estado e os logs.</li>
    <li>Ao terminar, a instância registra o resultado; isso pode liberar tarefas downstream.</li>
    <li>Quando as tarefas terminais chegam a estados finais, o Airflow determina o estado da DAG Run.</li>
   </ol>
   <p>Essa é uma visão lógica do ciclo. A arquitetura concreta e a separação de responsabilidades entre DAG Processor, Scheduler, API Server, Executor e Workers será estudada na Aula 03.</p>

   <h3>11. Erros conceituais comuns</h3>
   <ul>
    <li><b>“A DAG é executada uma única vez.”</b> Não. A definição pode originar muitas DAG Runs.</li>
    <li><b>“Task e Task Instance são sinônimos.”</b> Não. Uma é a etapa definida; a outra é a execução daquela etapa em uma Run específica.</li>
    <li><b>“Uma dependência transfere os dados automaticamente.”</b> Não. Ela define fluxo de controle; XCom ou armazenamento externo cuidam da comunicação.</li>
    <li><b>“Se uma task está scheduled, já está rodando.”</b> Não. Ela foi considerada elegível, mas ainda pode aguardar Executor ou capacidade.</li>
    <li><b>“Todas as tasks executam em sequência.”</b> Não. Tasks independentes podem ser executadas em paralelo.</li>
    <li><b>“Se uma task falhar, a DAG inteira sempre termina imediatamente.”</b> Não. Retries, dependências, trigger rules e tarefas restantes influenciam o resultado final.</li>
    <li><b>“XCom é um lugar para armazenar DataFrames ou arquivos grandes.”</b> Não. Use XCom para pequenas referências e metadados; mantenha os dados em sistemas próprios.</li>
   </ul>

   <h3>12. Exercício guiado — interprete um workflow</h3>
   <p>Uma empresa executa uma DAG chamada `atualiza_vendas`. O fluxo possui as tarefas:</p>
   <div class="codebox">extrair_api ──┐
             ├──> validar_fontes ──> transformar ──> publicar
extrair_db ──┘</div>
   <p>Considere que a DAG Run de 15/dez foi criada. `extrair_api` terminou em `success`; `extrair_db` terminou em `up_for_retry`; as demais tarefas ainda não iniciaram.</p>
   <ol>
    <li>Quantas DAGs foram definidas neste cenário?</li>
    <li>Quantas DAG Runs foram mencionadas?</li>
    <li>Quantas Tasks existem no desenho?</li>
    <li>Qual Task Instance está aguardando uma nova tentativa?</li>
    <li>`validar_fontes` já pode executar com a regra padrão `all_success`?</li>
    <li>Se amanhã a DAG executar novamente para outra janela, a Task `extrair_api` será a mesma definição? A Task Instance será a mesma?</li>
   </ol>
   <div class="keybox"><b>Gabarito comentado</b><p>1 DAG; 1 DAG Run mencionada; 4 Tasks; a Task Instance de `extrair_db` está em `up_for_retry`; `validar_fontes` ainda não pode executar porque precisa que ambas as upstream terminem com sucesso; a definição de `extrair_api` é a mesma, mas a Task Instance será outra, ligada à nova DAG Run e ao respectivo intervalo.</p></div>

   <h3>13. Verificação de aprendizagem</h3>
   <div class="quiz"><p>1. Qual frase descreve corretamente uma DAG Run?</p><label><input type="radio" name="a2q1" value="a"> É a definição permanente das tarefas e dependências.</label><label><input type="radio" name="a2q1" value="b"> É uma execução específica de uma DAG.</label><label><input type="radio" name="a2q1" value="c"> É uma tentativa de execução de uma única Task.</label><button onclick="checkQuiz('a2q1','b','a2f1')">Verificar resposta</button><div class="feedback" id="a2f1"></div></div>
   <div class="quiz"><p>2. Uma Task Instance representa:</p><label><input type="radio" name="a2q2" value="a"> A definição da tarefa no arquivo Python.</label><label><input type="radio" name="a2q2" value="b"> O worker que executa todas as DAGs.</label><label><input type="radio" name="a2q2" value="c"> A execução de uma Task dentro de uma DAG Run específica.</label><button onclick="checkQuiz('a2q2','c','a2f2')">Verificar resposta</button><div class="feedback" id="a2f2"></div></div>
   <div class="quiz"><p>3. Duas tarefas sem dependência entre si podem:</p><label><input type="radio" name="a2q3" value="a"> Ser executadas em paralelo, se houver capacidade e os limites permitirem.</label><label><input type="radio" name="a2q3" value="b"> Sempre executar simultaneamente, independentemente da infraestrutura.</label><label><input type="radio" name="a2q3" value="c"> Nunca pertencer à mesma DAG.</label><button onclick="checkQuiz('a2q3','a','a2f3')">Verificar resposta</button><div class="feedback" id="a2f3"></div></div>
   <div class="quiz"><p>4. O que uma dependência `task_a >> task_b` expressa?</p><label><input type="radio" name="a2q4" value="a"> Que a saída completa de A será copiada para B automaticamente.</label><label><input type="radio" name="a2q4" value="b"> Que B é upstream de A.</label><label><input type="radio" name="a2q4" value="c"> Que B depende de A para ser liberada conforme suas regras de execução.</label><button onclick="checkQuiz('a2q4','c','a2f4')">Verificar resposta</button><div class="feedback" id="a2f4"></div></div>
   <div class="quiz"><p>5. Qual estado indica que uma tarefa falhou, mas ainda possui tentativas disponíveis?</p><label><input type="radio" name="a2q5" value="a"> success</label><label><input type="radio" name="a2q5" value="b"> up_for_retry</label><label><input type="radio" name="a2q5" value="c"> queued</label><button onclick="checkQuiz('a2q5','b','a2f5')">Verificar resposta</button><div class="feedback" id="a2f5"></div></div>

   <h3>14. Resumo da aula</h3>
   <ul>
    <li>DAG é a definição do workflow, composta por tarefas e dependências em um grafo direcionado acíclico.</li>
    <li>Task é a unidade lógica de trabalho; pode ser criada com TaskFlow, Operators ou Sensors.</li>
    <li>DAG Run é uma execução específica da DAG; uma mesma DAG pode ter muitas Runs.</li>
    <li>Task Instance é a execução de uma Task em uma DAG Run específica e possui estado, logs e tentativas.</li>
    <li>Dependências controlam a ordem e a elegibilidade das tarefas, mas não transferem grandes conjuntos de dados.</li>
    <li>Estados de Task Instance e estado de DAG Run são relacionados, mas não são a mesma coisa.</li>
    <li>Em Airflow 3.x, os exemplos de autoria devem priorizar a API pública `airflow.sdk`.</li>
   </ul>

   <figure class="lesson-figure" id="aula02-revisao-visual" aria-labelledby="aula02-revisao-visual-titulo">
    <h4 id="aula02-revisao-visual-titulo">Revisão visual: os pilares fundamentais do Airflow</h4>
    <p>Use o mapa para revisar a diferença entre definir um workflow e acompanhar suas execuções.</p>
    <a href="assets/ilustracoes/aula02-conceitos-fundamentais.png" target="_blank" rel="noopener" aria-label="Ampliar o infográfico de conceitos fundamentais do Airflow em nova aba">
     <img src="assets/ilustracoes/aula02-conceitos-fundamentais.png" width="1672" height="940" loading="lazy" decoding="async" alt="DAG e Task descrevem a definição lógica do workflow e das etapas. DAG Run e Task Instance representam execuções concretas. O mapa relaciona dependências, concorrência, estados, tentativas, logs e semântica temporal, distinguindo logical_date de data_interval.">
    </a>
    <figcaption>
     <p><a href="assets/ilustracoes/aula02-conceitos-fundamentais.png" target="_blank" rel="noopener">Ampliar infográfico (nova aba)</a> · <a href="assets/ilustracoes/aula02-conceitos-fundamentais.png" download>Baixar infográfico (.png)</a></p>
     <details><summary>Descrição textual do mapa conceitual</summary>
      <ul>
       <li><b>DAG e Task:</b> definições do fluxo e das unidades de trabalho.</li>
       <li><b>DAG Run e Task Instance:</b> uma execução do workflow e a instância de uma tarefa nessa execução, com estado, logs e tentativas.</li>
       <li><b>Grafo:</b> direcionado e sem ciclos entre tarefas. Isso não impede loops dentro do código de uma tarefa.</li>
       <li><b>Paralelismo:</b> tarefas independentes podem executar ao mesmo tempo conforme recursos e limites; dependências não copiam dados.</li>
       <li><b>Tempo:</b> quando presente, logical_date é uma referência lógica. A timetable e o tipo de execução determinam o data_interval; ele não deve ser confundido com o horário físico de início.</li>
       <li><b>Autoria:</b> a API pública airflow.sdk, TaskFlow, operators e sensors ajudam a definir tarefas e integrações.</li>
      </ul>
     </details>
    </figcaption>
   </figure>

   <h3>15. Referências oficiais</h3>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html" target="_blank" rel="noopener">DAGs — Apache Airflow Documentation</a>.</li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dag-run.html" target="_blank" rel="noopener">DAG Runs — Apache Airflow Documentation</a>.</li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/tasks.html" target="_blank" rel="noopener">Tasks e Task Instances — Apache Airflow Documentation</a>.</li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/operators.html" target="_blank" rel="noopener">Operators — Apache Airflow Documentation</a>.</li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/xcoms.html" target="_blank" rel="noopener">XComs — Apache Airflow Documentation</a>.</li>
   </ul>
   <div class="callout"><b>Próxima aula:</b> Arquitetura do Apache Airflow 3.x. Vamos acompanhar o caminho entre o processamento da DAG, o Scheduler, o Executor, os Workers e a API de execução, entendendo quem faz o quê.</div>
  </article>
  <aside class="lesson-aside">
   <div class="aside-card"><b>Ficha da aula</b><p><b>Pré-requisitos:</b> Aula 01 concluída ou familiaridade com workflows e orquestração.</p><p><b>Tempo:</b> aproximadamente 70 minutos.</p><p><b>Formato:</b> teoria, leitura de código, exercício e quiz.</p><p><b>Ferramentas:</b> leitura do código; execução prática será feita no ambiente Docker das próximas aulas.</p></div>
   <div class="aside-card"><b>Mapa dos conceitos</b><ul><li>DAG: definição do workflow.</li><li>Task: etapa lógica.</li><li>DAG Run: execução do workflow.</li><li>Task Instance: execução da etapa.</li><li>Upstream/downstream: relações de dependência.</li><li>State: situação operacional da instância.</li></ul></div>
   <div class="aside-card"><b>Critério de conclusão</b><p>Você consegue olhar para um grafo e explicar quantas DAGs, Tasks, DAG Runs e Task Instances estão envolvidas; consegue interpretar os estados e explicar por que uma tarefa está ou não elegível para executar.</p></div>
   <div class="aside-card"><b>Tempo sugerido</b><ul><li>10 min — visão geral e DAG.</li><li>10 min — Tasks e dependências.</li><li>15 min — DAG Runs e Task Instances.</li><li>15 min — estados e ciclo de execução.</li><li>10 min — exemplo de código.</li><li>10 min — exercício e quiz.</li></ul></div>
  </aside>
 </div>
</section>

<section class="panel lesson-complement" id="aula02-podcast" aria-labelledby="aula02-podcast-titulo">
 <div class="eyebrow">Material complementar · Aula 02</div>
 <h2 id="aula02-podcast-titulo">Podcast: Os pilares fundamentais do Apache Airflow</h2>
 <p>Complemente a leitura da aula 02 com este episódio em áudio. A escuta é opcional e pode ser feita no seu ritmo.</p>
 <p class="small">Duração aproximada: 16 min 36 s · Formato M4A · 12,1 MB</p>
 <audio class="lesson-podcast-player" controls preload="none" aria-label="Podcast da aula 02: Os pilares fundamentais do Apache Airflow">
  <source src="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula02-os-pilares-fundamentais-do-apache-airflow.m4a" type="audio/mp4">
  Seu navegador não oferece reprodução de áudio. Use o link abaixo para baixar o podcast.
 </audio>
 <p><a class="btn alt" href="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula02-os-pilares-fundamentais-do-apache-airflow.m4a" download target="_blank" rel="noopener">Baixar podcast da aula 02 (.m4a)</a></p>
 <p class="small">O áudio é carregado da hospedagem e exige conexão. Baixe o podcast para ouvi-lo offline.</p>
</section>

<section class="panel lesson-complement" id="aula02-video" aria-labelledby="aula02-video-titulo">
 <div class="eyebrow">Material complementar · Aula 02</div>
 <h2 id="aula02-video-titulo">Vídeo: Conceitos fundamentais do Airflow</h2>
 <p>Assista ao vídeo como complemento ao estudo da aula 02. Você pode pausar e rever os trechos no seu ritmo.</p>
 <p class="small">Duração aproximada: 6 min 49 s · Vídeo no YouTube</p>
 <iframe class="lesson-video-player" width="560" height="315" src="https://www.youtube-nocookie.com/embed/YT_U6nXN-iE?playsinline=1&amp;autoplay=0" title="Airflow Academy · Aula 02 — DAGs, Tasks, DAG Runs e Task Instances" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
 <p><a class="btn alt" href="https://youtu.be/YT_U6nXN-iE" target="_blank" rel="noopener">Assistir no YouTube</a></p>
 <p class="small">A reprodução exige conexão com a internet. Se o player não carregar, use o link para assistir no YouTube.</p>
</section>
