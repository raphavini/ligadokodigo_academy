<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula21">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 5 • AULA 21</div>
  <h2>Idempotência e execução segura no Airflow 3.x</h2>
  <p>Construa pipelines que podem ser repetidos, reprocessados e executados em paralelo sem produzir duplicidades ou estados inconsistentes. O foco é transformar retries, backfills e reexecuções em operações previsíveis.</p>
  <div class="lesson-meta"><span>90–110 minutos</span><span>Nível: produção</span><span>Airflow 3.4.1</span><span>BigQuery + Cloud Storage</span></div>
 </div>
 <div class="panel">
  <h3>Objetivos de aprendizagem</h3>
  <ul>
   <li>Definir idempotência no contexto de pipelines e distinguir repetição segura de execução “exactly once”.</li>
   <li>Escolher chaves de negócio e de idempotência estáveis, sem depender do horário real de execução.</li>
   <li>Implementar cargas idempotentes com staging, validação e <code>MERGE</code> no BigQuery.</li>
   <li>Evitar sobrescritas e duplicidades em objetos no Cloud Storage com nomes determinísticos e precondições.</li>
   <li>Tratar concorrência, retries, backfills, dados tardios e efeitos externos.</li>
   <li>Projetar uma DAG Airflow 3.x que separa extração, staging, validação e publicação.</li>
  </ul>
 </div>
 <div class="lesson-section">
  <h3>1. O que significa idempotência?</h3>
  <p>Uma operação é idempotente quando executá-la uma vez ou várias vezes, com a mesma entrada lógica, produz o mesmo estado final observável. Em termos práticos: se uma task falha depois de gravar os dados, o retry não deve inserir tudo novamente nem deixar a tabela parcialmente atualizada.</p>
  <div class="keybox"><b>Regra mental</b><p>Não pergunte apenas “a task pode rodar de novo?”. Pergunte: “se ela rodar de novo para a mesma unidade de trabalho, o estado final continuará correto?”.</p></div>
  <p>Idempotência não significa que o código será executado uma única vez. O Airflow pode executar novamente uma task por retry, clear manual, backfill ou recuperação operacional. O desenho precisa tolerar essas repetições.</p>
  <table class="compare"><thead><tr><th>Comportamento</th><th>Exemplo</th><th>Resultado em uma segunda execução</th></tr></thead><tbody>
   <tr><td>Não idempotente</td><td><code>INSERT</code> cego de todos os registros do dia</td><td>Duplica os registros.</td></tr>
   <tr><td>Idempotente por substituição</td><td>Recriar integralmente a partição de uma data</td><td>O conteúdo da partição permanece igual, se a origem for determinística.</td></tr>
   <tr><td>Idempotente por chave</td><td><code>MERGE</code> usando uma chave de negócio única</td><td>Atualiza ou insere sem criar uma cópia por repetição.</td></tr>
  </tbody></table>
 </div>
 <div class="lesson-section">
  <h3>2. Idempotência não é “exactly once”</h3>
  <p>Em sistemas distribuídos, uma falha pode ocorrer depois que o destino concluiu a gravação, mas antes de o worker receber a confirmação. O orquestrador observa uma falha e tenta novamente, embora o efeito já tenha acontecido. Esse é um dos motivos pelos quais não se deve assumir execução física exatamente uma vez.</p>
  <p>Na prática, uma arquitetura robusta combina entrega que pode ser repetida com operações idempotentes no destino. O objetivo é obter um <em>efeito de negócio</em> equivalente a uma única aplicação, mesmo que existam várias tentativas técnicas.</p>
  <div class="callout"><b>Importante:</b> idempotência depende da fronteira do efeito. Uma task que atualiza uma tabela pode ser idempotente, enquanto o envio de um e-mail, a cobrança de um pagamento ou a criação de um chamado externo pode não ser. Cada efeito precisa de sua própria proteção.</div>
 </div>
 <div class="lesson-section">
  <h3>3. Defina a unidade de trabalho e a chave de idempotência</h3>
  <p>Antes de escrever SQL ou Python, defina o que representa uma unidade lógica de processamento. Em pipelines agendados, geralmente é uma combinação de dataset, intervalo de dados e versão da transformação.</p>
  <pre class="codebox"># Exemplo conceitual de chave determinística
