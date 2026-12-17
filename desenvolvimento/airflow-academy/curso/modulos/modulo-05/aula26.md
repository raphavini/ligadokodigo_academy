<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula26">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 5 • AULA 26 • LABORATÓRIO INTEGRADOR</div>
  <h2>Confiabilidade, observabilidade e recuperação de pipelines</h2>
  <p>Projete, teste e opere um pipeline de ingestão de vendas com comportamento previsível diante de falhas. Você vai integrar retries seletivos, idempotência, logs estruturados, alertas, métricas, testes automatizados e um procedimento de recuperação orientado a evidências.</p>
  <div class="lesson-meta"><span>120–150 minutos</span><span>Nível: produção</span><span>Airflow 3.4.1</span><span>Laboratório integrador</span></div>
 </div>

 <div class="panel">
  <h3>Objetivos de aprendizagem</h3>
  <ul>
   <li>Desenhar um fluxo resiliente com limites claros entre orquestração e processamento.</li>
   <li>Classificar falhas transitórias e permanentes e aplicar retries somente quando fizer sentido.</li>
   <li>Garantir reexecução segura por janela lógica, staging e publicação idempotente.</li>
   <li>Correlacionar logs, execuções do Airflow e jobs externos sem registrar segredos.</li>
   <li>Emitir alertas acionáveis e acompanhar duração, retries, volume, freshness e qualidade.</li>
   <li>Validar a DAG com testes unitários, de parsing, estruturais e integração contínua.</li>
   <li>Executar um runbook de diagnóstico e recuperação após uma falha simulada.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>1. Cenário e arquitetura do laboratório</h3>
  <p>Uma operação de comércio eletrônico disponibiliza vendas por uma API. A cada janela diária, o Airflow coordena a extração, gravação dos arquivos brutos no Cloud Storage, validação e publicação no BigQuery. A fonte será simulada no primeiro ciclo para permitir testes reproduzíveis; a troca pela API real deve ocorrer por meio de uma implementação de cliente isolada.</p>
  <div class="diagram">
   <div class="diagram-row"><span class="node">API de vendas</span><span class="arrow">→</span><span class="node">Airflow 3.4.1</span></div>
   <div class="diagram-row"><span class="node">GCS • Bronze</span><span class="arrow">→</span><span class="node">Validação</span><span class="arrow">→</span><span class="node">BigQuery • staging</span></div>
   <div class="diagram-row"><span class="node">MERGE idempotente</span><span class="arrow">→</span><span class="node">BigQuery • Gold</span><span class="arrow">→</span><span class="node">Métricas e alertas</span></div>
  </div>
  <div class="callout"><b>Regra arquitetural:</b> Airflow coordena. Arquivos e dados trafegam por GCS, BigQuery ou serviços de processamento. XCom transporta somente metadados pequenos, como URI, contagem, checksum e identificador de job.</div>
  <h4>Contrato de execução</h4>
  <table>
   <thead><tr><th>Elemento</th><th>Contrato</th></tr></thead>
   <tbody>
    <tr><td>Janela</td><td>Data lógica do pipeline, em UTC ou fuso explicitamente definido.</td></tr>
    <tr><td>Entrada</td><td>Registros de venda com <code>order_id</code>, <code>updated_at</code>, <code>amount</code> e <code>status</code>.</td></tr>
    <tr><td>Bronze</td><td>Objeto imutável por execução lógica, com manifesto contendo URI, checksum e quantidade.</td></tr>
    <tr><td>Silver / staging</td><td>Dados normalizados e validados, isolados antes da publicação.</td></tr>
    <tr><td>Gold</td><td>Uma linha vigente por chave de negócio, publicada por <code>MERGE</code>.</td></tr>
    <tr><td>Falha</td><td>Erro transitório pode ser repetido; erro de contrato ou configuração deve falhar rapidamente.</td></tr>
   </tbody>
  </table>
 </div>

 <div class="panel">
  <h3>2. Modelo de falhas e política de retry</h3>
  <p>Retries não corrigem defeitos permanentes. O primeiro passo é classificar a falha, definir quem pode corrigi-la e escolher se a repetição é segura.</p>
  <table>
   <thead><tr><th>Falha</th><th>Exemplo</th><th>Tratamento</th></tr></thead>
   <tbody>
    <tr><td>Transitória</td><td>HTTP 429/503, timeout de rede, indisponibilidade temporária.</td><td>Retry com backoff, jitter quando implementado no cliente, limite de tentativas e timeout.</td></tr>
    <tr><td>Dados inválidos</td><td>Campo obrigatório ausente, valor monetário não numérico.</td><td>Falha terminal ou quarentena explícita; não repetir sem mudança na entrada.</td></tr>
    <tr><td>Configuração</td><td>Bucket inexistente, permissão IAM ausente, variável obrigatória ausente.</td><td>Falhar rapidamente e alertar a equipe responsável.</td></tr>
    <tr><td>Duplicidade</td><td>Mesmo pedido reaparece em reprocessamento.</td><td>Deduplicação por chave e publicação idempotente; não tratar como falha de rede.</td></tr>
   </tbody>
  </table>
  <h4>Configuração de referência</h4>
  <pre><code>from datetime import timedelta
