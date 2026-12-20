<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula06">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 1 • AULA 06</div>
  <h2>Construindo sua primeira DAG no Apache Airflow 3.x</h2>
  <p>Desenvolva um pipeline completo do zero: defina a DAG, crie tarefas com TaskFlow API, conecte dependências, configure parâmetros e retries, execute o workflow e investigue seus resultados.</p>
  <div class="lesson-meta"><span>120 minutos</span><span>Nível: iniciante a intermediário</span><span>Laboratório prático completo</span><span>Airflow 3.4.1</span></div>
 </div>
 <div class="lesson-layout">
  <article class="lesson-content">
   <h3>1. Objetivos de aprendizagem</h3>
   <p>Ao concluir esta aula, você deverá conseguir:</p>
   <ul>
    <li>Criar uma DAG usando a interface pública <code>airflow.sdk</code>.</li>
    <li>Distinguir código executado durante o parsing de código executado dentro de uma Task.</li>
    <li>Construir tarefas com TaskFlow API e conectar dependências por meio de argumentos e resultados.</li>
    <li>Configurar agenda, data inicial, catchup, tags, parâmetros e políticas de retry.</li>
    <li>Entender o papel de XCom e limitar seu uso a dados pequenos e serializáveis.</li>
    <li>Executar, observar, testar e depurar uma DAG localmente.</li>
    <li>Aplicar princípios básicos de idempotência e segurança.</li>
   </ul>

   <h3>2. O pipeline que vamos construir</h3>
   <p>Vamos simular um fluxo de ingestão e preparação de vendas. A ideia é aprender a orquestrar etapas, sem depender de APIs externas ou infraestrutura adicional.</p>
   <div class="callout"><b>Cenário didático</b><p>Uma rotina recebe registros de vendas, valida os campos obrigatórios, calcula indicadores agregados e publica um resumo. Os registros são pequenos e simulados para fins de aprendizado. Em um pipeline real, arquivos e grandes volumes ficariam em GCS, BigQuery ou outro storage/warehouse; o Airflow coordenaria os serviços.</p></div>
   <div class="compare-grid">
    <div class="compare-card"><b>1. extrair_vendas</b><p>Gera/obtém os registros de entrada e retorna uma pequena estrutura de dados para o exercício.</p></div>
    <div class="compare-card"><b>2. validar_vendas</b><p>Confere campos, tipos, valores e quantidade mínima de registros.</p></div>
    <div class="compare-card"><b>3. transformar_vendas</b><p>Calcula total vendido, quantidade e ticket médio.</p></div>
    <div class="compare-card"><b>4. publicar_resumo</b><p>Exibe o resultado final e registra a conclusão do pipeline.</p></div>
   </div>

   <h3>3. Antes de escrever: o que é parsing?</h3>
   <p>O DAG Processor lê os arquivos Python para descobrir as DAGs e construir sua estrutura. Esse processo é chamado de parsing. Ele acontece independentemente da execução de uma DAG Run.</p>
   <p>Durante o parsing, o código deve ser leve, previsível e rápido. Evite executar chamadas de rede, consultas ao banco de negócio, leitura de arquivos pesados ou processamento de dados no escopo global do arquivo.</p>
   <div class="compare-grid">
    <div class="compare-card"><b>Evite no nível global</b><pre><code># Executa a cada parsing
import requests
resposta = requests.get(
    "https://api.exemplo.com/vendas"
)</code></pre><p>Cria dependência de rede e lentidão durante o parsing.</p></div>
    <div class="compare-card"><b>Prefira dentro da task</b><pre><code>from airflow.sdk import task

@task
def extrair():
    import requests
    resposta = requests.get(
        "https://api.exemplo.com/vendas",
        timeout=30,
    )
    resposta.raise_for_status()
    return resposta.json()</code></pre><p>A chamada ocorre quando a tarefa é executada.</p></div>
   </div>
   <p>Imports de bibliotecas leves e definições de funções/classes são esperados no topo do arquivo. O cuidado é não executar operações de negócio nesse momento.</p>

   <h3>4. Criando o arquivo da DAG</h3>
   <p>No projeto da Aula 05, crie o arquivo:</p>
   <pre><code>airflow-academy-lab/