idempotency_key = (
    f"pedidos|{data_interval_start:%Y-%m-%dT%H:%M:%S%z}|"
    f"{data_interval_end:%Y-%m-%dT%H:%M:%S%z}|v3"
)</pre>
  <p>Uma chave útil deve ser estável para a mesma unidade de trabalho, única dentro do escopo definido e reproduzível em retries e backfills. Evite usar <code>datetime.now()</code>, UUID aleatório gerado a cada tentativa ou o número do try como parte da chave principal: esses valores mudam quando a operação é repetida.</p>
  <h4>Exemplos de chaves por cenário</h4>
  <ul>
   <li><b>Ingestão diária:</b> <code>fonte + data_de_referência + versão_do_contrato</code>.</li>
   <li><b>Evento:</b> identificador imutável do evento fornecido pela origem.</li>
   <li><b>Snapshot:</b> <code>entidade + data_do_snapshot</code>.</li>
   <li><b>Arquivo:</b> caminho lógico do objeto + geração/checksum da origem, conforme o contrato de ingestão.</li>
  </ul>
  <p>Não confunda <code>run_id</code> do Airflow com chave de negócio. Um novo DAG Run para o mesmo intervalo pode ter outro identificador. O <code>run_id</code> é excelente para rastreabilidade; a unidade de dados deve ser definida pelo intervalo e pela regra do produto.</p>
 </div>
 <div class="lesson-section">
  <h3>4. Padrões de escrita idempotente no BigQuery</h3>
  <h4>4.1 Staging + validação + MERGE</h4>
  <p>Um padrão seguro é carregar os dados em uma tabela de staging identificada pela unidade lógica, validar contagens, schema e unicidade, e só então aplicar a mudança na tabela final. O <code>MERGE</code> usa uma chave de negócio para atualizar registros existentes e inserir os novos.</p>
  <pre class="codebox">MERGE `meu_projeto.dw.pedidos` AS T
USING (
  SELECT *
  FROM `meu_projeto.staging.pedidos_dia`
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY pedido_id
    ORDER BY atualizado_em DESC
  ) = 1
) AS S
ON T.pedido_id = S.pedido_id
WHEN MATCHED AND S.atualizado_em >= T.atualizado_em THEN
  UPDATE SET
    status = S.status,
    valor = S.valor,
    atualizado_em = S.atualizado_em
WHEN NOT MATCHED THEN
  INSERT (pedido_id, status, valor, atualizado_em)
  VALUES (S.pedido_id, S.status, S.valor, S.atualizado_em);</pre>
  <p>O exemplo pressupõe que <code>pedido_id</code> identifica o pedido e que <code>atualizado_em</code> define a precedência da versão. A deduplicação do staging é essencial: múltiplas linhas de origem para a mesma chave podem tornar o <code>MERGE</code> ambíguo ou inválido. Defina também como tratar exclusões, eventos fora de ordem e empates de timestamp.</p>
  <h4>4.2 Substituição controlada de partição</h4>
  <p>Para fatos diários em que a origem permite reconstruir todo o dia, outra estratégia é substituir apenas a partição correspondente. A repetição reescreve a mesma partição, em vez de acrescentar linhas. Isso é seguro somente quando o conjunto de entrada da partição está completo e a operação de publicação é controlada.</p>
  <pre class="codebox">-- Exemplo ilustrativo: substituir uma partição diária
BEGIN TRANSACTION;
DELETE FROM `meu_projeto.dw.eventos`
WHERE data_evento = DATE '2026-12-15';

INSERT INTO `meu_projeto.dw.eventos`
  (evento_id, data_evento, tipo, valor)
