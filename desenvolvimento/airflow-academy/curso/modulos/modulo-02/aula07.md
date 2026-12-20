<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula07">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 2 • AULA 07</div>
  <h2>Estrutura de projetos e definição de DAGs</h2>
  <p>Organize um projeto Airflow de forma sustentável: separe DAGs, bibliotecas e configurações, entenda como o DAG Processor descobre workflows e aplique convenções que facilitam manutenção, testes e colaboração.</p>
  <div class="lesson-meta"><span>50 minutos</span><span>Nível: essencial</span><span>Teoria + laboratório</span><span>Airflow 3.4.1</span></div>
 </div>
 <div class="lesson-layout">
  <article class="lesson-content">
   <h3>1. Objetivos de aprendizagem</h3>
   <ul>
    <li>Entender a função do diretório de DAGs e como o Airflow descobre arquivos.</li>
    <li>Organizar um repositório com DAGs, bibliotecas, testes e dependências.</li>
    <li>Separar código de orquestração da lógica de negócio reutilizável.</li>
    <li>Evitar efeitos colaterais durante o parsing.</li>
    <li>Aplicar convenções de nomes, imports e configuração por ambiente.</li>
    <li>Validar a estrutura localmente antes de publicar DAGs.</li>
   </ul>

   <h3>2. O diretório de DAGs não é o projeto inteiro</h3>
   <p>O diretório configurado em <code>dags_folder</code> é o ponto de descoberta dos arquivos de DAG. Ele não precisa conter toda a aplicação. Um projeto organizado mantém a definição dos workflows separada de bibliotecas, testes, documentação e arquivos de configuração.</p>
   <p>Quando o projeto cresce, concentrar toda a lógica em um único arquivo Python torna difícil testar, reutilizar e revisar mudanças. A DAG deve descrever a orquestração; funções de negócio podem ficar em módulos próprios, com testes independentes.</p>
   <div class="callout"><b>Princípio de engenharia</b><p>Uma DAG deve ser uma camada fina de orquestração. Ela conecta tarefas e define políticas operacionais. A lógica de domínio deve ficar em código Python reutilizável, testável e independente do runtime do Airflow sempre que possível.</p></div>

   <h3>3. Estrutura recomendada para o repositório</h3>
   <p>Vamos evoluir o projeto criado na Aula 05 para uma estrutura que comporte mais DAGs e código compartilhado:</p>
   <pre><code>airflow-academy/
├── dags/
│   ├── vendas/
│   │   ├── __init__.py
│   │   └── dag_pipeline_vendas.py
│   ├── financeiro/
│   │   └── dag_fechamento_diario.py
│   └── common/
│       ├── __init__.py
│       └── callbacks.py
├── include/
│   └── sql/
│       └── vendas_por_dia.sql
├── src/
│   └── academy/
│       ├── __init__.py
│       ├── vendas/
│       │   ├── __init__.py
│       │   └── transform.py
│       └── validation/
│           ├── __init__.py
│           └── rules.py
├── tests/
│   ├── dags/
│   └── unit/
├── config/
├── logs/
├── plugins/
├── requirements.txt
├── docker-compose.yaml
├── .env
└── .gitignore</code></pre>
   <p>Essa é uma convenção didática, não uma estrutura obrigatória do Airflow. Em projetos maiores, o pacote Python pode ser instalado na imagem ou disponibilizado de forma versionada para garantir que DAG Processor e workers tenham as mesmas dependências.</p>
   <table>
    <thead><tr><th>Diretório</th><th>Responsabilidade</th></tr></thead>
    <tbody>
     <tr><td><code>dags/</code></td><td>Definições de DAGs e módulos auxiliares estritamente relacionados à autoria de workflows.</td></tr>
     <tr><td><code>src/</code></td><td>Lógica de domínio, funções reutilizáveis e integrações testáveis.</td></tr>
     <tr><td><code>include/</code></td><td>Arquivos de apoio, como SQL, templates e pequenos recursos versionados.</td></tr>
     <tr><td><code>tests/</code></td><td>Testes unitários e testes de integridade das DAGs.</td></tr>
     <tr><td><code>config/</code></td><td>Configurações não secretas e arquivos específicos do ambiente, quando aplicável.</td></tr>
     <tr><td><code>plugins/</code></td><td>Extensões do Airflow quando há necessidade real de plugin.</td></tr>
    </tbody>
   </table>

   <h3>4. Como o Airflow descobre uma DAG</h3>
   <p>O DAG Processor examina os arquivos configurados para descoberta, importa o código Python e registra os objetos DAG encontrados. Esse parsing é recorrente, portanto o arquivo deve ser rápido, determinístico e seguro para ser importado repetidamente.</p>
   <p>Em termos simplificados:</p>
   <ol>
    <li>O arquivo Python fica disponível no DAG Bundle/diretório configurado.</li>
    <li>O DAG Processor identifica arquivos que podem conter DAGs.</li>
    <li>O Python importa o módulo e executa o código no escopo global.</li>
    <li>As definições decoradas e instanciadas são identificadas e registradas.</li>
    <li>O Scheduler usa as informações serializadas para decidir quando criar DAG Runs e liberar tarefas.</li>
   </ol>
   <div class="callout warning"><b>Parsing não é execução de tarefa</b><p>O corpo de uma função decorada com <code>@task</code> não deve ser executado no momento de importação. A chamada da função dentro do construtor da DAG cria a representação da tarefa; o corpo é executado mais tarde, por uma Task Instance.</p></div>

   <h3>5. O que evitar no escopo global</h3>
   <p>O trecho abaixo é um anti-pattern: cada parsing pode disparar uma chamada externa, causando lentidão, indisponibilidade ou resultados inconsistentes na descoberta das DAGs.</p>
   <pre><code># NÃO faça isto no topo do arquivo da DAG