└── dags/
    └── aula06_pipeline_vendas.py</code></pre>
   <p>Vamos começar pelo esqueleto da DAG:</p>
   <pre><code>from datetime import datetime, timedelta

import pendulum
from airflow.sdk import dag, task


@dag(
    dag_id="aula06_pipeline_vendas",
    description="Pipeline didático de preparação de vendas",
    schedule=None,
    start_date=pendulum.datetime(
        2025, 1, 1, tz="UTC"
    ),
    catchup=False,
    tags=["airflow-academy", "modulo-1", "vendas"],
)
def pipeline_vendas():
    pass


pipeline_vendas()</code></pre>
   <p>Observe alguns elementos:</p>
   <ul>
    <li><code>dag_id</code>: identificador único da DAG no ambiente.</li>
    <li><code>schedule=None</code>: a DAG não é agendada por calendário; será disparada manualmente ou externamente.</li>
    <li><code>start_date</code>: referência temporal para o agendamento. Preferimos uma data com timezone explícito.</li>
    <li><code>catchup=False</code>: evita criar automaticamente execuções para todos os intervalos históricos elegíveis.</li>
    <li><code>tags</code>: ajudam a organizar e localizar DAGs na interface.</li>
   </ul>
   <p>A chamada final <code>pipeline_vendas()</code> instancia a definição da DAG durante o parsing. Sem ela, a função decorada não produziria a DAG que queremos registrar.</p>

   <h3>5. Criando tarefas com TaskFlow API</h3>
   <p>TaskFlow permite declarar tarefas com o decorator <code>@task</code>. Ao chamar uma função decorada durante a construção da DAG, não estamos executando imediatamente o corpo Python: estamos criando uma representação da tarefa e de seu resultado futuro.</p>
   <pre><code>@task
def extrair_vendas():
    registros = [
        {"id": 1, "produto": "Notebook", "quantidade": 1, "preco": 3500.00},
        {"id": 2, "produto": "Mouse", "quantidade": 2, "preco": 120.00},
        {"id": 3, "produto": "Teclado", "quantidade": 1, "preco": 280.00},
    ]
    print(f"Registros obtidos: {len(registros)}")
    return registros</code></pre>
   <p>O retorno da tarefa é disponibilizado às tarefas seguintes por XCom. O Airflow cuida da dependência quando esse resultado é passado como argumento para outra tarefa.</p>

   <h3>6. Validando os dados de entrada</h3>
   <p>A próxima tarefa recebe o retorno de extração e valida a estrutura. A validação deve falhar explicitamente quando os dados não atendem ao contrato esperado.</p>
   <pre><code>@task
def validar_vendas(registros):
    if not registros:
        raise ValueError("Nenhum registro recebido")

    campos_obrigatorios = {
        "id", "produto", "quantidade", "preco"
    }

    for registro in registros:
        faltantes = campos_obrigatorios - registro.keys()
        if faltantes:
            raise ValueError(
                f"Registro {registro.get('id')} sem campos: {faltantes}"
            )

        if registro["quantidade"] <= 0:
            raise ValueError("Quantidade deve ser positiva")

        if registro["preco"] < 0:
            raise ValueError("Preço não pode ser negativo")

    print(f"Validação concluída: {len(registros)} registros")
    return registros</code></pre>
   <p>Retornar o conjunto validado permite que a próxima tarefa dependa explicitamente desta etapa. Em sistemas reais, valide também schema, duplicidade, regras de negócio e qualidade de dados conforme o domínio.</p>

   <h3>7. Transformando os registros</h3>
   <p>Agora vamos calcular métricas agregadas. Para manter o exercício simples, o resultado é pequeno e pode ser transportado por XCom.</p>
   <pre><code>@task