SELECT evento_id, data_evento, tipo, valor
FROM `meu_projeto.staging.eventos_20261215`;
COMMIT TRANSACTION;</pre>
  <p>Transações multi-statement do BigQuery ajudam a agrupar mudanças compatíveis, mas não tornam automaticamente idempotente uma lógica incorreta. Valide a origem antes da publicação e trate falha/rollback. Para tabelas grandes, avalie custo, particionamento, concorrência e limites do BigQuery.</p>
  <div class="keybox"><b>Escolha do padrão</b><p>Use <code>MERGE</code> quando precisa reconciliar registros por chave. Use substituição de partição quando consegue reconstruir integralmente uma partição e deseja um resultado determinístico para aquele período.</p></div>
 </div>
 <div class="lesson-section">
  <h3>5. Cloud Storage: nomes determinísticos e precondições</h3>
  <p>Gravar sempre em um caminho determinístico, como <code>gs://bucket/raw/pedidos/data=2026-12-15/parte-000.parquet</code>, facilita a repetição, mas não basta: uma segunda gravação pode sobrescrever um objeto válido ou concorrer com outra execução.</p>
  <ul>
   <li>Use caminhos que expressem dataset, data lógica e partição, não o horário do worker.</li>
   <li>Prefira escrita em staging e publicação posterior, mantendo a saída anterior disponível até a validação.</li>
   <li>Quando a operação exigir criação apenas se o objeto não existir, use precondições de geração, como <code>if_generation_match=0</code> na API de objetos do Cloud Storage.</li>
   <li>Para substituição condicional, compare a geração esperada do objeto e trate conflito como concorrência, não como sucesso silencioso.</li>
   <li>Registre checksum, geração, tamanho e unidade de trabalho para auditoria.</li>
  </ul>
  <p>Precondições evitam algumas corridas e sobrescritas acidentais, mas não substituem a estratégia de publicação. Se duas execuções legítimas precisarem atualizar o mesmo destino, defina quem vence e como o conflito será resolvido.</p>
 </div>
 <div class="lesson-section">
  <h3>6. Concorrência, retries e backfills</h3>
  <p>Retries e backfills são situações normais de operação. A idempotência precisa sobreviver também a duas execuções simultâneas para o mesmo intervalo. Se duas tasks fazem “verificar se existe e depois inserir”, ambas podem observar ausência e inserir ao mesmo tempo. Isso é uma condição de corrida.</p>
  <p>Prefira garantias atômicas no destino: chave única quando disponível, <code>MERGE</code>, transação, compare-and-swap por geração, lock com expiração ou mecanismo de deduplicação. Um simples <code>if not exists</code> na aplicação não é proteção suficiente contra concorrência.</p>
  <h4>Configurações do Airflow que ajudam, mas não resolvem sozinhas</h4>
  <ul>
   <li><code>max_active_runs</code> limita DAG Runs simultâneos daquela DAG.</li>
   <li><code>max_active_tasks</code> limita tasks ativas simultaneamente por DAG.</li>
   <li><code>pool</code> controla concorrência sobre um recurso compartilhado entre tasks.</li>
   <li><code>depends_on_past</code> impõe dependência em relação à instância anterior da mesma task; use apenas quando a regra temporal realmente exigir.</li>
  </ul>
  <p>Esses controles reduzem concorrência, mas não são uma garantia global de unicidade: outras DAGs, serviços ou usuários podem escrever no mesmo destino. A integridade deve ser protegida no sistema que mantém o dado.</p>
 </div>
 <div class="lesson-section">
  <h3>7. Dados tardios e reprocessamento</h3>
  <p>Dados podem chegar depois do fechamento do dia. Defina uma política explícita: janela de tolerância, reprocessamento de partições recentes, atualização incremental por watermark ou reconciliação periódica. A política deve ser compatível com a capacidade de reconstrução da origem.</p>
  <ul>
   <li><b>Janela móvel:</b> reprocessar os últimos N dias para capturar atrasos conhecidos.</li>
   <li><b>Watermark:</b> avançar o ponto de leitura com margem de atraso e persistir o progresso de forma transacional.</li>
   <li><b>Correção por chave:</b> aplicar eventos tardios via <code>MERGE</code> e regra de ordenação determinística.</li>
   <li><b>Reconciliação:</b> comparar totais ou hashes agregados entre origem e destino para encontrar divergências.</li>
  </ul>
  <p>Não use a data de execução como substituta da data do evento. Armazene separadamente o tempo de negócio (quando ocorreu), o tempo de ingestão (quando chegou) e o tempo de processamento (quando foi tratado).</p>
 </div>
 <div class="lesson-section">
  <h3>8. Exemplo de DAG no Airflow 3.4.1</h3>
  <p>O exemplo abaixo demonstra a estrutura: a unidade de trabalho vem do intervalo lógico; staging é produzido de forma determinística; a publicação aplica um <code>MERGE</code>. O código é ilustrativo: configure o provider do Google, credenciais por conexão/Workload Identity e nomes reais do projeto e dataset no ambiente.</p>
  <pre class="codebox">from datetime import datetime, timezone

from airflow.sdk import dag, task


