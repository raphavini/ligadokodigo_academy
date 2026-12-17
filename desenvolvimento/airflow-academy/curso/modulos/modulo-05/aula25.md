<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula25">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 5 • AULA 25</div>
  <h2>Testes, qualidade e validação de DAGs no Apache Airflow 3.x</h2>
  <p>Construa uma estratégia de qualidade que vai da importação da DAG aos testes de lógica, estrutura, templates, Operators, execução integrada e validação de contratos. Transforme a DAG em código testável e o pipeline em uma entrega confiável.</p>
  <div class="lesson-meta"><span>100–120 minutos</span><span>Nível: produção</span><span>Airflow 3.4.1</span><span>Teoria + laboratório</span></div>
 </div>
 <div class="panel">
  <h3>Objetivos de aprendizagem</h3>
  <ul>
   <li>Distinguir testes unitários, estruturais, de parsing, integração e ponta a ponta.</li>
   <li>Validar que arquivos de DAG são carregados sem import errors.</li>
   <li>Testar funções de negócio sem iniciar o Airflow inteiro.</li>
   <li>Inspecionar IDs, dependências, parâmetros e propriedades da DAG.</li>
   <li>Testar Operators e renderização de templates usando APIs compatíveis com Airflow 3.x.</li>
   <li>Usar <code>dag.test()</code> e <code>airflow dags test</code> conscientemente.</li>
   <li>Automatizar verificações com pytest, Ruff e CI.</li>
   <li>Separar o que foi validado sintaticamente do que exige ambiente e serviços reais.</li>
  </ul>
 </div>

 <div class="lesson-section">
  <h3>1. A DAG é software de produção</h3>
  <p>Uma DAG não é apenas uma sequência de tarefas configurada na interface. É código que será importado repetidamente pelo processamento de DAGs, serializado, agendado, executado e atualizado ao longo do tempo. Um erro de importação pode impedir que uma DAG seja carregada; uma alteração de dependência pode mudar o comportamento; um retry pode repetir efeitos externos.</p>
  <p>Uma estratégia de testes precisa cobrir diferentes camadas. Nenhum teste isolado prova que todo o sistema está correto.</p>
  <div class="table-wrap"><table><thead><tr><th>Camada</th><th>O que verifica</th><th>Exemplo</th></tr></thead><tbody>
   <tr><td>Estático</td><td>Sintaxe, estilo, imports e tipos.</td><td>Compile, Ruff, mypy.</td></tr>
   <tr><td>Loader / parsing</td><td>O arquivo é importado pelo ambiente Airflow?</td><td>DagBag sem import errors.</td></tr>
   <tr><td>Unitário</td><td>Funções de negócio isoladas.</td><td>Normalização, validação e regras de transformação.</td></tr>
   <tr><td>Estrutural</td><td>IDs, tasks, dependências e configuração.</td><td>Grafo esperado e schedule definido.</td></tr>
   <tr><td>Componente</td><td>Comportamento de Operator, Hook e template.</td><td>Execute o Operator diretamente com contexto controlado.</td></tr>
   <tr><td>Integração</td><td>Uma DAG Run completa em ambiente Airflow.</td><td><code>dag.test()</code> com metadata DB.</td></tr>
   <tr><td>Contrato / E2E</td><td>Interação real com serviços e dados.</td><td>GCS, BigQuery e API em projeto de teste.</td></tr>
  </tbody></table></div>
  <div class="keybox"><b>Princípio</b><p>Quanto mais baixo o nível do teste, mais rápido e barato ele tende a ser. Use muitos testes unitários e estruturais, poucos testes integrados e um conjunto pequeno de testes ponta a ponta com recursos isolados.</p></div>
 </div>

 <div class="lesson-section">
  <h3>2. Organização de projeto para testabilidade</h3>
  <p>Separe a definição da DAG da lógica de negócio. Isso permite testar regras sem inicializar Scheduler, Worker, conexões ou serviços externos.</p>
  <pre><code>airflow-project/