import requests

resposta = requests.get(
    "https://api.exemplo.com/configuracao",
    timeout=30,
)
CONFIG = resposta.json()</code></pre>
   <p>Prefira executar a chamada dentro de uma tarefa:</p>
   <pre><code>from airflow.sdk import task

@task
def carregar_configuracao():
    import requests

    resposta = requests.get(
        "https://api.exemplo.com/configuracao",
        timeout=30,
    )
    resposta.raise_for_status()
    return resposta.json()</code></pre>
   <p>Também evite:</p>
   <ul>
    <li>Conectar a bancos de dados no momento do import.</li>
    <li>Ler arquivos grandes ou executar transformações no escopo global.</li>
    <li>Usar valores aleatórios ou relógio atual para construir estrutura da DAG.</li>
    <li>Consultar Airflow Variables repetidamente no topo do arquivo sem necessidade.</li>
    <li>Executar subprocessos ou comandos shell durante parsing.</li>
   </ul>

   <h3>6. Separando lógica de negócio da DAG</h3>
   <p>Imagine que a transformação de vendas será usada por uma DAG diária, um teste unitário e talvez um processo batch independente. A lógica não deve depender de objetos do Airflow.</p>
   <p>Crie <code>src/academy/vendas/transform.py</code>:</p>
   <pre><code>def calcular_resumo(registros):
    if not registros:
        raise ValueError("Lista de vendas vazia")

    quantidade = len(registros)
    unidades = sum(item["quantidade"] for item in registros)
    faturamento = sum(
        item["quantidade"] * item["preco"]
        for item in registros
    )

    return {
        "registros": quantidade,
        "unidades": unidades,
        "faturamento": round(faturamento, 2),
    }</code></pre>
   <p>A DAG importa essa função e define quando ela deve ser executada:</p>
   <pre><code>from airflow.sdk import dag, task
import pendulum

from academy.vendas.transform import calcular_resumo


@dag(
    dag_id="vendas_resumo_diario",
    schedule=None,
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
)
def vendas_resumo_diario():

    @task
    def transformar(registros):
        return calcular_resumo(registros)

    dados = [
        {"quantidade": 2, "preco": 10.0},
        {"quantidade": 1, "preco": 25.0},
    ]

    transformar(dados)


