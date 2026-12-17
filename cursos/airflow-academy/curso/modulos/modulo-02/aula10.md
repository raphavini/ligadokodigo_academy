<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula10">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 2 • AULA 10</div>
  <h2>Operators tradicionais e composição</h2>
  <p>Entenda o modelo de Operators no Airflow 3.x, escolha a abstração adequada para cada etapa e combine tarefas tradicionais com TaskFlow sem misturar orquestração, lógica de negócio e execução de comandos externos.</p>
  <div class="lesson-meta"><span>50 minutos</span><span>Nível: intermediário</span><span>Teoria + laboratório</span><span>Airflow 3.4.1</span></div>
 </div>
 <div class="lesson-layout">
  <article class="lesson-content">
   <h3>1. Objetivos de aprendizagem</h3>
   <ul>
    <li>Explicar o papel de um Operator e a diferença entre classe, instância e Task Instance.</li>
    <li>Usar PythonOperator, BashOperator e EmptyOperator com os imports do provider Standard no Airflow 3.x.</li>
    <li>Escolher entre TaskFlow e Operators tradicionais com base no tipo de integração e no contrato da tarefa.</li>
    <li>Combinar tarefas decoradas com Operators por meio de dependências explícitas.</li>
    <li>Reconhecer quando usar Hooks e Providers em vez de implementar chamadas de infraestrutura diretamente.</li>
    <li>Evitar comandos shell inseguros, efeitos colaterais no parsing e acoplamento excessivo.</li>
   </ul>

   <h3>2. O que é um Operator?</h3>
   <p>Um Operator é uma abstração reutilizável que descreve o trabalho de uma tarefa. Ao instanciar um Operator dentro de uma DAG, você declara uma task. Quando uma execução da DAG acontece, o Airflow cria uma Task Instance para aquela task e para aquele DAG Run. A instância de Operator descreve <em>o que</em> executar; o executor e os componentes do Airflow coordenam <em>quando e onde</em> executar.</p>
   <table><thead><tr><th>Elemento</th><th>Significado</th><th>Exemplo</th></tr></thead><tbody>
    <tr><td>Classe</td><td>Define o comportamento reutilizável.</td><td><code>BashOperator</code></td></tr>
    <tr><td>Instância / task</td><td>Configuração concreta dentro da DAG.</td><td><code>extract = BashOperator(...)</code></td></tr>
    <tr><td>Task Instance</td><td>Execução daquela task em um DAG Run específico.</td><td>Task <code>extract</code> na execução de 2026-12-01.</td></tr>
   </tbody></table>
   <div class="keybox"><b>Importante</b><p>Operator não é sinônimo de executor. O Operator define a unidade de trabalho; o executor é responsável por executar as tarefas conforme a configuração de infraestrutura do ambiente.</p></div>

   <h3>3. Providers e imports no Airflow 3.x</h3>
   <p>O Airflow mantém a instalação principal separada de integrações específicas. Operators e Hooks de serviços externos normalmente são distribuídos em pacotes de Providers. No Airflow 3.x, os Operators comuns de Python, Bash e Empty fazem parte do <code>apache-airflow-providers-standard</code>. Fixe e teste as versões do Airflow e dos Providers como um conjunto compatível; não presuma que instalar o core instala todas as integrações.</p>
   <pre class="codebox"><code># Airflow 3.4.1 — imports do provider Standard
from airflow.providers.standard.operators.python import PythonOperator
from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.standard.operators.empty import EmptyOperator

# TaskFlow SDK para DAGs e tasks decoradas
from airflow.sdk import dag, task</code></pre>
   <p>Em exemplos de Airflow 2.x, é comum encontrar imports em <code>airflow.operators...</code>. Para novos exemplos de autoria no Airflow 3.x, prefira os caminhos atuais dos Providers e o SDK de autoria. Em projetos que suportam mais de uma versão, documente a matriz de compatibilidade e mantenha testes específicos por versão.</p>

   <h3>4. PythonOperator: integrar uma função Python existente</h3>
   <p>Use PythonOperator quando a unidade de trabalho já existe como uma função Python e você precisa conectá-la ao ciclo de vida de uma task tradicional. A função deve ser importável pelo ambiente de execução e não deve depender de estado global mutável. Argumentos simples podem ser passados por <code>op_args</code> e <code>op_kwargs</code>; campos templated são renderizados antes da chamada.</p>
   <pre class="codebox"><code>from airflow.providers.standard.operators.python import PythonOperator