├── dags/
│   └── vendas_diarias.py
├── src/
│   └── pipeline/
│       ├── __init__.py
│       └── transform.py
├── tests/
│   ├── unit/
│   │   └── test_transform.py
│   ├── dags/
│   │   └── test_vendas_diarias.py
│   └── integration/
│       └── test_vendas_dag_run.py
├── requirements.txt
├── pyproject.toml
└── README.md</code></pre>
  <p>O pacote <code>src</code> deve estar instalado no ambiente de teste (por exemplo, instalação editável) ou no caminho de importação configurado. Evite resolver imports alterando <code>sys.path</code> de forma improvisada dentro de cada DAG. A imagem de teste deve reproduzir as dependências e versões do ambiente que processa as DAGs.</p>
 </div>

 <div class="lesson-section">
  <h3>3. Extraia a lógica de negócio para funções puras</h3>
  <p>Uma função pura recebe dados, aplica regras e devolve resultado sem consultar Airflow, relógio do sistema, rede ou banco. Ela é simples de testar com pytest.</p>
  <h4><code>src/pipeline/transform.py</code></h4>
  <pre><code>def normalizar_vendas(registros: list[dict]) -&gt; list[dict]:
    resultado = []

    for registro in registros:
        venda_id = registro.get("venda_id")
        valor = registro.get("valor")

        if not venda_id:
            raise ValueError("venda_id é obrigatório")
        if valor is None or valor &lt; 0:
            raise ValueError("valor deve ser maior ou igual a zero")

        resultado.append({
            "venda_id": str(venda_id).strip(),
            "valor": round(float(valor), 2),
            "status": str(registro.get("status", "PENDENTE")).upper(),
        })

    return resultado
</code></pre>
  <h4><code>tests/unit/test_transform.py</code></h4>
  <pre><code>import pytest

from pipeline.transform import normalizar_vendas


def test_normaliza_campos_e_valores():
    entrada = [{
        "venda_id": "  V-100 ",
        "valor": 19.999,
        "status": "pago",
    }]

    resultado = normalizar_vendas(entrada)

    assert resultado == [{
        "venda_id": "V-100",
        "valor": 20.0,
        "status": "PAGO",
    }]


def test_rejeita_id_ausente():
    with pytest.raises(ValueError, match="venda_id"):
        normalizar_vendas([{"valor": 10}])


@pytest.mark.parametrize("valor", [None, -0.01])
def test_rejeita_valor_invalido(valor):
    with pytest.raises(ValueError, match="valor"):
        normalizar_vendas([{"venda_id": "V-1", "valor": valor}])


def test_lista_vazia_retorna_lista_vazia():
    assert normalizar_vendas([]) == []
</code></pre>
  <p>Execute a suíte unitária com <code>pytest -q tests/unit</code>. Os testes não precisam de metadata DB nem de um ambiente Airflow completo porque verificam uma função Python independente.</p>
 </div>

 <div class="lesson-section">
  <h3>4. Teste de carregamento da DAG (Dag Loader Test)</h3>
  <p>O teste de carregamento identifica erros de importação, dependências ausentes e problemas durante a construção da DAG. Use o mesmo ambiente Python, providers, variáveis e módulos compartilhados que o DAG Processor utiliza.</p>
  <pre><code>from pathlib import Path

import pytest
from airflow.dag_processing.dagbag import DagBag


DAGS_FOLDER = Path(__file__).parents[2] / "dags"


@pytest.fixture()
def dagbag():
    return DagBag(
        dag_folder=str(DAGS_FOLDER),
        include_examples=False,
    )


def test_no_import_errors(dagbag):
    assert dagbag.import_errors == {}


def test_dag_vendas_diarias_exists(dagbag):
    dag = dagbag.get_dag("vendas_diarias")

    assert dag is not None
    assert dag.dag_id == "vendas_diarias"
</code></pre>
  <p>O caminho do diretório é parte da configuração do projeto: ajuste-o conforme a localização real dos testes. Se a DAG depende de variáveis de ambiente ou providers, configure-os antes de construir o <code>DagBag</code>. Um teste de loader bem-sucedido não prova que a conexão com GCP funciona.</p>
  <p>Também é possível fazer uma verificação rápida de parsing executando o arquivo Python no mesmo ambiente da DAG. Isso não substitui a inspeção do DagBag nem os testes de comportamento.</p>
  <pre><code># Verificação de importação do arquivo
python dags/vendas_diarias.py

