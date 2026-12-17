<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula29">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 6 • AULA 29 • SEGREDOS E CONFIGURAÇÃO</div>
  <h2>Connections, Variables e gerenciamento de Secrets</h2>
  <p>Aprenda a separar configuração de credenciais, entender a resolução de Connections e Variables, integrar um Secrets Backend e proteger segredos usados por DAGs e serviços externos. O objetivo é que nenhum token, senha ou chave precise ficar no código-fonte, em imagens ou em arquivos versionados.</p>
  <div class="lesson-meta"><span>100–120 minutos</span><span>Nível: intermediário/avançado</span><span>Airflow 3.4.1</span><span>Laboratório GCP</span></div>
 </div>

 <div class="panel">
  <h3>Objetivos de aprendizagem</h3>
  <ul>
   <li>Diferenciar Connections, Variables, environment variables e Secrets Backends.</li>
   <li>Entender a ordem de resolução e os riscos de nomes duplicados entre backends.</li>
   <li>Armazenar credenciais fora do metadata database e do código.</li>
   <li>Configurar um Secrets Backend e compreender prefixos e separadores de nomes.</li>
   <li>Integrar Airflow ao Google Cloud Secret Manager com identidade de workload.</li>
   <li>Evitar exposição de segredos em logs, templates, XCom, exceções e interfaces.</li>
   <li>Planejar rotação, versionamento, auditoria e recuperação de credenciais.</li>
   <li>Testar a resolução de segredos com permissões mínimas.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>1. Configuração não é segredo</h3>
  <p>Um pipeline precisa de parâmetros operacionais e de credenciais. Misturar essas duas categorias dificulta governança e aumenta o risco de vazamento.</p>
  <table>
   <thead><tr><th>Categoria</th><th>Exemplos</th><th>Armazenamento indicado</th></tr></thead>
   <tbody>
    <tr><td>Configuração não sensível</td><td>Nome do dataset, região, tamanho de lote, feature flag.</td><td>Airflow Variable, configuração da implantação ou arquivo de configuração não secreto.</td></tr>
    <tr><td>Credencial</td><td>Senha, token, API key, certificado, chave privada.</td><td>Secrets Backend ou serviço de secrets externo.</td></tr>
    <tr><td>Identidade de workload</td><td>Identidade que permite acessar GCS ou BigQuery.</td><td>IAM / Workload Identity, sem chave persistente sempre que possível.</td></tr>
    <tr><td>Metadado de execução</td><td>URI de arquivo, job_id, checksum, contagem.</td><td>XCom ou armazenamento operacional adequado, sem segredos.</td></tr>
   </tbody>
  </table>
  <div class="callout"><b>Regra prática:</b> Variables são parâmetros de configuração, não um cofre de segredos. Connections organizam informações de conexão, mas a credencial armazenada nelas precisa estar protegida. Para segredos críticos, prefira um Secrets Backend com política de acesso própria.</div>
 </div>

 <div class="panel">
  <h3>2. Connections: representar integrações</h3>
  <p>Uma Connection representa os dados necessários para um hook ou integração acessar um sistema externo. Dependendo do provider, pode conter conn_id, tipo, host, schema, login, senha, porta e campos extras.</p>
  <h4>Exemplo conceitual de Connection</h4>
  <pre><code>Connection ID: warehouse_gcp
Connection Type: Google Cloud
Project ID: analytics-prod
Location: southamerica-east1
Authentication: Application Default Credentials
Keyfile JSON: (não armazenar chave persistente se ADC/Workload Identity estiver disponível)</code></pre>
  <p>O formato e os campos reais dependem do provider. Para GCP, prefira Application Default Credentials e identidade de workload gerenciada em vez de uma chave JSON de service account armazenada em uma Connection.</p>
  <h4>Uso a partir de um hook</h4>
  <pre><code>from airflow.providers.google.cloud.hooks.bigquery import BigQueryHook