from airflow.sdk import DAG
from airflow.providers.standard.operators.python import PythonOperator

with DAG(
    dag_id="sales_reliability_pipeline",
    schedule="@daily",
    start_date=...,
    catchup=False,
    max_active_runs=1,
    default_args={
        "retries": 3,
        "retry_delay": timedelta(minutes=2),
        "retry_exponential_backoff": True,
        "max_retry_delay": timedelta(minutes=20),
        "execution_timeout": timedelta(minutes=40),
    },
) as dag:
    ...</code></pre>
  <p class="note">O exemplo é um fragmento de configuração: substitua <code>start_date</code> por uma data timezone-aware adequada ao ambiente e valide os parâmetros contra a versão instalada dos providers. Para erros permanentes, lance uma exceção terminal apropriada, como <code>AirflowFailException</code>, em vez de consumir tentativas inúteis.</p>
 </div>

 <div class="panel">
  <h3>3. Idempotência: reexecutar sem duplicar</h3>
  <p>O pipeline deve produzir o mesmo estado de negócio quando a mesma janela for executada novamente. Não use o horário atual de execução como chave de publicação: retries e backfills podem ocorrer em momentos diferentes.</p>
  <ul>
   <li>Derive a partição a partir do intervalo lógico da DAG.</li>
   <li>Grave o bruto em caminho determinístico ou em caminho versionado com manifesto estável.</li>
   <li>Valide os dados antes de alterar a tabela de consumo.</li>
   <li>Carregue a staging com uma chave de lote e publique com <code>MERGE</code> pela chave de negócio.</li>
   <li>Defina a regra para registros tardios: reprocessar a janela afetada ou uma faixa móvel explicitamente documentada.</li>
  </ul>
  <h4>Exemplo de publicação no BigQuery</h4>
  <pre><code>MERGE `meu-projeto.analytics.sales` AS target
USING (
  SELECT * EXCEPT(row_num)
  FROM (
    SELECT
      order_id, updated_at, amount, status,
      ROW_NUMBER() OVER (
        PARTITION BY order_id
        ORDER BY updated_at DESC
      ) AS row_num
    FROM `meu-projeto.staging.sales_batch`
    WHERE batch_date = @logical_date
  )
  WHERE row_num = 1
) AS source
ON target.order_id = source.order_id
WHEN MATCHED AND source.updated_at >= target.updated_at THEN
  UPDATE SET
    updated_at = source.updated_at,
    amount = source.amount,
    status = source.status
