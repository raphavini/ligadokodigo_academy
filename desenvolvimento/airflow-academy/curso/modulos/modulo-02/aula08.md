<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula08">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 2 • AULA 08</div>
  <h2>TaskFlow API em profundidade</h2>
  <p>Domine a forma declarativa de construir workflows com Python: entenda o papel dos decorators, a criação de dependências por argumentos, o contrato de dados via XCom, múltiplas saídas e a composição entre tarefas TaskFlow e Operators tradicionais.</p>
  <div class="lesson-meta"><span>75 minutos</span><span>Nível: intermediário</span><span>Teoria + laboratório</span><span>Airflow 3.4.1</span></div>
 </div>
 <div class="lesson-layout">
  <article class="lesson-content">
   <h3>1. Objetivos de aprendizagem</h3>
   <ul>
    <li>Explicar a diferença entre uma função Python comum e uma função decorada com <code>@task</code>.</li>
    <li>Definir uma DAG com <code>@dag</code> e tarefas com <code>@task</code>, usando a API pública do Airflow 3.</li>
    <li>Entender por que chamar uma tarefa durante a definição da DAG não executa imediatamente seu corpo Python.</li>
    <li>Usar argumentos e retornos para criar dependências implícitas por meio de <code>XComArg</code>.</li>
    <li>Escolher entre retorno único, dicionário completo e <code>multiple_outputs=True</code>.</li>
    <li>Combinar TaskFlow com Operators tradicionais e reutilizar tarefas com <code>.override()</code>.</li>
    <li>Definir limites seguros para o conteúdo transportado por XCom.</li>
   </ul>

   <h3>2. O que a TaskFlow API resolve?</h3>
   <p>Antes da TaskFlow API, era comum criar uma instância de <code>PythonOperator</code>, configurar <code>python_callable</code>, declarar parâmetros e conectar tarefas manualmente. A TaskFlow API reduz esse código repetitivo: uma função decorada representa uma tarefa e seus argumentos/retornos expressam o fluxo de dados.</p>
   <p>Ela não elimina o modelo central do Airflow. O Scheduler continua agendando Task Instances, os estados continuam sendo controlados pelo Airflow e os valores retornados continuam sendo armazenados e recuperados por XCom. A diferença é a experiência de autoria.</p>
   <div class="keybox"><b>Ideia central</b><p>TaskFlow é uma API declarativa de autoria. Você descreve tarefas como funções Python e conecta o fluxo usando os valores que uma tarefa produz e outra consome. O Airflow constrói o grafo; não transforma o pipeline em uma execução Python sequencial comum.</p></div>

   <h3>3. Os dois decorators fundamentais: <code>@dag</code> e <code>@task</code></h3>
   <p>Em Airflow 3.x, os exemplos atuais de autoria devem importar <code>dag</code> e <code>task</code> de <code>airflow.sdk</code>. O decorator <code>@dag</code> transforma uma função de fábrica em uma definição de DAG. O decorator <code>@task</code> transforma uma função Python em uma tarefa que será executada pelo Airflow.</p>
   <pre class="codebox"><code>import pendulum
from airflow.sdk import dag, task

@dag(
    dag_id="academy_taskflow_basico",
    description="Exemplo de composição com TaskFlow API",
    schedule="@daily",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    tags=["academy", "taskflow"],
)
def pipeline_taskflow():
    @task
    def extrair():
        return {"pedidos": 120, "valor_total": 18450.75}

    @task
    def validar(dados: dict) -> dict:
        if dados["pedidos"] &lt;= 0:
            raise ValueError("Nenhum pedido encontrado")
        return dados

    @task
    def publicar(dados: dict):
        print(f"Pedidos: {dados['pedidos']}")
        print(f"Total: R$ {dados['valor_total']:.2f}")

    dados_brutos = extrair()
    dados_validos = validar(dados_brutos)
    publicar(dados_validos)

pipeline_taskflow()</code></pre>
   <p>O decorator <code>@dag</code> recebe configurações da DAG. A função decorada é executada durante a construção do grafo para declarar tarefas e dependências. Já o corpo das funções <code>@task</code> será executado posteriormente, em runtime, por uma Task Instance.</p>
   <div class="callout"><b>Atenção ao momento de execução</b><p>As chamadas <code>extrair()</code>, <code>validar(...)</code> e <code>publicar(...)</code> dentro da função da DAG constroem o grafo. Elas não executam imediatamente as instruções do corpo das tarefas. O resultado da chamada é uma referência ao valor que será produzido durante a execução.</p></div>

   <h3>4. Dependências implícitas e o papel do XComArg</h3>
   <p>Quando uma tarefa TaskFlow é chamada durante a definição da DAG, o Airflow retorna um objeto de referência, normalmente um <code>XComArg</code>. Esse objeto representa o resultado futuro da tarefa. Quando ele é passado como argumento para outra tarefa, o Airflow identifica a dependência e cria a aresta no grafo.</p>
   <pre class="codebox"><code>resultado_extracao = extrair()