def run_query():
    hook = BigQueryHook(
        gcp_conn_id="google_cloud_default",
        use_legacy_sql=False,
    )
    client = hook.get_client()
    query_job = client.query(
        "SELECT CURRENT_DATE() AS execution_date"
    )
    rows = list(query_job.result())
    return len(rows)</code></pre>
  <p class="note">O exemplo é ilustrativo e requer o provider Google instalado e uma Connection/identidade válida. O hook resolve a autenticação segundo a configuração da Connection e do ambiente. Em produção, valide o projeto, localização, escopos e permissões IAM.</p>
  <h4>Boas práticas</h4>
  <ul>
   <li>Use IDs estáveis e descritivos, como <code>sales_api</code> ou <code>google_cloud_default</code>.</li>
   <li>Não crie uma Connection diferente por execução ou por registro processado.</li>
   <li>Não imprima objetos Connection nem seus campos em logs.</li>
   <li>Não coloque tokens no campo <code>extra</code> se puder usar um Secrets Backend.</li>
   <li>Limite quem pode criar, alterar, testar e visualizar Connections.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>3. Variables: parâmetros operacionais</h3>
  <p>Variables armazenam valores globais ou compartilhados que podem ser lidos por tasks e templates. São úteis para configuração dinâmica, mas não devem virar um substituto informal de Secret Manager.</p>
  <h4>Leitura dentro de uma task</h4>
  <pre><code>from airflow.sdk import Variable

def load_configuration():
    batch_size = int(
        Variable.get("sales_batch_size", default="5000")
    )
    target_dataset = Variable.get("sales_target_dataset")
    return {
        "batch_size": batch_size,
        "target_dataset": target_dataset,
    }</code></pre>
  <p>Faça leituras durante a execução da task, não no topo do arquivo da DAG. Ler Variables durante o parsing pode aumentar chamadas ao metadata database ou ao backend externo e tornar o Scheduler/DAG Processor dependente de serviços de configuração.</p>
  <h4>Quando usar Variable e quando não usar</h4>
  <table>
   <thead><tr><th>Use Variable</th><th>Evite Variable</th></tr></thead>
   <tbody>
    <tr><td>Parâmetros pequenos e não sensíveis.</td><td>Senhas, tokens, API keys ou private keys.</td></tr>
    <tr><td>Configuração compartilhada entre DAGs.</td><td>Dados de negócio volumosos ou tabelas de referência extensas.</td></tr>
    <tr><td>Valores operacionais que precisam mudar sem alterar o código.</td><td>Estado de processamento, checkpoints complexos ou payloads de execução.</td></tr>
   </tbody>
  </table>
 </div>

 <div class="panel">
  <h3>4. Como o Airflow resolve Connections e Variables</h3>
  <p>O Airflow pode consultar um Secrets Backend customizado, variáveis de ambiente e o metadata database. A ordem importa porque fontes com o mesmo identificador podem produzir valores diferentes.</p>
  <div class="diagram">
   <div class="diagram-row"><span class="node">Consulta por conn_id / key</span><span class="arrow">→</span><span class="node">Custom Secrets Backend</span></div>
   <div class="diagram-row"><span class="arrow">↓ não encontrado</span></div>
   <div class="diagram-row"><span class="node">Environment Variables</span><span class="arrow">→</span><span class="node">Metadata DB</span></div>
  </div>
  <p>Para Connections e Variables, a busca começa no backend customizado, depois considera o backend de variáveis de ambiente e, por fim, o metastore. O backend de ambiente é uma fonte de leitura; não é um mecanismo geral para gravar valores pela UI.</p>
  <div class="callout"><b>Perigo de shadowing:</b> se a mesma Connection ou Variable existir no Secrets Backend e no metadata database, a fonte de maior prioridade vence na leitura. Um operador pode alterar o valor na UI e continuar vendo o valor antigo vindo do backend externo. Evite duplicidade de nomes e documente a fonte autoritativa.</div>
  <h4>Convenções de environment variables</h4>
  <pre><code># Connection ID: sales_api