from airflow.sdk import dag
import pendulum

def validar_lote(dataset: str, modo: str) -&gt; None:
    # Implemente aqui validações leves e determinísticas.
    print(f"Validando {dataset} no modo {modo}")

@dag(
    dag_id="academy_python_operator",
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
)
def pipeline():
    validar = PythonOperator(
        task_id="validar_lote",
        python_callable=validar_lote,
        op_kwargs={
            "dataset": "vendas",
            "modo": "incremental",
        },
    )

pipeline()</code></pre>
   <p>Não coloque consultas pesadas, leitura de milhões de linhas ou transformações grandes dentro de uma função só porque ela pode ser chamada pelo PythonOperator. A tarefa deve coordenar ou disparar o processamento no sistema apropriado, por exemplo BigQuery ou Dataproc.</p>

   <h3>5. BashOperator: executar um comando externo</h3>
   <p>BashOperator é útil para ferramentas de linha de comando, scripts shell já existentes e utilitários do ambiente. O campo <code>bash_command</code> aceita template. O comando é executado no ambiente da task — não necessariamente na máquina onde o Scheduler está rodando.</p>
   <pre class="codebox"><code>from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import dag
import pendulum

@dag(
    dag_id="academy_bash_operator",
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
)
def pipeline():
    verificar_ambiente = BashOperator(
        task_id="verificar_ambiente",
        bash_command="echo 'Executando validação do ambiente'",
    )

pipeline()</code></pre>
   <div class="callout"><b>Segurança em comandos shell</b><p>Não concatene diretamente valores não confiáveis de Params, dados de usuários ou respostas de APIs em uma string de shell. Isso pode abrir espaço para command injection. Prefira argumentos controlados, validação por allowlist e scripts versionados. Se precisar passar valores dinâmicos, avalie cuidadosamente quoting, variáveis de ambiente e a forma como o shell interpreta o comando. Não use credenciais em texto literal nem imprima segredos nos logs.</p></div>

   <h3>6. EmptyOperator: estrutura e pontos de junção</h3>
   <p>EmptyOperator representa uma task sem trabalho operacional próprio. É útil para marcar início/fim lógico, criar pontos de junção e tornar o grafo mais legível. Não é uma forma de “pular” uma task com processamento; para decisões condicionais, use branching e configure corretamente a regra de trigger das tarefas posteriores.</p>
   <pre class="codebox"><code>from airflow.providers.standard.operators.empty import EmptyOperator

inicio = EmptyOperator(task_id="inicio")
fim = EmptyOperator(task_id="fim")