resultado_validacao = validar(resultado_extracao)
publicar(resultado_validacao)</code></pre>
   <p>O grafo resultante é <code>extrair → validar → publicar</code>. O Python não está passando o dicionário real entre funções nesse momento. Está passando referências que o Airflow resolverá quando as tarefas forem executadas.</p>
   <table class="compare">
    <thead><tr><th>Expressão no arquivo DAG</th><th>Significado durante a construção</th></tr></thead>
    <tbody>
     <tr><td><code>dados = extrair()</code></td><td>Cria/declara a tarefa e obtém uma referência ao seu retorno.</td></tr>
     <tr><td><code>validar(dados)</code></td><td>Declara a tarefa seguinte e registra a dependência em relação à origem de <code>dados</code>.</td></tr>
     <tr><td><code>publicar(dados_validos)</code></td><td>Declara outra tarefa dependente do resultado da validação.</td></tr>
    </tbody>
   </table>
   <p>Dependências também podem ser declaradas explicitamente com <code>&gt;&gt;</code> e <code>&lt;&lt;</code> quando necessário, mas a passagem de XComArgs costuma deixar o fluxo de dados mais legível.</p>

   <h3>5. XCom: transporte de pequenos resultados entre tarefas</h3>
   <p>Tasks são isoladas: podem executar em processos, containers, workers ou máquinas diferentes. Uma variável Python em memória não é compartilhada automaticamente entre elas. XCom é o mecanismo do Airflow para comunicar pequenos valores serializáveis entre Task Instances, normalmente associados a uma execução específica da DAG.</p>
   <ul>
    <li>Uma tarefa TaskFlow publica automaticamente seu valor de retorno na chave padrão <code>return_value</code>.</li>
    <li>Uma tarefa downstream pode consumir esse valor por meio do argumento recebido como XComArg.</li>
    <li>Os valores precisam ser serializáveis conforme as configurações e os serializers disponíveis.</li>
    <li>XCom não é um mecanismo de transporte de grandes datasets nem um substituto para GCS, BigQuery, bancos ou armazenamento de objetos.</li>
   </ul>
   <div class="keybox"><b>Regra prática para engenharia de dados</b><p>Retorne metadados: caminho de um arquivo no GCS, nome de uma tabela, contagem de linhas, identificador de lote, status ou parâmetros de consulta. Não retorne DataFrames, arquivos, grandes listas de registros ou conteúdo de tabelas. Grave os dados no sistema apropriado e passe apenas a referência.</p></div>
   <p><b>Nuance:</b> o Airflow oferece backend de XCom baseado em object storage para cenários específicos em que valores maiores precisam ser armazenados fora do banco de metadados. Isso não muda o princípio de arquitetura: datasets de produção devem residir em sistemas de armazenamento/processamento próprios, e o XCom deve continuar representando a comunicação operacional entre tarefas.</p>

   <h3>6. Dicionários e múltiplas saídas</h3>
   <p>Por padrão, o retorno de um dicionário pode ser tratado como um único valor de retorno. Se você deseja que cada chave seja publicada como uma saída XCom separada, configure <code>multiple_outputs=True</code>.</p>
   <pre class="codebox"><code>@task(multiple_outputs=True)
def coletar_metricas():
    return {
        "linhas_lidas": 15000,
        "linhas_validas": 14820,
        "arquivo_uri": "gs://lake-bronze/vendas/lote-001.jsonl",
    }

@task
def registrar_resumo(linhas_lidas: int, arquivo_uri: str):
    print(f"Lidas: {linhas_lidas}")
    print(f"Origem: {arquivo_uri}")