AIRFLOW_CONN_SALES_API='{"conn_type":"http","host":"https://api.example.com"}'

# Variable key: sales_batch_size
AIRFLOW_VAR_SALES_BATCH_SIZE=5000</code></pre>
  <p class="note">Os exemplos ilustram a convenção de nomes. Proteja os ambientes de execução e evite passar segredos em argumentos de processos, manifests ou logs. Environment variables podem ser expostas por ferramentas de diagnóstico, dumps de processo ou configuração de container.</p>
 </div>

 <div class="panel">
  <h3>5. Secrets Backend: separar o cofre do Airflow</h3>
  <p>Um Secrets Backend permite que o Airflow consulte credenciais em um sistema externo. Isso reduz a necessidade de armazenar segredos no metadata database e permite aproveitar IAM, auditoria, versionamento e rotação oferecidos pelo serviço de secrets.</p>
  <h4>Fluxo de resolução</h4>
  <ol>
   <li>A task solicita uma Connection ou Variable pelo identificador.</li>
   <li>O Airflow consulta o backend configurado.</li>
   <li>O backend usa a identidade e a configuração disponíveis ao processo.</li>
   <li>O serviço externo retorna o valor autorizado.</li>
   <li>O hook utiliza a credencial sem que o código precise conhecer o mecanismo de armazenamento.</li>
  </ol>
  <h4>Configuração geral</h4>
  <pre><code>[secrets]
backend = caminho.completo.para.SecretsBackend
backend_kwargs = {"parametro": "valor"}</code></pre>
  <p>O caminho e os parâmetros dependem do backend. A configuração deve ser distribuída de forma consistente a todos os componentes que precisam resolver Connections ou Variables. Não inclua valores secretos diretamente em <code>backend_kwargs</code>; coloque referências, prefixos, projetos e parâmetros não sensíveis.</p>
  <h4>Prefixos e nomes</h4>
  <p>Backends costumam usar prefixos diferentes para Connections, Variables e Configurations. Defina convenções estáveis, por exemplo:</p>
  <pre><code>connections_prefix = "airflow/connections"
variables_prefix   = "airflow/variables"
config_prefix      = "airflow/config"</code></pre>
  <p>O nome final do segredo depende do backend e de seu separador. Antes de criar os secrets, consulte a documentação do backend escolhido e valide exatamente como <code>conn_id</code> e chave de Variable são convertidos em nomes externos.</p>
 </div>

 <div class="panel">
  <h3>6. Google Cloud Secret Manager com Airflow</h3>
  <p>Para workloads no Google Cloud, o provider Google oferece integração com Secret Manager. A identidade do processo Airflow precisa ter permissão para acessar apenas os secrets necessários. Em ambientes gerenciados, como Cloud Composer, confirme as instruções específicas do serviço e a identidade usada pelos componentes.</p>
  <h4>Provider e classe de backend</h4>
  <pre><code># Instale uma versão do provider Google
# compatível com a versão do Airflow em uso.
pip install apache-airflow-providers-google

# Backend fornecido pelo provider Google:
airflow.providers.google.cloud.secrets.secret_manager.CloudSecretManagerBackend</code></pre>
  <p class="note">Não instale providers sem constraints ou sem validar compatibilidade com Airflow 3.4.1. Em produção, fixe a versão testada do provider no arquivo de dependências e use o constraints file recomendado para a versão do Airflow.</p>
  <h4>Exemplo de configuração</h4>
  <pre><code>[secrets]