@dag(
    dag_id="aula21_pedidos_idempotentes",
    schedule="0 4 * * *",
    start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    max_active_runs=1,
    tags=["aula21", "idempotencia", "bigquery"],
)
def pedidos_idempotentes():
    @task
    def preparar_unidade(data_interval_start=None, data_interval_end=None):
        # O intervalo lógico, não o horário do worker, identifica o lote.
        inicio = data_interval_start.isoformat()
        fim = data_interval_end.isoformat()
        return {
            "inicio": inicio,
            "fim": fim,
            "lote": f"pedidos_{data_interval_start:%Y%m%d}",
        }

    @task
    def carregar_staging(unidade: dict):
        # Aqui: extrair a origem e gravar em staging determinístico.
        # A implementação real deve validar schema e deduplicar pedido_id.
        print(f"Preparar staging do lote {unidade['lote']}")
        return unidade

    @task
    def validar_staging(unidade: dict):
        # Aqui: verificar contagem, chaves nulas/duplicadas e qualidade.
        # Falhar antes de tocar a tabela final se a validação não passar.
        print(f"Validar staging de {unidade['lote']}")
        return unidade

    @task
    def publicar_merge(unidade: dict):
        # Executar MERGE parametrizado no BigQuery.
        # A chave de negócio (pedido_id) torna a publicação repetível.
        print(f"Publicar lote {unidade['lote']} de forma idempotente")

    unidade = preparar_unidade()
    staging = carregar_staging(unidade)
    validado = validar_staging(staging)
    publicar_merge(validado)