WHEN NOT MATCHED THEN
  INSERT (order_id, updated_at, amount, status)
  VALUES (source.order_id, source.updated_at, source.amount, source.status);</code></pre>
  <div class="callout"><b>Atenção:</b> a staging precisa ser isolada por lote ou janela, e a estratégia de concorrência deve impedir que dois processos publiquem simultaneamente o mesmo escopo sem coordenação. Ajuste tipos, particionamento e política de atualização ao contrato real do negócio.</div>
 </div>

 <div class="panel">
  <h3>4. Implementação do pipeline: contratos e metadados</h3>
  <p>Separe lógica de negócio, acesso externo e definição da DAG. As funções devem receber parâmetros explícitos e retornar metadados pequenos. O exemplo abaixo demonstra a fronteira de cada etapa sem acoplar o teste a uma conta GCP.</p>
  <pre><code>from __future__ import annotations

import hashlib
import json
import logging
from datetime import date
from typing import Any

logger = logging.getLogger(__name__)

def build_manifest(
    records: list[dict[str, Any]],
    logical_date: date,
    object_uri: str,
) -> dict[str, Any]:
    payload = json.dumps(
        records, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    checksum = hashlib.sha256(payload).hexdigest()

    return {
        "logical_date": logical_date.isoformat(),
        "object_uri": object_uri,
        "record_count": len(records),
        "checksum": checksum,
    }

def validate_sales(records: list[dict[str, Any]]) -> None:
    required = {"order_id", "updated_at", "amount", "status"}
    for index, record in enumerate(records):
        missing = required - record.keys()
        if missing:
            raise ValueError(
                f"Registro {index}: campos ausentes {sorted(missing)}"
            )
        if not isinstance(record["amount"], (int, float)):
            raise ValueError(f"Registro {index}: amount inválido")
        if record["amount"] < 0:
            raise ValueError(f"Registro {index}: amount negativo")

def log_manifest(manifest: dict[str, Any]) -> None:
    logger.info(
        "sales_batch_ready",
        extra={
            "logical_date": manifest["logical_date"],
            "object_uri": manifest["object_uri"],
            "record_count": manifest["record_count"],
            "checksum": manifest["checksum"],
        },
    )</code></pre>
  <p>Na DAG real, uma task de extração chama o cliente da API, outra grava o conteúdo no GCS e retorna o manifesto; a validação lê o objeto pelo URI; a carga e o <code>MERGE</code> são executados no BigQuery. Não retorne a lista de vendas por XCom.</p>
  <h4>Metadados recomendados no XCom</h4>
  <pre><code>{
  "logical_date": "2026-12-16",
  "object_uri": "gs://lake-bronze/sales/dt=2026-12-16/data.json",
  "record_count": 1842,
  "checksum": "sha256:...",
  "load_job_id": "sales_load_20261216"
}</code></pre>
 </div>

 <div class="panel">
  <h3>5. Logs estruturados e correlação</h3>
  <p>Um log útil permite responder: qual execução falhou, em qual task, para qual janela, qual recurso externo estava envolvido e qual ação operacional deve ser tomada?</p>
  <pre><code>logger.info(
    "bigquery_load_submitted",
    extra={
        "dag_id": context["dag"].dag_id,
        "run_id": context["run_id"],
        "task_id": context["task"].task_id,
        "logical_date": str(context["logical_date"]),
        "external_job_id": job_id,
        "destination": "analytics.sales",
    },
)</code></pre>
  <ul>
   <li>Inclua <code>dag_id</code>, <code>run_id</code>, <code>task_id</code>, janela lógica e identificador do job externo.</li>
   <li>Registre URI, contagem, duração, checksum e resultado de validação; evite payloads completos quando contêm dados pessoais.</li>
   <li>Nunca registre tokens, chaves privadas, cabeçalhos de autorização ou conteúdo de Secrets.</li>
   <li>Use logs remotos e retenção compatíveis com a política operacional do ambiente.</li>
   <li>Ao investigar, correlacione o log da task com o job do BigQuery, a operação do GCS e os eventos do serviço externo.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>6. Alertas que ajudam a recuperar</h3>
  <p>O alerta deve apontar impacto, contexto e próximo passo. Um callback não deve executar a recuperação do pipeline nem mascarar a exceção original; sua função é comunicar o evento.</p>
  <pre><code>def notify_failure(context):
    ti = context.get("task_instance")
    dag_run = context.get("dag_run")

    message = {
        "event": "airflow_task_failed",
        "dag_id": ti.dag_id if ti else None,
        "task_id": ti.task_id if ti else None,
        "run_id": dag_run.run_id if dag_run else None,
        "logical_date": str(context.get("logical_date")),
        "try_number": ti.try_number if ti else None,
    }
    # Envie para o notifier/webhook configurado.
    # Nunca inclua tokens ou valores de Connections no payload.
    send_alert(message)</code></pre>
  <p class="note">Considere <code>send_alert</code> uma abstração do seu notifier. Em produção, prefira uma implementação de <code>BaseNotifier</code> ou integração suportada pelo provider escolhido. Trate falha na entrega do alerta separadamente, aplique deduplicação por DAG/run/task/evento e limite a taxa de notificações.</p>
  <h4>Conteúdo mínimo do alerta</h4>
  <ul>
   <li>Ambiente, DAG, task, run_id e data lógica.</li>
   <li>Tipo de falha e número da tentativa.</li>
   <li>Link para logs e identificador do job externo, quando disponível.</li>
   <li>Impacto no SLA/freshness e instrução inicial do runbook.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>7. Métricas, SLI e critérios operacionais</h3>
  <table>
   <thead><tr><th>Sinal</th><th>Como medir</th><th>Uso operacional</th></tr></thead>
   <tbody>
    <tr><td>Sucesso</td><td>Runs concluídos / runs iniciados.</td><td>Disponibilidade do pipeline.</td></tr>
    <tr><td>Duração</td><td>Tempo entre início e conclusão por janela.</td><td>Detectar regressões e risco de SLA.</td></tr>
    <tr><td>Retries</td><td>Contagem de tentativas adicionais por task.</td><td>Identificar instabilidade antes da falha final.</td></tr>
    <tr><td>Freshness</td><td>Agora menos timestamp do dado publicado.</td><td>Medir atraso percebido pelo consumidor.</td></tr>
    <tr><td>Volume</td><td>Registros recebidos, rejeitados e publicados.</td><td>Detectar quedas ou picos inesperados.</td></tr>
    <tr><td>Qualidade</td><td>Duplicidades, nulos, valores inválidos e reconciliação.</td><td>Bloquear publicação de dados incorretos.</td></tr>
   </tbody>
  </table>
  <p>Defina limites a partir do comportamento esperado e do impacto no negócio. Evite labels de alta cardinalidade em métricas — por exemplo, não use <code>run_id</code> ou <code>order_id</code> como dimensão de séries temporais. Esses identificadores pertencem aos logs.</p>
 </div>

 <div class="panel">
  <h3>8. Testes automatizados e CI</h3>
  <p>O pipeline precisa falhar cedo no desenvolvimento e fornecer evidência antes do deploy. Uma estratégia mínima inclui testes de função pura, parsing da DAG, estrutura do grafo, contratos e integração controlada.</p>
  <h4>Teste unitário da regra de dados</h4>
  <pre><code>import pytest
from sales_pipeline import validate_sales, build_manifest
from datetime import date

def test_validate_sales_accepts_valid_record():
    validate_sales([{
        "order_id": "A-100",
        "updated_at": "2026-12-16T10:00:00Z",
        "amount": 120.5,
        "status": "paid",
    }])

def test_validate_sales_rejects_missing_field():
    with pytest.raises(ValueError, match="campos ausentes"):
        validate_sales([{"order_id": "A-100"}])

def test_manifest_is_deterministic():
    records = [{"order_id": "A-100", "amount": 10}]
    first = build_manifest(records, date(2026, 12, 16), "gs://b/o")
    second = build_manifest(records, date(2026, 12, 16), "gs://b/o")
    assert first == second
    assert first["record_count"] == 1</code></pre>
  <h4>Teste de carregamento e estrutura</h4>
  <pre><code>from airflow.models import DagBag

def test_dag_loads_without_import_errors():
    dag_bag = DagBag(
        dag_folder="dags",
        include_examples=False,
    )
    assert dag_bag.import_errors == {}
    assert "sales_reliability_pipeline" in dag_bag.dags

def test_pipeline_dependencies():
    dag = DagBag(
        dag_folder="dags",
        include_examples=False,
    ).get_dag("sales_reliability_pipeline")

    assert dag is not None
    assert "extract_sales" in dag.task_ids
    assert "publish_sales" in dag.task_ids
    assert dag.get_task("extract_sales").downstream_task_ids</code></pre>
  <p class="note">Execute os testes de parsing com o ambiente e providers compatíveis com a versão alvo. Testes com <code>DagBag</code> podem exigir configuração de ambiente e dependências do Airflow. Para execução local controlada, avalie <code>dag.test()</code>; a execução depende de metadata DB inicializado e de uma DAG serializável no DAG Bundle configurado. Integrações GCP devem usar projeto/bucket/dataset isolados, permissões mínimas e recursos descartáveis.</p>
  <h4>Pipeline de CI sugerido</h4>
  <pre><code>name: airflow-quality
on:
  pull_request:
  push:
    branches: [main]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements-dev.txt
      - run: ruff check dags tests
      - run: pytest -q
      - run: python -m compileall -q dags tests</code></pre>
  <p>Fixe versões do Airflow, Python e providers em arquivos de dependência apropriados. O workflow acima é um esqueleto de CI: ajuste versões, constraints oficiais e serviços auxiliares conforme a imagem e a estratégia de instalação adotadas pelo time.</p>
 </div>

 <div class="panel">
  <h3>9. Laboratório guiado — pipeline de vendas resiliente</h3>
  <div class="lesson-meta"><span>Tempo sugerido: 120–150 min</span><span>Entrega: DAG + testes + runbook</span></div>
  <h4>Etapa A — Preparar o projeto (15 min)</h4>
  <ol>
   <li>Crie a estrutura <code>dags/</code>, <code>src/</code>, <code>tests/</code> e <code>requirements-dev.txt</code>.</li>
   <li>Defina o contrato de venda e a janela lógica de ingestão.</li>
   <li>Implemente cliente de API simulado com cenários de sucesso, timeout, 503 e resposta inválida.</li>
  </ol>
  <h4>Etapa B — Construir o fluxo (30 min)</h4>
  <ol>
   <li>Implemente extração e gravação Bronze em GCS.</li>
   <li>Retorne apenas o manifesto via XCom.</li>
   <li>Valide schema, campos obrigatórios, duplicidade e valores monetários.</li>
   <li>Carregue staging e publique com <code>MERGE</code> idempotente no BigQuery.</li>
  </ol>
  <h4>Etapa C — Tornar resiliente (20 min)</h4>
  <ol>
   <li>Configure retry/backoff para falhas transitórias.</li>
   <li>Faça erros de contrato falharem sem retries inúteis.</li>
   <li>Adicione timeout e limite de concorrência para o escopo de publicação.</li>
   <li>Simule uma falha após a gravação Bronze e execute novamente a mesma janela.</li>
  </ol>
  <h4>Etapa D — Observar e alertar (20 min)</h4>
  <ol>
   <li>Adicione logs estruturados com contexto e identificador do job externo.</li>
   <li>Configure callback/notifier com deduplicação.</li>
   <li>Registre volume, duração, freshness, rejeições e retries.</li>
   <li>Verifique se nenhum segredo ou dado pessoal desnecessário aparece nos logs.</li>
  </ol>
  <h4>Etapa E — Testar e entregar (25–35 min)</h4>
  <ol>
   <li>Escreva testes unitários para validação e manifesto.</li>
   <li>Valide parsing, IDs, dependências e parâmetros da DAG.</li>
   <li>Execute testes de integração em recursos isolados, se disponíveis.</li>
   <li>Configure CI e documente como recuperar uma janela com falha.</li>
  </ol>
  <div class="callout"><b>Teste de recuperação obrigatório:</b> interrompa o fluxo depois de gravar o objeto Bronze, mas antes da publicação Gold. Reexecute a mesma janela. O resultado esperado é uma única versão lógica dos pedidos na tabela de consumo, sem duplicação e com manifesto rastreável.</div>
 </div>

 <div class="panel">
  <h3>10. Runbook de incidente</h3>
  <ol>
   <li><b>Confirmar impacto:</b> identifique janela, consumidores afetados, freshness e eventual quebra de SLA.</li>
   <li><b>Localizar a falha:</b> abra DAG Run e Task Instance; registre <code>run_id</code>, task, tentativa e traceback.</li>
   <li><b>Correlacionar:</b> procure o job externo pelo identificador nos logs do BigQuery/GCP e verifique o objeto/manifesto no GCS.</li>
   <li><b>Classificar:</b> transitória, dado inválido, permissão/configuração, limite de serviço ou defeito de código.</li>
   <li><b>Conter:</b> pause novas execuções ou limite concorrência se houver risco de publicação inconsistente.</li>
   <li><b>Corrigir:</b> ajuste a causa; não aumente retries como substituto de diagnóstico.</li>
   <li><b>Recuperar:</b> reexecute a janela lógica afetada após confirmar idempotência e estado de staging.</li>
   <li><b>Validar:</b> reconcilie contagem, soma de valores, duplicidades, freshness e qualidade na tabela Gold.</li>
   <li><b>Encerrar:</b> registre causa-raiz, impacto, duração, ação preventiva e evidências.</li>
  </ol>
 </div>

 <div class="panel">
  <h3>11. Critérios de aceite</h3>
  <ul class="checklist">
   <li>O pipeline não transporta registros completos em XCom.</li>
   <li>Retries estão limitados a falhas transitórias e possuem backoff/timeout.</li>
   <li>Uma reexecução da mesma janela não duplica registros publicados.</li>
   <li>Dados inválidos são rejeitados ou enviados para quarentena com rastreabilidade.</li>
   <li>Logs permitem correlacionar Airflow e jobs externos sem expor segredos.</li>
   <li>Alertas são acionáveis, deduplicados e incluem contexto mínimo.</li>
   <li>Métricas cobrem duração, retries, volume, freshness e qualidade.</li>
   <li>Testes unitários, parsing e estrutura são executados na CI.</li>
   <li>O runbook permite recuperar uma janela sem improvisação.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>12. Exercícios de consolidação</h3>
  <ol>
   <li>A API retorna HTTP 503 por alguns minutos e depois se recupera. Que política de retry você aplicaria e quais limites definiria?</li>
   <li>Uma task grava o arquivo no GCS, mas falha antes de retornar o XCom. Como a reexecução localiza ou recria o artefato sem gerar inconsistência?</li>
   <li>O mesmo <code>order_id</code> chega novamente com <code>updated_at</code> mais recente. Como o <code>MERGE</code> deve tratar esse caso?</li>
   <li>O volume publicado cai 70% em relação à média, mas todas as tasks ficam verdes. Qual controle detecta o problema?</li>
   <li>O callback de falha também falha ao enviar a notificação. Como evitar que isso esconda a falha original ou gere uma tempestade de alertas?</li>
   <li>Quais testes devem bloquear um Pull Request e quais podem rodar apenas em staging?</li>
  </ol>
  <details><summary>Ver gabarito comentado</summary>
   <ol>
    <li>Retry limitado com backoff exponencial, timeout por chamada, respeito a <code>Retry-After</code> quando aplicável e limite total de duração. Não repetir indefinidamente.</li>
    <li>Usar caminho determinístico por janela e manifesto consultável; verificar existência/checksum antes de gravar novamente. O XCom é ponteiro, não estado durável.</li>
    <li>Atualizar somente se o registro de origem for mais recente ou obedecer à regra de precedência definida; deduplicar por chave de negócio.</li>
    <li>Um controle de volume/anomalia e reconciliação, com limite absoluto ou relativo baseado no histórico e no contexto do negócio.</li>
    <li>Isolar o envio no notifier, registrar falha de notificação em log/monitoramento separado, deduplicar por evento e nunca substituir a exceção original.</li>
    <li>PR: lint, testes unitários, parsing e estrutura. Staging: credenciais reais isoladas, integrações GCP, contratos externos e execução ponta a ponta.</li>
   </ol>
  </details>
 </div>

 <div class="panel quiz">
  <h3>13. Quiz — avaliação final do módulo</h3>
  <p>Selecione uma alternativa por questão e confira o resultado.</p>
  <div class="question"><b>1. Qual é a responsabilidade correta do XCom neste pipeline?</b>
   <label><input type="radio" name="q26a" value="a"> Transportar o DataFrame completo entre tasks.</label>
   <label><input type="radio" name="q26a" value="b"> Transportar metadados pequenos, como URI e manifesto.</label>
   <label><input type="radio" name="q26a" value="c"> Substituir o GCS como armazenamento durável.</label>
   <button class="btn" onclick="checkA26('q26a','b','r26a')">Corrigir</button><p class="result" id="r26a"></p>
  </div>
  <div class="question"><b>2. O que torna a publicação segura em retries e backfills?</b>
   <label><input type="radio" name="q26b" value="a"> Usar o horário atual como chave do lote.</label>
   <label><input type="radio" name="q26b" value="b"> Desabilitar todos os retries.</label>
   <label><input type="radio" name="q26b" value="c"> Usar janela lógica, staging controlada e operação idempotente.</label>
   <button class="btn" onclick="checkA26('q26b','c','r26b')">Corrigir</button><p class="result" id="r26b"></p>
  </div>
  <div class="question"><b>3. Qual falha normalmente não deve consumir retries automáticos?</b>
   <label><input type="radio" name="q26c" value="a"> Campo obrigatório ausente no contrato.</label>
   <label><input type="radio" name="q26c" value="b"> Timeout temporário de rede.</label>
   <label><input type="radio" name="q26c" value="c"> HTTP 503 temporário.</label>
   <button class="btn" onclick="checkA26('q26c','a','r26c')">Corrigir</button><p class="result" id="r26c"></p>
  </div>
  <div class="question"><b>4. Onde colocar run_id e order_id para investigação?</b>
   <label><input type="radio" name="q26d" value="a"> Como labels de alta cardinalidade em todas as métricas.</label>
   <label><input type="radio" name="q26d" value="b"> Nos logs estruturados e sistemas de rastreabilidade.</label>
   <label><input type="radio" name="q26d" value="c"> Em nomes de pools do Airflow.</label>
   <button class="btn" onclick="checkA26('q26d','b','r26d')">Corrigir</button><p class="result" id="r26d"></p>
  </div>
  <div class="question"><b>5. Qual é a evidência mais importante do teste de recuperação?</b>
   <label><input type="radio" name="q26e" value="a"> A task terminou verde uma vez.</label>
   <label><input type="radio" name="q26e" value="b"> O número de retries foi igual a zero.</label>
   <label><input type="radio" name="q26e" value="c"> A mesma janela foi reexecutada sem duplicar ou corromper o estado publicado.</label>
   <button class="btn" onclick="checkA26('q26e','c','r26e')">Corrigir</button><p class="result" id="r26e"></p>
  </div>
 </div>

 <div class="panel">
  <h3>Conclusão do Módulo 5</h3>
  <p>Ao concluir esta aula, você fecha o ciclo de confiabilidade: desenha para falhar de forma controlada, torna reexecuções seguras, observa o comportamento real, recebe alertas acionáveis e mantém evidências automatizadas de qualidade. O resultado esperado não é apenas uma DAG que termina verde, mas um pipeline recuperável, auditável e previsível para quem consome os dados.</p>
  <div class="callout"><b>Próximo passo:</b> aplique os critérios de aceite ao projeto integrador Bronze/Silver/Gold e use o runbook como parte da documentação operacional entregue junto com o código.</div>
 </div>
</section>