backend = airflow.providers.google.cloud.secrets.secret_manager.CloudSecretManagerBackend
backend_kwargs = {
  "project_id": "meu-projeto-seguranca",
  "connections_prefix": "airflow-connections",
  "variables_prefix": "airflow-variables",
  "config_prefix": "airflow-config",
  " sep": "-"
}</code></pre>
  <p class="note">Revise a grafia e os nomes dos argumentos na documentação da versão instalada do provider. O exemplo acima é um modelo de configuração didático; não o copie sem validar a assinatura do backend. A configuração real pode ser fornecida por variável de ambiente e deve usar JSON válido em <code>AIRFLOW__SECRETS__BACKEND_KWARGS</code>.</p>
  <h4>Princípio de IAM</h4>
  <ul>
   <li>Conceda <code>roles/secretmanager.secretAccessor</code> somente às identidades que precisam ler secrets.</li>
   <li>Evite conceder o papel no projeto inteiro quando for possível conceder acesso no recurso individual.</li>
   <li>Separe secrets de desenvolvimento, homologação e produção.</li>
   <li>Não conceda permissão de administração de secrets ao Worker apenas porque ele precisa ler um token específico.</li>
   <li>Use auditoria de acesso e monitore leituras inesperadas.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>7. Identidade de workload: prefira credenciais gerenciadas</h3>
  <p>Nem todo acesso GCP precisa de um segredo. Quando o workload roda em infraestrutura Google Cloud, ADC e Workload Identity podem fornecer credenciais temporárias associadas à identidade do serviço. Isso evita distribuir arquivos JSON de service account com chaves de longa duração.</p>
  <table>
   <thead><tr><th>Abordagem</th><th>Risco / benefício</th><th>Recomendação</th></tr></thead>
   <tbody>
    <tr><td>Chave JSON persistente</td><td>Material copiável, difícil de controlar e com risco de vazamento.</td><td>Evitar sempre que houver alternativa gerenciada.</td></tr>
    <tr><td>ADC em ambiente Google Cloud</td><td>Usa credenciais disponíveis ao ambiente e identidade vinculada.</td><td>Preferir para workloads suportados.</td></tr>
    <tr><td>Workload Identity Federation</td><td>Troca identidade externa por credenciais temporárias no Google Cloud.</td><td>Preferir em cenários compatíveis fora do GCP ou entre plataformas.</td></tr>
    <tr><td>Secret Manager</td><td>Armazena segredos que realmente precisam existir, como token de API externa.</td><td>Usar com IAM mínimo, auditoria e rotação.</td></tr>
   </tbody>
  </table>
  <div class="callout"><b>Distinção essencial:</b> Secret Manager armazena segredos; Workload Identity/ADC fornece identidade para autenticação. Não crie um secret contendo uma chave de service account se a aplicação pode obter credenciais temporárias por identidade de workload.</div>
 </div>

 <div class="panel">
  <h3>8. Proteção contra vazamentos</h3>
  <p>O segredo pode escapar mesmo quando o armazenamento é correto. Considere o caminho completo: leitura, uso, erro, log, XCom, template, UI, observabilidade e suporte operacional.</p>
  <ul>
   <li><b>Logs:</b> não imprima Connection, Variable sensível, token, cabeçalho Authorization ou resposta completa de autenticação.</li>
   <li><b>Exceções:</b> sanitize mensagens de bibliotecas que podem incluir URL com usuário/senha ou headers.</li>
   <li><b>XCom:</b> nunca transporte credenciais; passe apenas metadados e referências.</li>
   <li><b>Templates:</b> não renderize tokens em campos visíveis ou argumentos que apareçam na UI.</li>
   <li><b>Repositórios:</b> habilite secret scanning e bloqueie commits com padrões de credenciais.</li>
   <li><b>Imagens:</b> não use <code>ARG</code>, <code>ENV</code> ou arquivos copiados para embutir chaves permanentes em imagens.</li>
   <li><b>Diagnóstico:</b> evite dumps de ambiente e comandos que imprimam todas as configurações.</li>
   <li><b>Suporte:</b> remova segredos de screenshots, tickets, traces e relatórios de incidentes.</li>
  </ul>
  <h4>Exemplo de log seguro</h4>
  <pre><code>logger.info(
    "external_api_request_completed",
    extra={
        "connection_id": "sales_api",
        "http_status": 200,
        "request_id": request_id,
        "record_count": len(records),
    },
)</code></pre>
  <p>Registre o identificador da Connection, o status e um request_id de correlação; não registre o token nem o objeto de autenticação.</p>
 </div>

 <div class="panel">
  <h3>9. Rotação, versionamento e continuidade</h3>
  <p>Segredos não são permanentes. Cada credencial precisa de proprietário, finalidade, escopo, prazo, mecanismo de rotação e plano de resposta em caso de vazamento.</p>
  <ol>
   <li>Inventarie credenciais e identifique quem as utiliza.</li>
   <li>Prefira credenciais temporárias e identidades gerenciadas.</li>
   <li>Defina versões e política de ativação do secret no serviço externo.</li>
   <li>Planeje a troca no sistema de origem e no consumidor, evitando janela de indisponibilidade.</li>
   <li>Teste a nova versão com workload de homologação e permissões mínimas.</li>
   <li>Ative a nova credencial e monitore erros de autenticação.</li>
   <li>Revogue a versão antiga após confirmar a migração.</li>
   <li>Em vazamento, revogue imediatamente, investigue uso e avalie impacto nos dados e serviços.</li>
  </ol>
  <p class="note">Rotação de secret no cofre não atualiza automaticamente uma sessão já aberta ou uma conexão que manteve credenciais em memória. Entenda o ciclo de vida do processo, do provider e do cliente externo.</p>
 </div>

 <div class="panel">
  <h3>10. Laboratório guiado — Secret Manager e uma API externa</h3>
  <div class="lesson-meta"><span>Tempo sugerido: 55–70 min</span><span>Entrega: desenho + teste de leitura</span></div>
  <h4>Cenário</h4>
  <p>Uma DAG consulta uma API de vendas que exige token. O token não pode estar no código, em Variables, no repositório ou no log. O pipeline roda em GCP e precisa buscar a credencial de forma controlada.</p>
  <h4>Parte A — preparar o secret</h4>
  <ol>
   <li>Crie um secret específico para o token da API, por exemplo <code>airflow-connections-sales_api</code>, de acordo com a convenção de nomes validada no backend.</li>
   <li>Armazene o valor em uma versão do Secret Manager.</li>
   <li>Não inclua o valor real em comandos de shell que possam ficar no histórico, em screenshots ou em logs de CI.</li>
   <li>Registre o proprietário, finalidade, ambiente e política de rotação.</li>
  </ol>
  <h4>Parte B — configurar o backend</h4>
  <ol>
   <li>Instale o provider Google compatível com Airflow 3.4.1.</li>
   <li>Configure a classe do Cloud Secret Manager Backend e os prefixos escolhidos.</li>
   <li>Configure o projeto e a identidade de workload, sem chave JSON persistente.</li>
   <li>Distribua a configuração aos componentes que precisam resolver a Connection.</li>
   <li>Conceda acesso somente ao secret necessário.</li>
  </ol>
  <h4>Parte C — consumir sem revelar</h4>
  <pre><code>from airflow.providers.http.hooks.http import HttpHook