pedidos_idempotentes()</pre>
  <p><b>Por que o exemplo é seguro como arquitetura?</b> Porque explicita a unidade lógica e separa staging, validação e publicação. A segurança efetiva depende da implementação das três tasks: o staging deve ser determinístico ou isolado por lote, a validação deve impedir publicação incompleta e o <code>MERGE</code> deve ter chave e regra de precedência bem definidas.</p>
 </div>
 <div class="lesson-section">
  <h3>9. Efeitos externos: APIs, e-mails e pagamentos</h3>
  <p>Para uma API que aceita chave de idempotência, envie sempre a mesma chave para a mesma operação lógica. Armazene a chave e a resposta associada para que um retry recupere o resultado anterior em vez de criar um novo efeito. Se o serviço não oferecer esse recurso, implemente uma tabela de controle/outbox e um processo de reconciliação; reconheça que não é possível garantir atomicidade entre dois sistemas independentes apenas com uma task do Airflow.</p>
  <p>Para notificações, considere separar o processamento de dados do envio. Grave primeiro um registro de evento a notificar com identificador único e status; um dispatcher envia e atualiza o status, com política de deduplicação. Para ações financeiras, use os mecanismos idempotentes oficiais do provedor e nunca dependa somente do retry do Airflow.</p>
 </div>
 <div class="lesson-section">
  <h3>10. Laboratório: tornar uma carga diária repetível</h3>
  <p><b>Cenário:</b> uma API fornece pedidos por data. O pipeline grava no BigQuery. Uma falha pode acontecer depois da gravação e antes de a task terminar. O objetivo é repetir o mesmo intervalo sem duplicar pedidos.</p>
  <ol>
   <li>Defina a unidade lógica como o intervalo diário do Airflow e crie um identificador determinístico do lote.</li>
   <li>Extraia os pedidos e grave-os em staging, com metadados do lote e da origem.</li>
   <li>Valide schema, contagem, <code>pedido_id</code> não nulo e unicidade por chave.</li>
   <li>Execute o <code>MERGE</code> na tabela final, com regra explícita para atualização de registros existentes.</li>
   <li>Force uma falha simulada depois do commit e execute novamente a mesma unidade de trabalho.</li>
   <li>Compare contagem, soma de valores e número de chaves distintas antes e depois do retry.</li>
   <li>Repita o teste com um backfill do mesmo dia e, depois, com dois lotes concorrentes.</li>
  </ol>
  <div class="lab"><b>Critério de aceite</b><p>Após retry e backfill, a tabela final deve conter uma única linha vigente por <code>pedido_id</code>, sem perda de atualizações mais recentes. As métricas de reconciliação devem permanecer consistentes e cada execução deve ser rastreável pelo lote.</p></div>
 </div>
 <div class="lesson-section">
  <h3>11. Checklist de produção</h3>
  <ul class="checklist">
   <li>Defini a unidade lógica de processamento e uma chave determinística.</li>
   <li>Separei o identificador técnico do DAG Run da chave de negócio.</li>
   <li>Escolhi entre MERGE por chave e substituição controlada de partição.</li>
   <li>Deduplicatei a origem e defini precedência para eventos fora de ordem.</li>
   <li>Valido staging antes de publicar dados finais.</li>
   <li>Protegi gravações concorrentes com garantias atômicas no destino.</li>
   <li>Defini como lidar com dados tardios, exclusões e reprocessamentos.</li>
   <li>Para APIs externas, uso chave idempotente ou mecanismo de reconciliação.</li>
   <li>Tenho métricas para linhas lidas, inseridas, atualizadas, rejeitadas e duplicadas.</li>
   <li>Testei retry após commit, backfill e concorrência.</li>
  </ul>
 </div>
 <div class="lesson-section">
  <h3>12. Verificação de aprendizagem</h3>
  <div class="quiz">
   <p><b>1. Uma task faz INSERT de todos os registros de um dia. Ela falha depois do commit e o Airflow executa retry. Qual é o risco principal?</b></p>
   <label><input type="radio" name="q21a" value="a"> O Airflow altera o data interval automaticamente.</label><br>
   <label><input type="radio" name="q21a" value="b"> Os mesmos registros podem ser inseridos novamente, gerando duplicidade.</label><br>
   <label><input type="radio" name="q21a" value="c"> O BigQuery impede qualquer duplicidade por padrão.</label><br>
   <button class="btn alt" onclick="checkQuiz('q21a','b','q21af')">Verificar resposta</button><p id="q21af" aria-live="polite"></p>
  </div>
  <div class="quiz">
   <p><b>2. Qual é a melhor chave para repetir com segurança o processamento de um dia?</b></p>
   <label><input type="radio" name="q21b" value="a"> Um UUID novo gerado a cada tentativa.</label><br>
   <label><input type="radio" name="q21b" value="b"> O horário atual do worker.</label><br>
   <label><input type="radio" name="q21b" value="c"> Dataset + intervalo lógico + versão da transformação.</label><br>
   <button class="btn alt" onclick="checkQuiz('q21b','c','q21bf')">Verificar resposta</button><p id="q21bf" aria-live="polite"></p>
  </div>
  <div class="quiz">
   <p><b>3. Limitar <code>max_active_runs=1</code> garante que nenhuma outra DAG ou serviço escreva na mesma tabela ao mesmo tempo?</b></p>
   <label><input type="radio" name="q21c" value="a"> Sim, é uma trava global do BigQuery.</label><br>
   <label><input type="radio" name="q21c" value="b"> Não. É um limite por DAG; a integridade precisa ser protegida também no destino.</label><br>
   <label><input type="radio" name="q21c" value="c"> Sim, desde que existam retries.</label><br>
   <button class="btn alt" onclick="checkQuiz('q21c','b','q21cf')">Verificar resposta</button><p id="q21cf" aria-live="polite"></p>
  </div>
 </div>
 <div class="panel">
  <h3>Resumo da Aula 21</h3>
  <p>Idempotência é o que permite operar pipelines com retries, backfills e recuperação sem transformar cada repetição em duplicidade. Defina a unidade de trabalho com base no intervalo lógico, use chaves estáveis, grave em staging, valide antes de publicar e proteja o destino com operações atômicas como <code>MERGE</code>, transações ou precondições. Limites de concorrência do Airflow ajudam, mas não substituem a integridade no sistema de destino.</p>
  <p><b>Referências oficiais:</b></p>
  <ul>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/dag-run.html" target="_blank" rel="noopener">DAG Runs, data intervals e execução — Airflow 3.4.1</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/tasks.html" target="_blank" rel="noopener">Tasks, retries e estados — Airflow 3.4.1</a></li>
   <li><a href="https://cloud.google.com/bigquery/docs/reference/standard-sql/dml-syntax#merge_statement" target="_blank" rel="noopener">MERGE statement — BigQuery</a></li>
   <li><a href="https://cloud.google.com/bigquery/docs/transactions" target="_blank" rel="noopener">Transactions — BigQuery</a></li>
   <li><a href="https://cloud.google.com/storage/docs/request-preconditions" target="_blank" rel="noopener">Request preconditions — Cloud Storage</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow-providers-google/stable/operators/cloud/bigquery.html" target="_blank" rel="noopener">Google Cloud BigQuery operators — Airflow provider</a></li>
  </ul>
  <p class="muted">Validação desta entrega: estrutura HTML, IDs, JavaScript e sintaxe dos exemplos Python foram verificados. Os trechos SQL são exemplos didáticos e devem ser adaptados ao schema e às regras de negócio. A DAG é estrutural e contém pontos de implementação indicados em comentários; não foi executada em um ambiente Airflow/Google Cloud real.</p>
 </div>
</section>