metricas = coletar_metricas()
registrar_resumo(
    linhas_lidas=metricas["linhas_lidas"],
    arquivo_uri=metricas["arquivo_uri"],
)</code></pre>
   <p>Com <code>multiple_outputs=True</code>, as chaves podem ser referenciadas individualmente. Sem essa opção, passe o dicionário inteiro para a próxima tarefa e acesse as chaves dentro dela. Escolha o formato que deixa o contrato entre tarefas mais claro; não fragmente saídas sem necessidade.</p>
   <table class="compare">
    <thead><tr><th>Estratégia</th><th>Quando usar</th><th>Trade-off</th></tr></thead>
    <tbody>
     <tr><td>Retorno simples</td><td>Uma informação pequena e bem definida.</td><td>Contrato simples e direto.</td></tr>
     <tr><td>Dicionário como retorno único</td><td>Um conjunto coeso de metadados consumido em conjunto.</td><td>Downstream recebe e interpreta o objeto inteiro.</td></tr>
     <tr><td><code>multiple_outputs=True</code></td><td>Consumidores precisam de campos independentes.</td><td>Mais chaves XCom; exige nomes de campos estáveis.</td></tr>
    </tbody>
   </table>

   <h3>7. Composição com Operators tradicionais</h3>
   <p>TaskFlow e Operators não são abordagens mutuamente exclusivas. É comum usar TaskFlow para lógica Python própria e um Operator quando existe uma integração pronta ou quando o Operator oferece melhor abstração operacional. O atributo <code>.output</code> de um Operator pode ser consumido por uma tarefa TaskFlow, e um XComArg pode alimentar parâmetros templated de Operators compatíveis.</p>
   <pre class="codebox"><code>from airflow.sdk import dag, task
from airflow.providers.standard.operators.bash import BashOperator
import pendulum

@dag(
    dag_id="academy_taskflow_com_operator",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
)
def fluxo_hibrido():
    preparar = BashOperator(
        task_id="preparar_ambiente",
        bash_command="echo 'Preparação concluída'",
    )

    @task
    def registrar_saida(mensagem: str):
        print(mensagem)

    registrar_saida(preparar.output)

fluxo_hibrido()</code></pre>
   <p>O exemplo ilustra a composição usando a saída do Operator. Para que um Operator produza valor consumível, ele precisa publicar esse resultado em XCom — por exemplo, por meio do comportamento de retorno e de <code>do_xcom_push</code> suportado pelo Operator. Verifique a documentação do provider e do Operator específico.</p>

   <h3>8. Reutilização e personalização com <code>.override()</code></h3>
   <p>Uma função decorada pode ser reutilizada em mais de um ponto da DAG ou em diferentes DAGs. O método <code>.override()</code> permite personalizar atributos da tarefa em uma chamada, como <code>task_id</code>, número de retries ou pool, sem duplicar a função Python.</p>
   <pre class="codebox"><code>@task(retries=1)
def validar_arquivo(uri: str):
    print(f"Validando {uri}")

validar_arquivo.override(
    task_id="validar_bronze",
    retries=3,
)("gs://lake/bronze/vendas/")

validar_arquivo.override(
    task_id="validar_silver",
    retries=2,
)("gs://lake/silver/vendas/")</code></pre>
   <p>Use IDs distintos e estáveis para cada instância. A reutilização deve simplificar a manutenção, não esconder diferenças relevantes entre etapas.</p>

   <h3>9. Contexto de execução dentro de uma tarefa</h3>
   <p>O contexto do Airflow só existe em runtime. No Airflow 3.x, você pode solicitar explicitamente argumentos de contexto suportados na assinatura da função ou obter o contexto corrente com a API apropriada. Prefira declarar apenas o que a tarefa realmente utiliza.</p>
   <pre class="codebox"><code>from airflow.sdk import task
from airflow.sdk.types import DagRunProtocol
from airflow.sdk import TaskInstance