def transformar_vendas(registros):
    quantidade_registros = len(registros)
    unidades = sum(r["quantidade"] for r in registros)
    faturamento = sum(
        r["quantidade"] * r["preco"]
        for r in registros
    )

    resumo = {
        "quantidade_registros": quantidade_registros,
        "unidades_vendidas": unidades,
        "faturamento": round(faturamento, 2),
        "ticket_medio_por_registro": round(
            faturamento / quantidade_registros, 2
        ),
    }

    print(f"Resumo calculado: {resumo}")
    return resumo</code></pre>
   <p>Com os dados simulados, o faturamento esperado é R$ 4.020,00, com 4 unidades vendidas e 3 registros. O ticket médio por registro é R$ 1.340,00.</p>

   <h3>8. Publicando o resumo e conectando o fluxo</h3>
   <p>Uma última tarefa recebe o resumo e conclui o pipeline. Em um sistema real, esta etapa poderia gravar em BigQuery, publicar um evento ou atualizar um catálogo. Aqui, vamos apenas registrar o resultado.</p>
   <pre><code>@task
def publicar_resumo(resumo):
    print("=== PIPELINE FINALIZADO ===")
    print(f"Registros: {resumo['quantidade_registros']}")
    print(f"Unidades: {resumo['unidades_vendidas']}")
    print(f"Faturamento: R$ {resumo['faturamento']:.2f}")
    print(
        "Ticket médio: "
        f"R$ {resumo['ticket_medio_por_registro']:.2f}"
    )</code></pre>
   <p>Dentro da função da DAG, conectamos as tarefas:</p>
   <pre><code>@dag(
    dag_id="aula06_pipeline_vendas",
    description="Pipeline didático de preparação de vendas",
    schedule=None,
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
    tags=["airflow-academy", "modulo-1", "vendas"],
)
def pipeline_vendas():
    dados = extrair_vendas()
    dados_validados = validar_vendas(dados)
    resumo = transformar_vendas(dados_validados)
    publicar_resumo(resumo)


pipeline_vendas()</code></pre>
   <p>A ligação por argumentos cria as dependências: validar depende de extrair; transformar depende de validar; publicar depende de transformar. Assim, o Airflow constrói o grafo sem precisarmos escrever setas manualmente.</p>

   <h3>9. Código completo da DAG</h3>
   <p>Este é o conteúdo completo que deve ficar no arquivo <code>dags/aula06_pipeline_vendas.py</code>:</p>
   <pre><code>from datetime import timedelta

import pendulum
from airflow.sdk import dag, task


@dag(
    dag_id="aula06_pipeline_vendas",
    description="Pipeline didático de preparação de vendas",
    schedule=None,
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
    tags=["airflow-academy", "modulo-1", "vendas"],
)
def pipeline_vendas():

    @task(
        retries=2,
        retry_delay=timedelta(seconds=30),
    )
    def extrair_vendas():
        registros = [
            {"id": 1, "produto": "Notebook", "quantidade": 1, "preco": 3500.00},
            {"id": 2, "produto": "Mouse", "quantidade": 2, "preco": 120.00},
            {"id": 3, "produto": "Teclado", "quantidade": 1, "preco": 280.00},
        ]
        print(f"Registros obtidos: {len(registros)}")
        return registros

    @task
    def validar_vendas(registros):
        if not registros:
            raise ValueError("Nenhum registro recebido")

        campos = {"id", "produto", "quantidade", "preco"}

        for registro in registros:
            faltantes = campos - registro.keys()
            if faltantes:
                raise ValueError(
                    f"Registro {registro.get('id')} sem campos: {faltantes}"
                )
            if registro["quantidade"] <= 0:
                raise ValueError("Quantidade deve ser positiva")
            if registro["preco"] < 0:
                raise ValueError("Preço não pode ser negativo")

        print(f"Validação concluída: {len(registros)} registros")
        return registros

    @task
    def transformar_vendas(registros):
        quantidade_registros = len(registros)
        unidades = sum(r["quantidade"] for r in registros)
        faturamento = sum(
            r["quantidade"] * r["preco"]
            for r in registros
        )

        return {
            "quantidade_registros": quantidade_registros,
            "unidades_vendidas": unidades,
            "faturamento": round(faturamento, 2),
            "ticket_medio_por_registro": round(
                faturamento / quantidade_registros, 2
            ),
        }

    @task
    def publicar_resumo(resumo):
        print("=== PIPELINE FINALIZADO ===")
        print(f"Registros: {resumo['quantidade_registros']}")
        print(f"Unidades: {resumo['unidades_vendidas']}")
        print(f"Faturamento: R$ {resumo['faturamento']:.2f}")
        print(
            "Ticket médio: "
            f"R$ {resumo['ticket_medio_por_registro']:.2f}"
        )

    dados = extrair_vendas()
    dados_validados = validar_vendas(dados)
    resumo = transformar_vendas(dados_validados)
    publicar_resumo(resumo)