inicio &gt;&gt; [extrair, validar] &gt;&gt; fim</code></pre>
   <p>O trecho acima ilustra apenas a composição de dependências: <code>extrair</code> e <code>validar</code> devem ser tasks previamente declaradas no escopo da DAG.</p>

   <h3>7. TaskFlow ou Operator tradicional?</h3>
   <table><thead><tr><th>Critério</th><th>TaskFlow (<code>@task</code>)</th><th>Operator tradicional</th></tr></thead><tbody>
    <tr><td>Função Python própria</td><td>Excelente opção para funções Python coesas.</td><td>PythonOperator é útil para integrar funções existentes ou padrões legados.</td></tr>
    <tr><td>Integração com serviço</td><td>Pode chamar bibliotecas, Hooks ou APIs dentro da task.</td><td>Provider Operator costuma encapsular uma operação específica do serviço.</td></tr>
    <tr><td>Comando de sistema</td><td>Geralmente não é a abstração mais clara.</td><td>BashOperator ou Operator especializado.</td></tr>
    <tr><td>Task sem processamento</td><td>Não é necessário criar função vazia.</td><td>EmptyOperator comunica bem um ponto estrutural.</td></tr>
    <tr><td>Passagem de valores</td><td>Argumentos/retornos criam dependências e usam XCom quando aplicável.</td><td>Use campos templated, XCom ou integração explícita conforme o contrato.</td></tr>
   </tbody></table>
   <p>Não existe obrigação de escolher uma única abordagem para toda a DAG. Uma DAG pode combinar TaskFlow e Operators tradicionais, desde que cada task tenha uma responsabilidade clara e as dependências estejam explícitas.</p>

   <h3>8. Composição: TaskFlow com Operators</h3>
   <p>Um retorno de uma task TaskFlow pode ser passado a um campo templated de um Operator. O valor é representado por um <code>XComArg</code> durante a construção da DAG; a dependência é registrada e o valor é resolvido em runtime. O Operator precisa oferecer um campo apropriado para template.</p>
   <pre class="codebox"><code>import pendulum
from airflow.sdk import dag, task
from airflow.providers.standard.operators.bash import BashOperator

@dag(
    dag_id="academy_taskflow_com_operator",
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
)
def pipeline():
    @task
    def definir_nome_arquivo() -&gt; str:
        return "vendas_2026_12_16.csv"

    arquivo = definir_nome_arquivo()

    # bash_command é um campo templated do BashOperator.
    conferir = BashOperator(
        task_id="conferir_arquivo",
        bash_command="test -f '{{ params.base_dir }}/{{ ti.xcom_pull(task_ids='definir_nome_arquivo') }}'",
        params={"base_dir": "/opt/airflow/data"},
    )

    # Dependência explícita para deixar o grafo e o contrato claros.
    arquivo &gt;&gt; conferir