@task
def logar_execucao(task_instance: TaskInstance, dag_run: DagRunProtocol):
    print(f"DAG run: {dag_run.run_id}")
    print(f"Task: {task_instance.task_id}")
    print(f"Tentativa: {task_instance.try_number}")</code></pre>
   <p>Evite depender de variáveis globais mutáveis ou de valores calculados durante o parsing. Informações de execução devem ser lidas em runtime, dentro da tarefa. A Aula 09 aprofundará Params, templates e contexto.</p>

   <h3>10. Boas práticas e erros comuns</h3>
   <ul>
    <li><b>Não processe grandes volumes em XCom:</b> use GCS, BigQuery, bancos ou serviços de processamento e passe referências.</li>
    <li><b>Não confunda declaração com execução:</b> chamar a função decorada no corpo da DAG constrói o grafo.</li>
    <li><b>Evite lógica pesada no escopo global:</b> mantenha parsing rápido e determinístico.</li>
    <li><b>Defina contratos claros:</b> documente tipo, significado e unidade dos valores retornados.</li>
    <li><b>Prefira dados serializáveis:</b> não dependa de objetos arbitrários que o ambiente não consegue serializar.</li>
    <li><b>Projete tarefas idempotentes:</b> retries podem executar novamente o corpo da tarefa.</li>
    <li><b>Não use XCom como banco de estado:</b> XCom é comunicação entre tarefas de uma execução, não armazenamento durável de negócio.</li>
    <li><b>Escolha a abstração certa:</b> TaskFlow para funções Python; Operators para integrações e operações já encapsuladas.</li>
   </ul>

   <h3>11. Laboratório prático — pipeline de vendas com TaskFlow</h3>
   <p><b>Cenário:</b> construir um pipeline didático de ingestão de vendas. A extração retorna apenas metadados simulados; a transformação calcula métricas; a publicação registra o resultado. Em um cenário real, os dados brutos seriam gravados em GCS ou BigQuery, e o XCom carregaria apenas a URI e os indicadores.</p>
   <h4>Passo 1 — crie o arquivo <code>dags/academy_taskflow_vendas.py</code></h4>
   <pre class="codebox"><code>import pendulum
from airflow.sdk import dag, task

@dag(
    dag_id="academy_taskflow_vendas",
    description="Pipeline didático com TaskFlow API",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    tags=["academy", "taskflow", "vendas"],
)
def academy_taskflow_vendas():
    @task
    def extrair() -> dict:
        # Simula a extração e retorna metadados, não o dataset.
        return {
            "source_uri": "gs://academy-bronze/vendas/lote-001.jsonl",
            "rows_read": 1200,
            "gross_amount": 98500.00,
        }

    @task(multiple_outputs=True)
    def transformar(raw: dict) -> dict:
        if raw["rows_read"] == 0:
            raise ValueError("Lote vazio")
        return {
            "source_uri": raw["source_uri"],
            "rows_processed": raw["rows_read"],
            "net_amount": round(raw["gross_amount"] * 0.97, 2),
        }

    @task
    def publicar(source_uri: str, rows_processed: int, net_amount: float):
        print(f"Origem: {source_uri}")
        print(f"Linhas processadas: {rows_processed}")
        print(f"Valor líquido: {net_amount:.2f}")

    raw = extrair()
    curated = transformar(raw)
    publicar(
        source_uri=curated["source_uri"],
        rows_processed=curated["rows_processed"],
        net_amount=curated["net_amount"],
    )