pipeline_vendas()</code></pre>

   <h3>10. Configurando retries, timeout e parâmetros</h3>
   <p>O Airflow permite configurar políticas no nível da DAG e sobrescrevê-las no nível da tarefa. Retries devem ser usados para falhas transitórias, como indisponibilidade momentânea de um serviço. Eles não corrigem erros determinísticos de lógica ou dados inválidos.</p>
   <pre><code>from datetime import timedelta

@task(
    retries=3,
    retry_delay=timedelta(minutes=2),
    execution_timeout=timedelta(minutes=10),
)
def consultar_servico():
    ...</code></pre>
   <p>Conceitos:</p>
   <ul>
    <li><code>retries</code>: quantidade de tentativas adicionais após falha.</li>
    <li><code>retry_delay</code>: intervalo entre tentativas.</li>
    <li><code>execution_timeout</code>: tempo máximo permitido para a execução da tarefa.</li>
   </ul>
   <p>Para parametrizar execuções manuais, a DAG pode declarar parâmetros com validação:</p>
   <pre><code>from airflow.sdk import dag, task, Param

@dag(
    dag_id="pipeline_com_parametros",
    schedule=None,
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
    params={
        "ambiente": Param(
            "dev",
            type="string",
            enum=["dev", "hml", "prod"],
        ),
        "limite_registros": Param(
            100,
            type="integer",
            minimum=1,
            maximum=10000,
        ),
    },
)
def pipeline_com_parametros():

    @task
    def exibir_configuracao(params=None):
        print(f"Ambiente: {params['ambiente']}")
        print(f"Limite: {params['limite_registros']}")

    exibir_configuracao()


pipeline_com_parametros()</code></pre>
   <p>Parâmetros não devem ser confundidos com segredos. Senhas, tokens e chaves devem ficar em Connections, Secrets Backend ou mecanismos seguros da plataforma, nunca em parâmetros, código-fonte ou valores padrão versionados.</p>

   <h3>11. Entendendo XCom e limites de payload</h3>
   <p>TaskFlow passa os retornos das tarefas por XCom, mecanismo de comunicação entre tarefas. É adequado para pequenos metadados, contagens, identificadores, caminhos de arquivos e resumos.</p>
   <div class="callout warning"><b>Não transporte grandes volumes com XCom</b><p>Não retorne DataFrames grandes, arquivos binários ou milhões de registros. Grave o resultado em um storage ou warehouse e retorne apenas uma referência, como <code>gs://bucket/caminho/arquivo.parquet</code> ou o identificador de uma tabela no BigQuery.</p></div>
   <p>Exemplo de padrão adequado:</p>
   <pre><code>@task
def extrair():
    caminho = "gs://meu-bucket/raw/vendas/data.parquet"
    # A extração grava o arquivo no GCS.
    return {"uri": caminho, "linhas": 125000}

@task
def transformar(referencia):
    uri = referencia["uri"]
    # O processamento lê o arquivo diretamente do GCS.
    print(f"Processando {uri}")</code></pre>
   <p>O Airflow coordena o trabalho; o GCS guarda o arquivo; um serviço de processamento apropriado trata os dados pesados.</p>

   <h3>12. Executando e observando a DAG</h3>
   <p>Com o ambiente da Aula 05 ativo, coloque o arquivo na pasta <code>dags/</code>. O DAG Processor fará o parsing. Aguarde a DAG aparecer na interface.</p>
   <p>Também é possível verificar pelo terminal:</p>
   <pre><code># Ver DAGs registradas
docker compose exec airflow-scheduler \
  airflow dags list

# Verificar a estrutura da DAG
docker compose exec airflow-scheduler \
  airflow dags show aula06_pipeline_vendas