vendas_resumo_diario()</code></pre>
   <p>Em ambiente Docker, garanta que o pacote <code>academy</code> esteja instalado ou disponível no <code>PYTHONPATH</code> de todos os componentes que precisam importar o código. Em produção, prefira empacotar e versionar a biblioteca, evitando depender de caminhos locais implícitos.</p>

   <h3>7. Naming conventions e metadados</h3>
   <p>IDs devem ser estáveis, legíveis e únicos no ambiente. Uma convenção pode incluir domínio, processo e frequência, sem codificar informações que mudam a cada execução.</p>
   <table>
    <thead><tr><th>Elemento</th><th>Exemplo</th><th>Recomendação</th></tr></thead>
    <tbody>
     <tr><td><code>dag_id</code></td><td><code>vendas_resumo_diario</code></td><td>snake_case, estável e descritivo.</td></tr>
     <tr><td>Task ID</td><td><code>validar_registros</code></td><td>Verbo + objeto, sem datas dinâmicas.</td></tr>
     <tr><td>Tags</td><td><code>["vendas", "bronze"]</code></td><td>Classificação útil para filtros e operação.</td></tr>
     <tr><td>Descrição</td><td>“Atualiza resumo diário de vendas”</td><td>Explique objetivo, fonte e resultado.</td></tr>
    </tbody>
   </table>
   <p>Não crie um <code>dag_id</code> diferente para cada data. O identificador representa o workflow; cada período de processamento é identificado pela DAG Run e seu intervalo temporal.</p>

   <h3>8. Configuração por ambiente e segredos</h3>
   <p>O mesmo código de DAG deve poder ser promovido entre desenvolvimento, homologação e produção. Evite duplicar arquivos com pequenas diferenças de ambiente.</p>
   <ul>
    <li>Use Connections para endpoints e autenticação de sistemas externos.</li>
    <li>Use Secrets Backend para integração com cofres de segredos.</li>
    <li>Use variáveis de ambiente ou configuração do deployment para parâmetros operacionais não secretos.</li>
    <li>Use Params para valores de execução que precisam ser fornecidos ou validados no disparo.</li>
    <li>Não grave senhas, tokens ou chaves privadas no Git, em DAGs ou em arquivos de exemplo.</li>
   </ul>

   <h3>9. Laboratório: criar a estrutura e validar uma DAG</h3>
   <p>Dentro do projeto Docker Compose da Aula 05:</p>
   <ol>
    <li>Crie as pastas <code>src/academy/vendas</code> e <code>tests/unit</code>.</li>
    <li>Crie os arquivos <code>__init__.py</code> necessários.</li>
    <li>Coloque a função <code>calcular_resumo</code> no módulo de domínio.</li>
    <li>Crie uma DAG que importe a função e a invoque dentro de uma tarefa.</li>
    <li>Garanta que o pacote esteja disponível no ambiente de parsing e execução.</li>
    <li>Reinicie ou aguarde o parsing e confira os logs do DAG Processor.</li>
    <li>Confirme que a DAG aparece na interface e execute um teste.</li>
   </ol>
   <p>Para uma verificação inicial de sintaxe e import dos arquivos, utilize o ambiente Python que contém as mesmas dependências do Airflow:</p>
   <pre><code>python -m compileall dags src
python -c "from academy.vendas.transform import calcular_resumo; print(calcular_resumo([{'quantidade': 2, 'preco': 10.0}]))"</code></pre>
   <p>Em um ambiente Docker, execute a validação no container apropriado ou construa a imagem com o pacote instalado. O Python do host pode ter versões e dependências diferentes do runtime Airflow.</p>

   <h3>10. Teste unitário da lógica de domínio</h3>
   <p>Como a função de transformação não depende do Airflow, podemos testá-la diretamente com pytest. Crie <code>tests/unit/test_transform.py</code>:</p>
   <pre><code>from academy.vendas.transform import calcular_resumo


def test_calcular_resumo():
    registros = [
        {"quantidade": 2, "preco": 10.0},
        {"quantidade": 1, "preco": 25.0},
    ]

    resultado = calcular_resumo(registros)

    assert resultado == {
        "registros": 2,
        "unidades": 3,
        "faturamento": 45.0,
    }