pipeline()</code></pre>
   <p>O exemplo demonstra a ligação entre os dois estilos, mas em um projeto real evite interpolar nomes de arquivo sem validação. Para cenários mais robustos, prefira transmitir um identificador validado e usar um script Python que faça a validação de caminho e existência. A dependência explícita <code>arquivo &gt;&gt; conferir</code> deixa claro que a task decorada deve terminar antes do Operator.</p>

   <h3>9. Hooks, Providers e separação de responsabilidades</h3>
   <ul>
    <li><b>Operator:</b> representa uma unidade de trabalho orquestrada pelo Airflow.</li>
    <li><b>Hook:</b> encapsula a conexão e a interação com um sistema externo, normalmente usando uma Connection.</li>
    <li><b>Provider:</b> pacote que reúne integrações, incluindo Operators, Hooks, sensores e outros componentes para um serviço ou ecossistema.</li>
   </ul>
   <p>Para BigQuery, por exemplo, um Operator do provider Google pode submeter um job e aguardar sua conclusão. Um Hook pode ser usado dentro de uma task Python quando a lógica precisa de uma interação mais customizada. Em ambos os casos, a credencial deve vir de Connection, identidade gerenciada ou mecanismo de secrets — nunca de uma chave embutida no código.</p>
   <div class="keybox"><b>Princípio de arquitetura</b><p>Airflow coordena o trabalho. Para grandes volumes, deixe a transferência e o processamento com GCS, BigQuery, Dataproc ou outro serviço especializado. XCom deve carregar pequenos metadados, como URI, nome de tabela, partição, contagem ou identificador de lote.</p></div>

   <h3>10. Erros comuns e como evitá-los</h3>
   <table><thead><tr><th>Problema</th><th>Consequência</th><th>Boa prática</th></tr></thead><tbody>
    <tr><td>Importar Providers não instalados</td><td>DAG não importa ou task falha no ambiente.</td><td>Fixar dependências e validar imports no mesmo ambiente de execução.</td></tr>
    <tr><td>Executar chamadas externas durante o parsing</td><td>Parsing lento, indisponibilidade e carga no Scheduler/DAG Processor.</td><td>Fazer chamadas dentro de tasks, em runtime.</td></tr>
    <tr><td>Colocar lógica de negócio extensa no DAG file</td><td>Acoplamento, dificuldade de teste e reuso.</td><td>Extrair funções para módulos Python e manter a DAG declarativa.</td></tr>
    <tr><td>Montar shell com entrada não confiável</td><td>Risco de command injection.</td><td>Validar allowlists e evitar concatenação de strings.</td></tr>
    <tr><td>Usar XCom para arquivos ou DataFrames grandes</td><td>Metadata DB sobrecarregado e serialização custosa.</td><td>Armazenar payload em GCS/BigQuery e transmitir apenas referências.</td></tr>
    <tr><td>Usar Operator para processamento pesado local</td><td>Worker consome recursos e escala mal.</td><td>Disparar job remoto e monitorar seu estado.</td></tr>
   </tbody></table>

   <h3>11. Laboratório prático — pipeline híbrido</h3>
   <p><b>Cenário:</b> uma rotina de ingestão precisa validar uma configuração, executar uma verificação simples no ambiente e então acionar uma etapa de processamento. O objetivo é compor diferentes abstrações sem colocar processamento pesado no worker.</p>
   <ol>
    <li>Crie um arquivo <code>dags/academy_operators_lab.py</code>.</li>
    <li>Defina uma task TaskFlow que retorne um pequeno dicionário de metadados (por exemplo, nome do dataset e modo de carga).</li>
    <li>Crie um PythonOperator para executar uma função de validação legada com argumentos explícitos.</li>
    <li>Crie um BashOperator para executar uma verificação inofensiva e estática do ambiente. Não passe entradas livres para o shell.</li>
    <li>Use EmptyOperator como início e conclusão lógica do fluxo.</li>
    <li>Organize as dependências para que a validação aconteça antes da etapa de verificação e do fechamento.</li>
    <li>Em uma extensão GCP, substitua a etapa local por um Operator do provider Google para submeter um job BigQuery ou Dataproc; transmita apenas metadados e referências.</li>
   </ol>
   <pre class="codebox"><code>import pendulum
from airflow.sdk import dag, task
from airflow.providers.standard.operators.python import PythonOperator
from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.standard.operators.empty import EmptyOperator

def validar_configuracao(modo: str) -&gt; None:
    if modo not in {"incremental", "full"}:
        raise ValueError("Modo de carga inválido")

@dag(
    dag_id="academy_operators_lab",
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
)
def pipeline():
    inicio = EmptyOperator(task_id="inicio")

    @task(multiple_outputs=True)
    def obter_configuracao() -&gt; dict:
        return {"dataset": "vendas", "modo": "incremental"}

    config = obter_configuracao()
    validar = PythonOperator(
        task_id="validar_configuracao",
        python_callable=validar_configuracao,
        # op_kwargs é um campo templated do PythonOperator.
        op_kwargs={"modo": config["modo"]},
    )
    checar = BashOperator(
        task_id="checar_ambiente",
        bash_command="python --version",
    )
    fim = EmptyOperator(task_id="fim")

    inicio &gt;&gt; config &gt;&gt; validar &gt;&gt; checar &gt;&gt; fim