# Testar uma execução local da DAG
docker compose exec airflow-scheduler \
  airflow dags test aula06_pipeline_vendas 2025-01-01</code></pre>
   <p>O comando <code>airflow dags test</code> é útil para testar o fluxo sem depender de um agendamento recorrente. Para observar o comportamento operacional normal, dispare também uma execução pela interface do API Server.</p>
   <p>Na interface web:</p>
   <ol>
    <li>Abra a DAG <code>aula06_pipeline_vendas</code>.</li>
    <li>Confira o grafo e as quatro tarefas.</li>
    <li>Dispare uma execução manual.</li>
    <li>Observe a progressão dos estados no Grid/Graph.</li>
    <li>Abra os logs de cada tarefa e confira os valores.</li>
    <li>Abra os detalhes de XCom para entender os valores pequenos transmitidos.</li>
   </ol>

   <h3>13. Testando falhas e entendendo retries</h3>
   <p>Para observar retry, introduza temporariamente uma falha controlada em uma tarefa, por exemplo:</p>
   <pre><code>@task(retries=2, retry_delay=timedelta(seconds=10))
def tarefa_com_falha_controlada():
    raise RuntimeError("Falha proposital para o laboratório")</code></pre>
   <p>Execute a DAG e observe o estado <code>up_for_retry</code>, o intervalo de espera e as novas tentativas. Depois remova a falha proposital. Não deixe esse código de teste no pipeline final.</p>
   <p>Distinga os tipos de falha:</p>
   <ul>
    <li><b>Erro determinístico:</b> campo obrigatório ausente, divisão por zero ou regra inválida. Corrija a lógica/dado.</li>
    <li><b>Erro transitório:</b> timeout de rede ou indisponibilidade temporária. Retry pode ser apropriado.</li>
    <li><b>Erro de infraestrutura:</b> worker, broker ou API indisponível. Investigue os componentes e a capacidade do ambiente.</li>
   </ul>

   <h3>14. Boas práticas para DAGs confiáveis</h3>
   <ul>
    <li><b>Idempotência:</b> uma repetição deve produzir o mesmo resultado lógico, sem duplicar dados ou efeitos colaterais.</li>
    <li><b>Particionamento:</b> use o intervalo de dados da execução para identificar o período processado, em vez de depender apenas do relógio atual.</li>
    <li><b>Pequenas tarefas:</b> cada tarefa deve representar uma unidade de trabalho observável e recuperável.</li>
    <li><b>Sem dados grandes em XCom:</b> compartilhe referências, não arquivos ou DataFrames pesados.</li>
    <li><b>Sem segredos no código:</b> utilize Connections e Secrets Backend.</li>
    <li><b>Imports leves:</b> evite rede e operações pesadas durante o parsing.</li>
    <li><b>Timeouts e retries realistas:</b> ajuste ao comportamento do serviço externo.</li>
    <li><b>Observabilidade:</b> logs claros, métricas e mensagens que permitam investigar a execução.</li>
   </ul>
   <p>Uma tarefa deve se comportar como uma transação: se for executada novamente, não deve deixar o sistema em um estado inconsistente. Para cargas de dados, prefira escrita em partição, staging + merge, sobrescrita controlada ou operações com chave idempotente.</p>

   <h3>15. Desafio prático</h3>
   <p>Amplie o pipeline de vendas com os requisitos abaixo:</p>
   <ol>
    <li>Adicionar um campo <code>categoria</code> aos registros.</li>
    <li>Validar que a categoria não está vazia.</li>
    <li>Calcular faturamento por categoria.</li>
    <li>Adicionar uma tarefa que verifica se o faturamento total é maior que zero.</li>
    <li>Configurar retries somente na tarefa que simula uma chamada externa.</li>
    <li>Retornar pelo XCom apenas o resumo e a referência do artefato final.</li>
   </ol>
   <p><b>Critério de sucesso:</b> a DAG deve ter um grafo claro, executar sem erro, produzir métricas corretas e continuar segura para reexecução.</p>

   <h3>16. Avaliação rápida</h3>
   <details><summary><b>1. O que acontece quando chamamos uma função decorada com <code>@task</code> dentro da função da DAG?</b></summary><p><b>Resposta:</b> Durante a construção do grafo, a chamada cria uma representação da tarefa e um XComArg para o resultado futuro. O corpo da função será executado quando a Task Instance for executada.</p></details>
   <details><summary><b>2. Por que não devemos chamar uma API externa no escopo global do arquivo da DAG?</b></summary><p><b>Resposta:</b> Porque o arquivo é processado repetidamente pelo DAG Processor. Chamadas externas no parsing aumentam latência, criam dependências e podem causar falhas na descoberta das DAGs.</p></details>
   <details><summary><b>3. Para que serve XCom?</b></summary><p><b>Resposta:</b> Para compartilhar pequenos valores serializáveis entre tarefas, como contagens, parâmetros, identificadores e caminhos de arquivos.</p></details>
   <details><summary><b>4. Quando retries são úteis?</b></summary><p><b>Resposta:</b> Para falhas transitórias que podem desaparecer em uma nova tentativa. Erros determinísticos precisam de correção, e não de repetição indiscriminada.</p></details>
   <details><summary><b>5. Como evitar duplicidade ao reexecutar uma carga?</b></summary><p><b>Resposta:</b> Projetando tarefas idempotentes, com partições e chaves estáveis, operações de merge/upsert ou escrita controlada, de forma que repetir a execução não duplique efeitos.</p></details>

   <h3>17. Resumo e referências</h3>
   <ul>
    <li>Uma DAG descreve o workflow; TaskFlow facilita declarar tarefas Python e suas dependências.</li>
    <li>O parsing deve ser leve; o processamento acontece dentro das tarefas.</li>
    <li>Argumentos e retornos TaskFlow criam dependências e utilizam XCom.</li>
    <li>Retries ajudam com falhas transitórias, mas precisam ser configurados com critério.</li>
    <li>Idempotência, logs e limites de payload tornam os pipelines mais confiáveis.</li>
    <li>Airflow coordena o pipeline; serviços de dados armazenam e processam grandes volumes.</li>
   </ul>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/taskflow.html" target="_blank" rel="noopener">TaskFlow API — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/dags.html" target="_blank" rel="noopener">DAGs — conceitos centrais</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/params.html" target="_blank" rel="noopener">Params — parâmetros de DAG e tarefas</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/xcoms.html" target="_blank" rel="noopener">XComs — comunicação entre tarefas</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/best-practices.html" target="_blank" rel="noopener">Best Practices — boas práticas</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/cli-and-env-variables-ref.html" target="_blank" rel="noopener">CLI Reference — comandos Airflow</a></li>
   </ul>
  </article>
  <aside class="lesson-aside">
   <div class="aside-card"><b>Roteiro sugerido</b><p>10 min: cenário e parsing.</p><p>20 min: esqueleto e TaskFlow.</p><p>25 min: validação e transformação.</p><p>15 min: DAG completa e dependências.</p><p>15 min: retries, parâmetros e XCom.</p><p>20 min: execução e troubleshooting.</p><p>15 min: desafio e avaliação.</p></div>
   <div class="aside-card"><b>Artefato principal</b><p><code>aula06_pipeline_vendas.py</code>, executado no ambiente Docker Compose da Aula 05.</p></div>
   <div class="aside-card"><b>Critério de conclusão</b><p>Você consegue criar uma DAG de ponta a ponta, executá-la, interpretar seus logs e explicar por que suas tarefas são idempotentes e não transportam grandes volumes por XCom.</p></div>
  </aside>
 </div>