academy_taskflow_vendas()</code></pre>
   <h4>Passo 2 — valide o arquivo</h4>
   <pre class="codebox"><code>python -m py_compile dags/academy_taskflow_vendas.py</code></pre>
   <p>Essa verificação valida a sintaxe Python, mas não substitui o teste de importação/parsing no ambiente Airflow com os providers e dependências corretos.</p>
   <h4>Passo 3 — teste no ambiente local</h4>
   <ol>
    <li>Coloque o arquivo no diretório de DAGs do ambiente Docker Compose da Aula 05.</li>
    <li>Confirme que a DAG aparece na interface e que não há erro de importação.</li>
    <li>Abra o Graph View e identifique as três tarefas e suas dependências.</li>
    <li>Dispare a DAG manualmente.</li>
    <li>Inspecione os logs e os XComs das tarefas de extração e transformação.</li>
    <li>Altere temporariamente <code>rows_read</code> para zero e observe a falha de validação; depois restaure o valor.</li>
   </ol>
   <h4>Passo 4 — reflexão de arquitetura</h4>
   <p>Imagine que o lote tenha 20 milhões de linhas. A tarefa de extração deve gravar os dados em um destino apropriado e retornar uma URI, um identificador de lote e contagens. A tarefa seguinte lê essa referência e delega a transformação a BigQuery, Dataproc ou outro mecanismo adequado. O Airflow coordena as etapas; não deve transportar o dataset em XCom.</p>

   <h3>12. Checklist de conclusão</h3>
   <div class="quiz">
    <label><input type="checkbox"> Sei explicar a diferença entre função Python e tarefa decorada com <code>@task</code>.</label>
    <label><input type="checkbox"> Consigo declarar uma DAG usando <code>@dag</code> e imports de <code>airflow.sdk</code>.</label>
    <label><input type="checkbox"> Entendo como argumentos XComArg criam dependências.</label>
    <label><input type="checkbox"> Sei escolher entre retorno único e <code>multiple_outputs=True</code>.</label>
    <label><input type="checkbox"> Sei combinar TaskFlow com a saída de um Operator compatível.</label>
    <label><input type="checkbox"> Evito passar DataFrames ou grandes datasets via XCom.</label>
    <label><input type="checkbox"> Validei a DAG no ambiente local e inspecionei o Graph View e os logs.</label>
   </div>

   <h3>13. Avaliação rápida</h3>
   <details><summary><b>1. O que uma chamada <code>minha_task()</code> retorna durante a construção da DAG?</b></summary><p><b>Resposta:</b> Uma referência à tarefa/ao seu resultado futuro, normalmente representada por XComArg. O corpo da função será executado quando a Task Instance rodar.</p></details>
   <details><summary><b>2. Como o Airflow identifica uma dependência entre duas tarefas TaskFlow?</b></summary><p><b>Resposta:</b> Ao receber como argumento uma referência produzida por outra tarefa, o Airflow registra a relação upstream/downstream no grafo.</p></details>
   <details><summary><b>3. Qual a diferença de <code>multiple_outputs=True</code>?</b></summary><p><b>Resposta:</b> O dicionário retornado é dividido em XComs por chave, permitindo referenciar campos individualmente. Sem essa opção, o dicionário é tratado como o retorno completo.</p></details>
   <details><summary><b>4. Por que não retornar um DataFrame grande por XCom?</b></summary><p><b>Resposta:</b> XCom foi projetado para pequenos valores serializáveis. Grandes objetos pressionam o banco/metadados e acoplam tarefas ao transporte de dados. Armazene o dataset em GCS/BigQuery e passe uma referência.</p></details>
   <details><summary><b>5. TaskFlow substitui todos os Operators?</b></summary><p><b>Resposta:</b> Não. As duas abordagens podem coexistir. TaskFlow é apropriada para funções Python; Operators encapsulam operações e integrações específicas.</p></details>

   <h3>14. Resumo e referências oficiais</h3>
   <ul>
    <li>TaskFlow simplifica a autoria sem alterar o modelo de execução distribuída do Airflow.</li>
    <li><code>@dag</code> define a DAG; <code>@task</code> transforma funções em tarefas executáveis.</li>
    <li>Chamadas TaskFlow durante a definição constroem o grafo; não executam o corpo da função.</li>
    <li>XComArg representa valores futuros e permite dependências implícitas.</li>
    <li>XCom deve transportar pequenos metadados e referências, nunca grandes datasets.</li>
    <li>TaskFlow pode ser combinado com Operators tradicionais e tarefas reutilizadas com <code>.override()</code>.</li>
   </ul>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/taskflow.html" target="_blank" rel="noopener">TaskFlow — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/xcoms.html" target="_blank" rel="noopener">XComs — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/tutorial/taskflow.html" target="_blank" rel="noopener">Tutorial oficial de TaskFlow API</a></li>
   </ul>
  </article>
  <aside class="lesson-aside">
   <div class="aside-card"><b>Roteiro sugerido</b><p>8 min: motivação e conceitos.</p><p>12 min: @dag, @task e XComArg.</p><p>12 min: XCom e múltiplas saídas.</p><p>10 min: composição com Operators e override.</p><p>25 min: laboratório.</p><p>8 min: avaliação e revisão.</p></div>
   <div class="aside-card"><b>Artefato principal</b><p>DAG TaskFlow de vendas com três tarefas, contrato de metadados, múltiplas saídas e validação local.</p></div>
   <div class="aside-card"><b>Conexão com GCP</b><p>Em pipelines reais, grave dados no GCS/BigQuery e use XCom para transmitir URI, partição, contagem e identificador de lote. O processamento pesado fica no serviço especializado.</p></div>
   <div class="aside-card"><b>Critério de conclusão</b><p>Você consegue construir, explicar, testar e depurar uma DAG TaskFlow, além de justificar quando usar XCom ou um Operator tradicional.</p></div>
  </aside>
 </div>
</section>