def test_lista_vazia():
    try:
        calcular_resumo([])
        assert False, "Era esperado ValueError"
    except ValueError:
        pass</code></pre>
   <p>Execute:</p>
   <pre><code>pytest -q tests/unit</code></pre>
   <p>O teste unitário valida a regra de negócio sem precisar iniciar Scheduler, API Server ou banco de metadados. Em aulas futuras, ampliaremos a cobertura para testes de integridade das DAGs e testes de integração.</p>

   <h3>11. Checklist de qualidade do projeto</h3>
   <div class="checklist">
    <label><input type="checkbox"> DAGs estão separadas da lógica de domínio reutilizável.</label>
    <label><input type="checkbox"> O parsing não executa chamadas externas ou processamento pesado.</label>
    <label><input type="checkbox"> IDs são estáveis, únicos e legíveis.</label>
    <label><input type="checkbox"> Bibliotecas compartilhadas estão empacotadas ou disponíveis de forma explícita.</label>
    <label><input type="checkbox"> Dependências Python estão fixadas e reproduzíveis.</label>
    <label><input type="checkbox"> Segredos não estão versionados no repositório.</label>
    <label><input type="checkbox"> A lógica de domínio possui testes unitários.</label>
    <label><input type="checkbox"> O código foi validado no mesmo runtime/dependências do Airflow.</label>
   </div>

   <h3>12. Avaliação rápida</h3>
   <details><summary><b>1. Qual é a responsabilidade do diretório configurado em <code>dags_folder</code>?</b></summary><p><b>Resposta:</b> Disponibilizar arquivos para descoberta e parsing das DAGs. Ele não precisa conter toda a lógica da aplicação.</p></details>
   <details><summary><b>2. Por que chamadas HTTP no escopo global são um anti-pattern?</b></summary><p><b>Resposta:</b> Porque o parsing ocorre repetidamente e deve ser rápido e determinístico. Chamadas externas podem atrasar ou impedir a descoberta de DAGs.</p></details>
   <details><summary><b>3. Onde deve ficar uma regra de transformação reutilizável?</b></summary><p><b>Resposta:</b> Em um módulo Python independente do Airflow, que possa ser importado pela tarefa e testado diretamente.</p></details>
   <details><summary><b>4. Por que o dag_id não deve conter a data da execução?</b></summary><p><b>Resposta:</b> Porque o dag_id identifica o workflow de forma estável. Cada execução e período são representados por DAG Runs e seus intervalos.</p></details>
   <details><summary><b>5. O que precisa ser garantido ao usar um pacote em uma DAG?</b></summary><p><b>Resposta:</b> Que o pacote e suas dependências estejam disponíveis nos componentes que fazem parsing e executam as tarefas, com versões reproduzíveis.</p></details>

   <h3>13. Resumo e referências</h3>
   <ul>
    <li>O diretório de DAGs é uma entrada de descoberta, não o local obrigatório de toda a aplicação.</li>
    <li>O DAG Processor importa arquivos repetidamente; parsing deve ser rápido e sem efeitos colaterais.</li>
    <li>DAGs devem orquestrar; lógica de domínio deve ser modular e testável.</li>
    <li>Pacotes e dependências precisam estar disponíveis de forma consistente nos componentes.</li>
    <li>IDs estáveis e configuração externa facilitam promoção entre ambientes.</li>
   </ul>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/dags.html" target="_blank" rel="noopener">DAGs — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/best-practices.html" target="_blank" rel="noopener">Best Practices — parsing e estrutura de DAGs</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/configurations-ref.html" target="_blank" rel="noopener">Configuração de referência</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/modules_management.html" target="_blank" rel="noopener">Gerenciamento de módulos Python</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/dag-bundles.html" target="_blank" rel="noopener">DAG Bundles</a></li>
   </ul>
  </article>
  <aside class="lesson-aside">
   <div class="aside-card"><b>Roteiro sugerido</b><p>5 min: objetivos e arquitetura do projeto.</p><p>10 min: estrutura de diretórios.</p><p>10 min: parsing e anti-patterns.</p><p>10 min: separação da lógica de domínio.</p><p>10 min: laboratório e testes.</p><p>5 min: revisão.</p></div>
   <div class="aside-card"><b>Artefato principal</b><p>Repositório com DAGs organizadas, pacote Python de domínio e testes unitários.</p></div>
   <div class="aside-card"><b>Critério de conclusão</b><p>Você consegue organizar um projeto, explicar como o Airflow descobre DAGs e manter a lógica de negócio testável fora do arquivo de orquestração.</p></div>
  </aside>
 </div>
</section>