</section>


<section class="panel lesson-complement" id="aula06-infografico" aria-labelledby="aula06-revisao-visual-titulo">
 <div class="eyebrow">Revisão visual · Aula 06</div>
 <figure class="lesson-figure" id="aula06-revisao-visual" aria-labelledby="aula06-revisao-visual-titulo">
  <h2 id="aula06-revisao-visual-titulo">Sua primeira DAG e boas práticas</h2>
  <p>Depois de estudar a aula, use este mapa para revisar os conceitos e relacioná-los ao laboratório.</p>
  <a href="assets/ilustracoes/aula06-primeira-dag-resiliente.png" target="_blank" rel="noopener" aria-label="Abrir infográfico da aula 06 em tamanho original, em nova aba">
   <img src="assets/ilustracoes/aula06-primeira-dag-resiliente.png" width="2720" height="1530" loading="lazy" decoding="async" alt="Infográfico da primeira DAG: airflow.sdk, parsing leve, retries, pequenos XComs e pipeline extrair_vendas, validar_vendas, transformar_vendas e publicar_resumo.">
  </a>
  <figcaption>
   <p><a href="assets/ilustracoes/aula06-primeira-dag-resiliente.png" target="_blank" rel="noopener">Ampliar infográfico (nova aba)</a> · <a href="assets/ilustracoes/aula06-primeira-dag-resiliente.png" download>Baixar infográfico (.png)</a></p>
   <p><strong>Como ler o resumo:</strong> Exibir um resumo nos logs não garante idempotência. Ela depende de as leituras, gravações e demais efeitos produzirem resultados consistentes nas reexecuções, sem duplicações indevidas. A lista de vendas do exemplo é pequena e didática; para dados volumosos, armazene os registros externamente e passe apenas referências entre tarefas.</p>
   <details><summary>Descrição textual do infográfico</summary>
    <p>Use dag e task da interface pública airflow.sdk. Mantenha o escopo global leve e execute chamadas externas e processamento dentro das tarefas.</p>
    <p>O exemplo percorre quatro tarefas: extrair vendas, validar os campos, calcular faturamento, quantidade de itens e ticket médio, depois publicar um resumo.</p>
    <p>Configure tentativas e limites adequados. Use XCom para pequenos valores serializáveis, como métricas e referências; a recuperação de falhas exige também planejar os efeitos de cada tarefa.</p>
   </details>
   <p class="small">Para conferir os detalhes: <a href="https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html" target="_blank" rel="noopener">Boas práticas de tarefas</a> · <a href="https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/xcoms.html" target="_blank" rel="noopener">XComs</a>.</p>
  </figcaption>
 </figure>