pipeline()</code></pre>
   <p><b>Observação do laboratório:</b> <code>multiple_outputs=True</code> expõe as chaves do dicionário como saídas individuais; <code>config["modo"]</code> é um XComArg e alimenta o campo templated <code>op_kwargs</code> do PythonOperator. Assim, a dependência é inferida pelo valor passado e também fica explícita no encadeamento. Não faça uma chamada ao GCP no parsing da DAG.</p>

   <h3>12. Exercícios de fixação</h3>
   <ol>
    <li>Qual é a diferença entre Operator e Task Instance?</li>
    <li>Em qual situação PythonOperator pode ser preferível a uma task decorada?</li>
    <li>Por que BashOperator exige cuidado especial com valores fornecidos por usuários?</li>
    <li>Qual é a responsabilidade de um Hook em comparação com um Operator?</li>
    <li>Como um retorno de TaskFlow pode alimentar um Operator tradicional?</li>
    <li>Por que um job PySpark grande deve ser executado no Dataproc em vez de dentro de um PythonOperator?</li>
   </ol>
   <details><summary>Gabarito comentado</summary>
    <ol>
     <li>Operator é a definição/configuração da unidade de trabalho; Task Instance é uma execução concreta daquela task em um DAG Run.</li>
     <li>Quando já existe uma função Python compatível com o contrato do PythonOperator, ou quando a equipe precisa manter um padrão tradicional. Para código novo e coeso, TaskFlow costuma ser mais direto.</li>
     <li>Porque interpolação insegura pode permitir que texto seja interpretado como sintaxe do shell, causando command injection.</li>
     <li>Hook encapsula conexão e interação com o sistema externo; Operator representa a unidade de trabalho agendada e monitorada pelo Airflow.</li>
     <li>Por meio de um XComArg passado a um campo templated ou por dependência explícita, respeitando o contrato de dados da task.</li>
     <li>Dataproc escala e executa o processamento distribuído; o Airflow deve coordenar a submissão, o monitoramento e a sequência do job.</li>
    </ol>
   </details>

   <h3>13. Checklist de conclusão</h3>
   <ul class="checklist">
    <li>Consigo explicar classe Operator, task e Task Instance.</li>
    <li>Sei importar PythonOperator, BashOperator e EmptyOperator do provider Standard no Airflow 3.x.</li>
    <li>Sei decidir entre TaskFlow e Operator tradicional.</li>
    <li>Consigo compor uma DAG híbrida e explicitar suas dependências.</li>
    <li>Sei distinguir Operator, Hook e Provider.</li>
    <li>Evito chamadas externas no parsing, segredos em código e entradas não confiáveis no shell.</li>
    <li>Delego processamento pesado a serviços como BigQuery e Dataproc.</li>
   </ul>

   <h3>14. Referências oficiais</h3>
   <ul>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/operators.html" target="_blank" rel="noopener">Operators — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow-providers-standard/stable/operators/python.html" target="_blank" rel="noopener">PythonOperator e operadores Python — Standard Provider</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow-providers-standard/stable/operators/bash.html" target="_blank" rel="noopener">BashOperator — Standard Provider</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow-providers-standard/stable/operators/empty.html" target="_blank" rel="noopener">EmptyOperator — Standard Provider</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/connections.html" target="_blank" rel="noopener">Connections — Airflow 3.4.1</a></li>
    <li><a href="https://airflow.apache.org/docs/apache-airflow-providers-google/stable/operators/cloud/bigquery.html" target="_blank" rel="noopener">Google Cloud BigQuery Operators</a></li>
   </ul>
  </article>
  <aside class="lesson-aside">
   <div class="aside-card"><b>Roteiro sugerido</b><p>5 min: conceito de Operator e Providers.</p><p>10 min: PythonOperator, BashOperator e EmptyOperator.</p><p>8 min: TaskFlow versus Operators.</p><p>7 min: Hooks, segurança e composição.</p><p>15 min: laboratório híbrido.</p><p>5 min: exercícios e revisão.</p></div>
   <div class="aside-card"><b>Artefato principal</b><p>DAG híbrida que combina TaskFlow, PythonOperator, BashOperator e EmptyOperator.</p></div>
   <div class="aside-card"><b>Conexão com GCP</b><p>Use Operators do provider Google para submeter e monitorar jobs BigQuery/Dataproc; mantenha os dados no serviço e passe somente referências entre tasks.</p></div>
   <div class="aside-card"><b>Critério de conclusão</b><p>Você consegue selecionar a abstração correta, compor tasks de estilos diferentes e justificar como evitar riscos de segurança e gargalos de execução.</p></div>
  </aside>
 </div>
</section>