# Inspeção pelo CLI
airflow dags list
airflow tasks list vendas_diarias
airflow dags show vendas_diarias
</code></pre>
 </div>

 <div class="lesson-section">
  <h3>5. Teste a estrutura e o grafo da DAG</h3>
  <p>O teste estrutural protege contratos importantes: nomes de tasks, dependências, agenda, tags e parâmetros. Evite validar detalhes internos frágeis que não representam comportamento esperado.</p>
  <pre><code>def test_estrutura_da_dag(dagbag):
    dag = dagbag.get_dag("vendas_diarias")

    assert dag is not None
    assert dag.schedule is not None
    assert dag.catchup is False

    esperadas = {
        "extrair_vendas",
        "validar_vendas",
        "publicar_bigquery",
    }
    assert set(dag.task_ids) == esperadas

    assert dag.get_task("extrair_vendas").downstream_task_ids == {
        "validar_vendas"
    }
    assert dag.get_task("validar_vendas").downstream_task_ids == {
        "publicar_bigquery"
    }
</code></pre>
  <p>Se o projeto permite tarefas dinâmicas, compare o conjunto esperado com o resultado de uma configuração de teste determinística. Não dependa de ordenação de dicionários ou de nomes gerados com timestamps.</p>
 </div>

 <div class="lesson-section">
  <h3>6. Teste de Operators e templates sem executar TaskInstance</h3>
  <p>Em Airflow 3.x, não use APIs internas antigas como <code>TaskInstance.run()</code> ou <code>TaskInstance.render_templates()</code> para novos testes. A partir do Airflow 3.2, esses métodos foram removidos. Para um teste unitário de Operator, invoque <code>execute(context)</code>; para templates, use <code>render_template_fields(context)</code>.</p>
  <pre><code>from airflow.providers.standard.operators.python import PythonOperator


def callable_de_teste():
    return "ok"


def test_python_operator_execute():
    operator = PythonOperator(
        task_id="operador_teste",
        python_callable=callable_de_teste,
    )

    resultado = operator.execute(context={})

    assert resultado == "ok"
</code></pre>
  <p>Para testar um campo templated, construa o Operator com o valor esperado e forneça um contexto mínimo compatível com os templates usados.</p>
  <pre><code>from airflow.providers.standard.operators.bash import BashOperator


def test_renderiza_template():
    operator = BashOperator(
        task_id="bash_template",
        bash_command="echo {{ ds }}",
    )

    operator.render_template_fields(
        context={"ds": "2026-12-16"}
    )

    assert operator.bash_command == "echo 2026-12-16"
</code></pre>
  <p>O teste de template não executa o shell. Mantenha essa separação: validar a string renderizada não exige abrir processo externo nem executar comandos potencialmente destrutivos.</p>
 </div>

 <div class="lesson-section">
  <h3>7. Mocks e isolamento de dependências externas</h3>
  <p>Testes unitários não devem depender de API de produção, bucket real, projeto BigQuery ou credencial pessoal. Injete dependências ou substitua a fronteira externa por mocks/fakes. Teste a regra de negócio e verifique se a integração foi chamada com os argumentos corretos.</p>
  <pre><code>from unittest.mock import Mock


def publicar_manifesto(manifesto: dict, storage_client):
    if manifesto["row_count"] &lt; 0:
        raise ValueError("row_count inválido")

    storage_client.upload_manifest(
        uri=manifesto["manifest_uri"],
        payload=manifesto,
    )


def test_publica_manifesto_no_storage():
    client = Mock()
    manifesto = {
        "manifest_uri": "gs://bucket/test/manifest.json",
        "row_count": 10,
    }

    publicar_manifesto(manifesto, client)

    client.upload_manifest.assert_called_once_with(
        uri="gs://bucket/test/manifest.json",
        payload=manifesto,
    )
</code></pre>
  <p>Mocks verificam chamadas e fluxos de controle, mas não comprovam permissões IAM, comportamento do provider, formato real do objeto ou compatibilidade da API remota. Para isso, use testes de integração com projeto, bucket e dataset isolados.</p>
 </div>

 <div class="lesson-section">
  <h3>8. Teste integrado com dag.test()</h3>
  <p><code>dag.test()</code> executa uma DAG Run real no contexto do Airflow, normalmente em um único processo local, e exige metadata DB inicializado e DAG serializável dentro de um DAG Bundle configurado. Não é substituto para testes unitários; é uma camada de integração útil para exercitar o fluxo completo.</p>
  <pre><code>from airflow.sdk import dag, task
import pendulum