def fetch_sales():
    hook = HttpHook(
        method="GET",
        http_conn_id="sales_api",
    )
    response = hook.run(
        endpoint="/v1/sales",
        headers={"Accept": "application/json"},
    )
    response.raise_for_status()
    return response.json()</code></pre>
  <p class="note">O hook HTTP lê a Connection identificada por <code>sales_api</code>. O token e o formato de autenticação precisam estar definidos na Connection/secret de acordo com o provider e a API. O exemplo não define o esquema específico do header porque isso depende do contrato da API.</p>
  <h4>Parte D — validar e auditar</h4>
  <ol>
   <li>Confirme que a task consegue acessar a API com a identidade esperada.</li>
   <li>Confirme que a task não consegue ler secrets de outros ambientes ou aplicações.</li>
   <li>Revise logs, exceções e XCom para verificar ausência de tokens.</li>
   <li>Revogue temporariamente a permissão de leitura e confirme falha controlada, sem fallback silencioso para credencial antiga no metastore.</li>
   <li>Restaure a permissão e documente a evidência.</li>
  </ol>
  <div class="callout"><b>Critério de sucesso:</b> a DAG acessa a API sem credencial no código e sem vazamento nos logs; a identidade tem acesso somente ao secret requerido; e a origem autoritativa do segredo está documentada.</div>
 </div>

 <div class="panel">
  <h3>11. Exercícios de consolidação</h3>
  <ol>
   <li>Quando você escolheria Variable, Connection ou Secret Manager?</li>
   <li>Uma Connection existe no Secret Manager e também no metadata database com o mesmo ID. Qual valor o Airflow tende a resolver e por quê?</li>
   <li>Por que ler Variable no topo do arquivo da DAG é uma prática ruim?</li>
   <li>Uma task precisa acessar BigQuery e GCS no GCP. Por que ADC/Workload Identity pode ser melhor que armazenar uma chave JSON?</li>
   <li>Quais caminhos de vazamento precisam ser verificados além do código-fonte?</li>
   <li>O que precisa acontecer depois que um token de API é comprometido?</li>
  </ol>
  <details><summary>Ver gabarito comentado</summary>
   <ol>
    <li>Variable para configuração não sensível; Connection para representar integração e seus parâmetros; Secret Manager para segredos que precisam de armazenamento e governança externos.</li>
    <li>O backend customizado tem prioridade sobre o metastore; portanto, o valor externo tende a prevalecer. Isso pode causar shadowing e divergência com a UI.</li>
    <li>Porque parsing ocorre com frequência e deve ser leve; chamadas ao backend durante parsing aumentam latência, carga e dependência externa do DAG Processor.</li>
    <li>Porque credenciais temporárias e gerenciadas reduzem distribuição e rotação manual de chaves de longa duração.</li>
    <li>Logs, exceptions, XCom, templates, UI, variáveis de ambiente, imagens, CI, tickets e ferramentas de diagnóstico.</li>
    <li>Revogar/rotacionar o token, avaliar uso indevido, revisar logs e auditoria, atualizar consumidores e validar que a credencial antiga deixou de funcionar.</li>
   </ol>
  </details>
 </div>

 <div class="panel quiz">
  <h3>12. Quiz — avaliação da aula 29</h3>
  <p>Selecione uma alternativa por questão e confira seu entendimento.</p>
  <div class="question"><b>1. Qual é o uso recomendado para Variables?</b>
   <label><input type="radio" name="q29a" value="a"> Guardar tokens e senhas de produção.</label>
   <label><input type="radio" name="q29a" value="b"> Armazenar parâmetros de configuração não sensíveis.</label>
   <label><input type="radio" name="q29a" value="c"> Transportar grandes datasets entre tasks.</label>
   <button class="btn" onclick="checkA29('q29a','b','r29a')">Corrigir</button><p class="result" id="r29a"></p>
  </div>
  <div class="question"><b>2. Qual fonte tem prioridade de resolução antes do metadata database?</b>
   <label><input type="radio" name="q29b" value="a"> Custom Secrets Backend configurado.</label>
   <label><input type="radio" name="q29b" value="b"> O valor mais recente criado na UI.</label>
   <label><input type="radio" name="q29b" value="c"> XCom da última execução.</label>
   <button class="btn" onclick="checkA29('q29b','a','r29b')">Corrigir</button><p class="result" id="r29b"></p>
  </div>
  <div class="question"><b>3. Qual abordagem é preferível para workloads GCP quando suportada?</b>
   <label><input type="radio" name="q29c" value="a"> Chave JSON de service account em cada DAG.</label>
   <label><input type="radio" name="q29c" value="b"> Token fixo em Variable.</label>
   <label><input type="radio" name="q29c" value="c"> ADC / Workload Identity com IAM mínimo.</label>
   <button class="btn" onclick="checkA29('q29c','c','r29c')">Corrigir</button><p class="result" id="r29c"></p>
  </div>
  <div class="question"><b>4. Qual dado jamais deve ser enviado por XCom?</b>
   <label><input type="radio" name="q29d" value="a"> URI de um objeto GCS.</label>
   <label><input type="radio" name="q29d" value="b"> Token de autenticação de uma API.</label>
   <label><input type="radio" name="q29d" value="c"> Contagem de registros.</label>
   <button class="btn" onclick="checkA29('q29d','b','r29d')">Corrigir</button><p class="result" id="r29d"></p>
  </div>
  <div class="question"><b>5. O que deve ser feito após comprometimento de um token?</b>
   <label><input type="radio" name="q29e" value="a"> Apenas apagar o log local.</label>
   <label><input type="radio" name="q29e" value="b"> Esperar a expiração natural sem investigar.</label>
   <label><input type="radio" name="q29e" value="c"> Revogar/rotacionar, investigar uso e atualizar consumidores.</label>
   <button class="btn" onclick="checkA29('q29e','c','r29e')">Corrigir</button><p class="result" id="r29e"></p>
  </div>
 </div>

 <div class="panel">
  <h3>13. Checklist de conclusão</h3>
  <ul class="checklist">
   <li>Sei diferenciar configuração, Connection, Variable e Secret.</li>
   <li>Entendo a ordem de resolução de Connections e Variables.</li>
   <li>Sei identificar e evitar shadowing entre backend e metastore.</li>
   <li>Sei configurar conceitualmente um Secrets Backend e seus prefixos.</li>
   <li>Entendo a integração com Google Cloud Secret Manager.</li>
   <li>Sei quando usar ADC/Workload Identity em vez de chave JSON.</li>
   <li>Consigo revisar logs, XCom, templates e imagens em busca de vazamentos.</li>
   <li>Tenho um procedimento de rotação e revogação de credenciais.</li>
  </ul>
  <div class="callout"><b>Próxima aula:</b> Aula 30 — Segurança de credenciais e integração com Google Cloud IAM. Vamos aprofundar service accounts, Workload Identity, papéis IAM, impersonation e segregação de permissões para os componentes e DAGs.</div>
 </div>

 <div class="panel">
  <h3>Referências oficiais</h3>
  <ul>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/security/secrets/secrets-backend/index.html" target="_blank" rel="noopener">Airflow 3.4.1 — Secrets Backend</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/howto/connection.html" target="_blank" rel="noopener">Airflow 3.4.1 — Managing Connections</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/howto/variable.html" target="_blank" rel="noopener">Airflow 3.4.1 — Variables</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow-providers-google/stable/secrets-backends/google-cloud-secret-manager-backend.html" target="_blank" rel="noopener">Google Provider — Cloud Secret Manager Backend</a></li>
   <li><a href="https://cloud.google.com/secret-manager/docs" target="_blank" rel="noopener">Google Cloud — Secret Manager</a></li>
   <li><a href="https://cloud.google.com/iam/docs/workload-identity-federation" target="_blank" rel="noopener">Google Cloud — Workload Identity Federation</a></li>
   <li><a href="https://cloud.google.com/docs/authentication/application-default-credentials" target="_blank" rel="noopener">Google Cloud — Application Default Credentials</a></li>
  </ul>
  <p class="note">Os providers têm versões independentes do core do Airflow. Valide os parâmetros do backend, o mecanismo de autenticação e a matriz de compatibilidade antes de aplicar em produção.</p>
 </div>
</section>