<section class="panel lesson-complement" id="aula08-infografico" aria-labelledby="aula08-revisao-visual-titulo">
 <div class="eyebrow">Revisão visual · Aula 08</div>
 <figure class="lesson-figure" id="aula08-revisao-visual" aria-labelledby="aula08-revisao-visual-titulo">
  <h2 id="aula08-revisao-visual-titulo">TaskFlow API em profundidade</h2>
  <p>Depois de estudar a aula, use este mapa para revisar os conceitos e relacioná-los ao laboratório.</p>
  <a href="assets/ilustracoes/aula08-taskflow-api.png" target="_blank" rel="noopener" aria-label="Abrir infográfico da aula 08 em tamanho original, em nova aba">
   <img src="assets/ilustracoes/aula08-taskflow-api.png" width="2720" height="1530" loading="lazy" decoding="async" alt="Infográfico da TaskFlow API: autoria com dag e task, referências XComArg, dependências implícitas, pequenos metadados e etapas de validação, transformação e diagnóstico.">
  </a>
  <figcaption>
   <p><a href="assets/ilustracoes/aula08-taskflow-api.png" target="_blank" rel="noopener">Ampliar infográfico (nova aba)</a> · <a href="assets/ilustracoes/aula08-taskflow-api.png" download>Baixar infográfico (.png)</a></p>
   <p><strong>Como ler o resumo:</strong> Os desenhos de código com @python() são simbólicos: nos exemplos Python desta aula, use @dag e @task importados de airflow.sdk. TaskFlow não limita automaticamente o tamanho dos retornos: o código da tarefa roda durante a execução, e seus valores podem ser gravados em XCom. Prefira pequenos valores ou URIs; multiple_outputs=True separa saídas de dicionário e não torna dados grandes adequados para XCom.</p>
   <details><summary>Descrição textual do infográfico</summary>
    <p>Ao montar a DAG, a chamada de uma função decorada com task cria uma tarefa e retorna uma referência XComArg, sem executar imediatamente o corpo da função. Usar essa referência como entrada de outra tarefa estabelece uma dependência.</p>
    <p>Durante a execução, as tarefas produzem e consomem valores via XCom. Mantenha esses valores pequenos e use armazenamento externo para conjuntos de dados maiores.</p>
    <p>O laboratório combina extração e validação das entradas, cálculo de métricas, saídas de dicionário e publicação de resumos. Inspecione os logs e simule falhas controladas para observar tentativas e estados.</p>
   </details>
   <p class="small">Para conferir os detalhes: <a href="https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/taskflow.html" target="_blank" rel="noopener">TaskFlow API</a> · <a href="https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/xcoms.html" target="_blank" rel="noopener">Valores e backends de XCom</a>.</p>
  </figcaption>
 </figure>
</section>

<section class="panel lesson-complement" id="aula08-video" aria-labelledby="aula08-video-titulo">
 <div class="eyebrow">Material complementar · Aula 08</div>
 <h2 id="aula08-video-titulo">Vídeo: TaskFlow API em profundidade</h2>
 <p>Aprofunde a relação entre funções Python, tarefas e dependências. Use os exemplos escritos da aula para praticar os conceitos apresentados.</p>
 <p class="small">Duração aproximada: 7 min 09 s · Vídeo no YouTube</p>
 <iframe class="lesson-video-player" width="560" height="315" src="https://www.youtube-nocookie.com/embed/CFNhkOgxdCk?playsinline=1&amp;autoplay=0" title="Airflow Aula 08 | TaskFlow API em profundidade" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
 <p><a class="btn alt" href="https://youtu.be/CFNhkOgxdCk" target="_blank" rel="noopener">Assistir no YouTube</a></p>
 <p class="small">A reprodução exige conexão com a internet. Se o player não carregar, use o link para assistir no YouTube.</p>
</section>


<section class="panel lesson-complement" id="aula08-podcast" aria-labelledby="aula08-podcast-titulo">
 <div class="eyebrow">Material complementar · Aula 08</div>
 <h2 id="aula08-podcast-titulo">Podcast: A nova TaskFlow API no Airflow 3</h2>
 <p>Use o áudio para revisar os conceitos da aula e retome o roteiro escrito para praticar os exemplos.</p>
 <p class="small">Duração aproximada: 22 min 31 s · Áudio em português</p>
 <audio class="lesson-podcast-player" controls preload="none" aria-label="Podcast da aula 08: A nova TaskFlow API no Airflow 3">
  <source src="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula08-a-nova-taskflow-api-no-airflow-3.m4a" type="audio/mp4">
  Seu navegador não oferece reprodução de áudio. Use o link abaixo para baixar o podcast.
 </audio>
 <p><a class="btn alt" href="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula08-a-nova-taskflow-api-no-airflow-3.m4a" download target="_blank" rel="noopener">Baixar podcast da aula 08 (.m4a)</a></p>
 <p class="small">O áudio é carregado da hospedagem e exige conexão. Baixe o podcast para ouvi-lo offline.</p>
</section>