</section>

<section class="panel lesson-complement" id="aula06-video" aria-labelledby="aula06-video-titulo">
 <div class="eyebrow">Material complementar · Aula 06</div>
 <h2 id="aula06-video-titulo">Vídeo: Sua primeira DAG no Apache Airflow 3</h2>
 <p>Relacione a definição das tarefas e das dependências ao fluxo de execução da sua primeira DAG.</p>
 <p class="small">Duração aproximada: 5 min 45 s · Vídeo no YouTube</p>
 <iframe class="lesson-video-player" width="560" height="315" src="https://www.youtube-nocookie.com/embed/Fxm20F1qx6Q?playsinline=1&amp;autoplay=0" title="Airflow Aula 06 | Sua primeira DAG no Apache Airflow 3" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
 <p><a class="btn alt" href="https://youtu.be/Fxm20F1qx6Q" target="_blank" rel="noopener">Assistir no YouTube</a></p>
 <p class="small">A reprodução exige conexão com a internet. Se o player não carregar, use o link para assistir no YouTube.</p>
</section>


<section class="panel lesson-complement" id="aula06-podcast" aria-labelledby="aula06-podcast-titulo">
 <div class="eyebrow">Material complementar · Aula 06</div>
 <h2 id="aula06-podcast-titulo">Podcast: Como criar DAGs resilientes no Airflow 3</h2>
 <p>Use o áudio para revisar os conceitos da aula e retome o roteiro escrito para praticar os exemplos.</p>
 <p class="small">Duração aproximada: 14 min 44 s · Áudio em português</p>
 <audio class="lesson-podcast-player" controls preload="none" aria-label="Podcast da aula 06: Como criar DAGs resilientes no Airflow 3">
  <source src="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula06-como-criar-dags-resilientes-no-airflow-3.m4a" type="audio/mp4">
  Seu navegador não oferece reprodução de áudio. Use o link abaixo para baixar o podcast.
 </audio>
 <p><a class="btn alt" href="https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula06-como-criar-dags-resilientes-no-airflow-3.m4a" download target="_blank" rel="noopener">Baixar podcast da aula 06 (.m4a)</a></p>
 <p class="small">O áudio é carregado da hospedagem e exige conexão. Baixe o podcast para ouvi-lo offline.</p>
</section>