@dag(
    dag_id="aula25_pipeline_teste",
    schedule=None,
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
)
def aula25_pipeline_teste():

    @task
    def extrair():
        return [{"venda_id": "V-1", "valor": 10.0}]

    @task
    def validar(registros: list[dict]):
        if not registros:
            raise ValueError("Sem registros")
        return len(registros)

    @task
    def registrar(total: int):
        print(f"Registros validados: {total}")

    registrar(validar(extrair()))


pipeline = aula25_pipeline_teste()

if __name__ == "__main__":
    pipeline.test()
</code></pre>
  <p>Antes de executar, inicialize/migre o metadata DB e garanta que o arquivo esteja em um DAG Bundle configurado, normalmente o diretório de DAGs. Para usar o Executor configurado no ambiente, <code>dag.test(use_executor=True)</code> pode ser utilizado, desde que a infraestrutura correspondente esteja disponível.</p>
  <pre><code># Preparar metadata DB local
airflow db migrate

# Testar uma DAG Run pelo CLI
airflow dags test aula25_pipeline_teste

# Para testar tasks isoladamente, consulte a CLI da versão instalada
airflow tasks test --help
</code></pre>
  <div class="callout"><b>Atenção:</b><p><code>dag.test()</code> pode executar código real da task. Não o execute contra produção ou com credenciais de produção sem avaliar os efeitos. Use dados sintéticos e recursos isolados. O modo local não reproduz integralmente a concorrência e a distribuição de um cluster.</p></div>
 </div>

 <div class="lesson-section">
  <h3>9. Testes de integração com GCP</h3>
  <p>Quando uma DAG usa GCS, BigQuery ou Dataproc, crie uma camada de integração separada. O teste deve usar projeto e recursos de laboratório, credenciais com menor privilégio e nomes exclusivos para evitar colisões.</p>
  <ul>
   <li><b>GCS:</b> escreva um objeto de teste, confira metadados/checksum e remova o objeto ao final.</li>
   <li><b>BigQuery:</b> crie dataset temporário, valide schema e resultado de consulta, e remova os recursos.</li>
   <li><b>Dataproc:</b> submeta um job mínimo e verifique estado terminal; evite clusters caros em testes frequentes.</li>
   <li><b>IAM:</b> teste a identidade real do ambiente e a permissão mínima necessária; não armazene chaves JSON em fixtures.</li>
   <li><b>APIs:</b> use sandbox, contratos simulados ou endpoints de teste com rate limit conhecido.</li>
  </ul>
  <p>O teste de integração deve falhar de forma clara quando as credenciais ou os recursos não estiverem configurados. Não transforme ausência de credenciais em sucesso silencioso.</p>
 </div>

 <div class="lesson-section">
  <h3>10. Qualidade estática: Ruff, tipos e dependências</h3>
  <p>Lint e análise estática encontram problemas antes de iniciar o Airflow. Fixe versões compatíveis com a imagem de execução e mantenha os providers alinhados ao Airflow instalado.</p>
  <pre><code># Instalação de ferramentas de desenvolvimento
pip install pytest ruff

# Executar testes
pytest -q

# Verificar estilo e erros comuns
ruff check dags src tests

# Formatar código (opcional, conforme padrão do projeto)
ruff format dags src tests
</code></pre>
  <p>Se adotar mypy, configure gradualmente as regras e os stubs necessários. Em padrões Airflow, decoradores e referências de outputs podem exigir plugins ou anotações específicas. Não use uma checagem de tipos permissiva como substituto para testes de runtime.</p>
 </div>

 <div class="lesson-section">
  <h3>11. Pipeline de CI com GitHub Actions</h3>
  <p>O pipeline de CI deve executar verificações rápidas em todo Pull Request. A etapa de importação da DAG deve usar a mesma versão de Airflow e providers do ambiente alvo; não basta instalar apenas pytest em um Python genérico.</p>
  <pre><code>name: airflow-dag-quality

on:
  pull_request:
  push:
    branches: [main]

jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install project and test dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
          pip install pytest ruff
          pip install -e .

      - name: Lint
        run: ruff check dags src tests

      - name: Unit and structural tests
        env:
          AIRFLOW_HOME: ${{ runner.temp }}/airflow
        run: pytest -q tests/unit tests/dags