<section class="panel lesson-complement" id="aula07-infografico" aria-labelledby="aula07-revisao-visual-titulo">
 <div class="eyebrow">Revisão visual · Aula 07</div>
 <figure class="lesson-figure" id="aula07-revisao-visual" aria-labelledby="aula07-revisao-visual-titulo">
  <h2 id="aula07-revisao-visual-titulo">Organização e arquitetura de projetos</h2>
  <p>Depois de estudar a aula, use este mapa para revisar os conceitos e relacioná-los ao laboratório.</p>
  <a href="assets/ilustracoes/aula07-arquitetura-projetos.png" target="_blank" rel="noopener" aria-label="Abrir infográfico da aula 07 em tamanho original, em nova aba">
   <img src="assets/ilustracoes/aula07-arquitetura-projetos.png" width="2720" height="1530" loading="lazy" decoding="async" alt="Infográfico de organização de projetos Airflow: DAG como camada fina, pastas dags, src, include e tests, parsing, metadados, IDs estáveis e validação.">
  </a>
  <figcaption>
   <p><a href="assets/ilustracoes/aula07-arquitetura-projetos.png" target="_blank" rel="noopener">Ampliar infográfico (nova aba)</a> · <a href="assets/ilustracoes/aula07-arquitetura-projetos.png" download>Baixar infográfico (.png)</a></p>
   <p><strong>Como ler o resumo:</strong> A estrutura de pastas é uma convenção de projeto. Criar src/ não instala o pacote: disponibilize código e dependências nos componentes que fazem parsing e execução. O DAG Processor grava a representação serializada no Metadata DB, que é consultado pelo Scheduler; não há envio direto da DAG ao Scheduler como o desenho pode sugerir. Compilação e testes unitários devem ser complementados por testes de importação e de execução no ambiente Airflow.</p>
   <details><summary>Descrição textual do infográfico</summary>
    <p>Mantenha definições de DAGs e auxiliares de orquestração em dags/. Separe lógica de domínio reutilizável em pacotes Python, recursos em include/ e verificações em tests/.</p>
    <p>O DAG Processor interpreta os arquivos do bundle e persiste a estrutura serializada no banco de metadados. O Scheduler consulta essa estrutura para agendar tarefas.</p>
    <p>Evite HTTP, consultas a bancos e leitura de arquivos pesados no escopo global. Use identificadores estáveis, configuração externa e gestão de segredos. Valide os pacotes, imports e tarefas antes da publicação.</p>
   </details>
   <p class="small">Para conferir os detalhes: <a href="https://airflow.apache.org/docs/apache-airflow/stable/concepts/overview.html" target="_blank" rel="noopener">Arquitetura do Airflow</a> · <a href="https://airflow.apache.org/docs/apache-airflow/stable/administration-and-deployment/modules_management.html" target="_blank" rel="noopener">Gestão de módulos Python</a>.</p>
  </figcaption>
 </figure>
</section>

<section class="panel lesson-complement" id="aula07-video" aria-labelledby="aula07-video-titulo">
 <div class="eyebrow">Material complementar · Aula 07</div>
 <h2 id="aula07-video-titulo">Vídeo: Estrutura de projetos e DAGs</h2>
 <p>Revise a organização dos arquivos e a definição de DAGs. Compare o vídeo com a estrutura de projeto apresentada na aula.</p>
 <p class="small">Duração aproximada: 7 min 39 s · Vídeo no YouTube</p>
 <iframe class="lesson-video-player" width="560" height="315" src="https://www.youtube-nocookie.com/embed/kpnHIOUES_Y?playsinline=1&amp;autoplay=0" title="Airflow Aula 07 | Estrutura de projetos e DAGs" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
 <p><a class="btn alt" href="https://youtu.be/kpnHIOUES_Y" target="_blank" rel="noopener">Assistir no YouTube</a></p>
 <p class="small">A reprodução exige conexão com a internet. Se o player não carregar, use o link para assistir no YouTube.</p>
</section>


<section class="panel lesson-complement" id="aula07-podcast" aria-labelledby="aula07-podcast-titulo">
 <div class="eyebrow">Material complementar · Aula 07</div>
 <h2 id="aula07-podcast-titulo">Podcast: Como não derrubar seu cluster no Airflow</h2>
 <p>Use o áudio para revisar os conceitos da aula e retome o roteiro escrito para praticar os exemplos.</p>
 <p class="small">Duração aproximada: 21 min 58 s · Áudio em português</p>
 <audio class="lesson-podcast-player" controls preload="none" aria-label="Podcast da aula 07: Como não derrubar seu cluster no Airflow">
  <source src="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula07-como-nao-derrubar-seu-cluster-no-airflow.m4a" type="audio/mp4">
  Seu navegador não oferece reprodução de áudio. Use o link abaixo para baixar o podcast.
 </audio>
 <p><a class="btn alt" href="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula07-como-nao-derrubar-seu-cluster-no-airflow.m4a" download target="_blank" rel="noopener">Baixar podcast da aula 07 (.m4a)</a></p>
 <p class="small">O áudio é carregado da hospedagem e exige conexão. Baixe o podcast para ouvi-lo offline.</p>
</section>