</code></pre>
  <p>Este é um esqueleto de workflow. Para uso real, fixe versões e constraints oficiais de Airflow, instale os providers necessários, configure variáveis de ambiente de teste e separe testes que precisam de serviços externos. Não exponha secrets em Pull Requests de forks.</p>
 </div>

 <div class="lesson-section">
  <h3>12. Estratégia recomendada para uma equipe de dados</h3>
  <div class="table-wrap"><table><thead><tr><th>Momento</th><th>Testes</th><th>Objetivo</th></tr></thead><tbody>
   <tr><td>Durante o desenvolvimento</td><td>Unitários e mocks</td><td>Feedback rápido sobre regras e contratos.</td></tr>
   <tr><td>Antes do commit</td><td>Ruff, import local e pytest</td><td>Evitar erros simples e regressões.</td></tr>
   <tr><td>Pull Request</td><td>Loader, estrutura, unitários e tipos</td><td>Impedir DAG inválida de chegar à branch principal.</td></tr>
   <tr><td>Staging</td><td>dag.test e integração com GCP</td><td>Validar providers, IAM e comportamento real.</td></tr>
   <tr><td>Após deploy</td><td>DAG canário e checks de saúde</td><td>Confirmar que o ambiente publicado executa.</td></tr>
  </tbody></table></div>
  <p>Crie DAGs canário de baixo custo que verifiquem as integrações essenciais: recuperar uma Connection, ler/gravar um objeto de teste e executar uma consulta simples no BigQuery. Rode-os após atualizações de ambiente ou providers, com recursos isolados e limpeza automática.</p>
 </div>

 <div class="lesson-section">
  <h3>13. Laboratório prático — qualidade de uma DAG de vendas</h3>
  <p><b>Objetivo:</b> construir uma suíte que detecta erros de parsing, protege o grafo esperado, valida a transformação de registros e executa uma DAG Run de integração em ambiente local.</p>
  <ol>
   <li>Organize o projeto com <code>dags/</code>, <code>src/</code> e <code>tests/</code>.</li>
   <li>Extraia a normalização e validação de vendas para funções independentes.</li>
   <li>Escreva testes parametrizados para entradas válidas, campos ausentes, valores negativos e listas vazias.</li>
   <li>Crie a DAG <code>aula25_pipeline_teste</code> com três tasks: extrair, validar e registrar.</li>
   <li>Implemente o DagBag test e valide que não há import errors.</li>
   <li>Verifique task IDs e dependências explicitamente.</li>
   <li>Execute Ruff e pytest localmente.</li>
   <li>Inicialize um metadata DB de laboratório e execute <code>dag.test()</code>.</li>
   <li>Adicione uma etapa opcional de integração com um bucket e dataset de teste.</li>
   <li>Configure o workflow de CI para bloquear PRs com testes reprovados.</li>
  </ol>
  <p><b>Critério de aceite:</b> a suíte unitária e estrutural passa, o DagBag não apresenta import errors, a DAG Run integrada conclui em ambiente local e os testes externos usam apenas recursos de laboratório.</p>
 </div>

 <div class="lesson-section">
  <h3>14. Exercícios de fixação</h3>
  <ol>
   <li>Qual é a diferença entre um teste de parsing e um teste de execução integrada?</li>
   <li>Por que a lógica de transformação deve ficar fora da função decorada com <code>@task</code>, sempre que possível?</li>
   <li>O que um teste de estrutura deve validar e o que ele não consegue provar?</li>
   <li>Por que não se deve usar <code>TaskInstance.run()</code> em novos testes de Airflow 3.4.1?</li>
   <li>Quais pré-requisitos <code>dag.test()</code> exige?</li>
   <li>Por que mocks não substituem testes de integração com GCP?</li>
   <li>Como impedir que uma PR execute testes contra recursos de produção?</li>
  </ol>
  <details><summary><b>Ver gabarito comentado</b></summary>
   <ol>
    <li>Parsing verifica se o arquivo pode ser importado e a DAG construída; execução integrada exercita uma DagRun e as tasks no ambiente de teste.</li>
    <li>Para testar regras com rapidez e isolamento, sem depender de Airflow, metadata DB, rede ou contexto de execução.</li>
    <li>IDs, dependências, agenda e parâmetros; não prova que serviços externos, permissões, dados e workers funcionam em runtime.</li>
    <li>Porque APIs internas antigas foram removidas; prefira executar o Operator diretamente com contexto controlado ou usar dag.test para uma DAG Run.</li>
    <li>Metadata DB inicializado e DAG serializável em um DAG Bundle configurado, normalmente a pasta de DAGs.</li>
    <li>Mocks não validam autenticação, IAM, comportamento real do provider, schema remoto nem conectividade.</li>
    <li>Usar projeto e contas de teste, secrets restritos, proteção de branches e impedir acesso a secrets em PRs de forks.</li>
   </ol>
  </details>
 </div>

 <div class="lesson-section">
  <h3>15. Checklist de conclusão</h3>
  <ul class="checklist">
   <li>Separei lógica de negócio da definição da DAG.</li>
   <li>Tenho testes unitários para regras e validações críticas.</li>
   <li>O DagBag carrega as DAGs sem import errors.</li>
   <li>Testo IDs, dependências e configurações essenciais.</li>
   <li>Testo Operators e templates sem depender de APIs internas removidas.</li>
   <li>Uso dag.test apenas com metadata DB e DAG Bundle configurados.</li>
   <li>Mocks e fixtures não acessam recursos de produção.</li>
   <li>Tenho testes de integração para GCS/BigQuery/Dataproc quando necessários.</li>
   <li>CI executa lint, testes e validação de parsing com versões compatíveis.</li>
   <li>Sei distinguir validação sintática de execução real do pipeline.</li>
  </ul>
 </div>

 <div class="lesson-section">
  <h3>16. Quiz</h3>
  <div class="quiz-question"><p><b>1. Qual teste verifica se os arquivos de DAG são carregados sem erros de importação?</b></p>
   <label><input type="radio" name="a25q1" value="a"> Teste de carga com DagBag.</label><br>
   <label><input type="radio" name="a25q1" value="b"> Teste de carga no BigQuery.</label><br>
   <label><input type="radio" name="a25q1" value="c"> Teste de alerta do Slack.</label><br>
   <button type="button" onclick="checkA25('a25q1','a','a25r1')">Verificar</button><p id="a25r1" class="quiz-result" aria-live="polite"></p>
  </div>
  <div class="quiz-question"><p><b>2. O que é necessário para executar dag.test()?</b></p>
   <label><input type="radio" name="a25q2" value="a"> Apenas compilar o arquivo Python.</label><br>
   <label><input type="radio" name="a25q2" value="b"> Metadata DB inicializado e DAG serializável em um Bundle configurado.</label><br>
   <label><input type="radio" name="a25q2" value="c"> Um bucket GCS obrigatório.</label><br>
   <button type="button" onclick="checkA25('a25q2','b','a25r2')">Verificar</button><p id="a25r2" class="quiz-result" aria-live="polite"></p>
  </div>
  <div class="quiz-question"><p><b>3. Qual abordagem é indicada para testar um Operator isoladamente no Airflow 3.x?</b></p>
   <label><input type="radio" name="a25q3" value="a"> Chamar TaskInstance.run().</label><br>
   <label><input type="radio" name="a25q3" value="b"> Invocar execute(context) com contexto controlado.</label><br>
   <label><input type="radio" name="a25q3" value="c"> Executar o Scheduler inteiro para cada teste unitário.</label><br>
   <button type="button" onclick="checkA25('a25q3','b','a25r3')">Verificar</button><p id="a25r3" class="quiz-result" aria-live="polite"></p>
  </div>
 </div>

 <div class="lesson-section">
  <h3>17. Referências oficiais</h3>
  <ul>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/best-practices.html" target="_blank" rel="noopener">Best Practices — Testing a DAG — Airflow 3.4.1</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/debug.html" target="_blank" rel="noopener">Debugging DAGs e dag.test() — Airflow 3.4.1</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/tutorial/fundamentals.html" target="_blank" rel="noopener">Fundamentals Tutorial — Airflow 3.4.1</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/cli-and-env-variables-ref.html" target="_blank" rel="noopener">CLI and Environment Variables Reference — Airflow 3.4.1</a></li>
   <li><a href="https://docs.pytest.org/en/stable/" target="_blank" rel="noopener">pytest Documentation</a></li>
   <li><a href="https://docs.astral.sh/ruff/" target="_blank" rel="noopener">Ruff Documentation</a></li>
  </ul>
  <p class="muted">Os exemplos foram escritos para a linha Airflow 3.4.1. A compatibilidade final depende da imagem, providers, Python e configuração do ambiente de execução. Testes de sintaxe e de unidade não comprovam a integração real com os serviços externos.</p>
 </div>
</section>
