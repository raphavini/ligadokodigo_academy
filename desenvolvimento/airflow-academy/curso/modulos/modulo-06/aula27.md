<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula27">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 6 • AULA 27 • FUNDAMENTOS</div>
  <h2>Arquitetura de Segurança do Apache Airflow 3.x</h2>
  <p>Entenda os limites de confiança, os componentes privilegiados, os caminhos de autenticação e os controles que precisam existir ao redor do Airflow. Segurança não é apenas proteger a tela de login: é reduzir privilégios, proteger credenciais, controlar código implantado e limitar a comunicação entre componentes.</p>
  <div class="lesson-meta"><span>90–120 minutos</span><span>Nível: intermediário/avançado</span><span>Airflow 3.4.1</span><span>Fundamentos de arquitetura</span></div>
 </div>

 <div class="panel">
  <h3>Objetivos de aprendizagem</h3>
  <ul>
   <li>Explicar o modelo de segurança e as fronteiras de confiança do Airflow 3.x.</li>
   <li>Distinguir autenticação, autorização, isolamento, proteção de dados e segurança operacional.</li>
   <li>Entender o papel do API Server, Scheduler, DAG Processor, Triggerer e Workers.</li>
   <li>Identificar por que Workers não devem receber credenciais do metadata database.</li>
   <li>Reconhecer as limitações atuais de isolamento para código de DAG e triggers.</li>
   <li>Definir controles de infraestrutura, rede, identidade, revisão de código e atualização.</li>
   <li>Construir um threat model inicial para uma implantação Airflow em GCP.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>1. Segurança como propriedade da arquitetura</h3>
  <p>O Airflow executa código Python fornecido por autores de DAGs e coordena serviços que acessam sistemas sensíveis. Portanto, uma implantação segura precisa tratar como ativos protegidos: credenciais, dados, metadata database, código implantado, tokens, logs, APIs, infraestrutura e disponibilidade do serviço.</p>
  <p>Uma configuração segura combina controles do próprio Airflow com controles externos da plataforma. O Airflow não substitui IAM, firewall, TLS, gestão de vulnerabilidades, revisão de código ou isolamento de workloads.</p>
  <div class="callout"><b>Princípio central:</b> trate código de DAG como código executável confiável somente depois de revisão e aprovação. Quem pode publicar DAGs pode influenciar o comportamento do sistema e o acesso a recursos disponíveis aos componentes que processam esse código.</div>
  <h4>As cinco dimensões de segurança</h4>
  <table>
   <thead><tr><th>Dimensão</th><th>Pergunta principal</th><th>Controles típicos</th></tr></thead>
   <tbody>
    <tr><td>Identidade</td><td>Quem está acessando?</td><td>Autenticação, identidade corporativa, tokens, MFA no provedor de identidade.</td></tr>
    <tr><td>Autorização</td><td>O que essa identidade pode fazer?</td><td>Auth Manager, roles, permissões de API e controles por DAG.</td></tr>
    <tr><td>Isolamento</td><td>O que um processo ou workload consegue alcançar?</td><td>Contas de serviço distintas, containers, rede, permissões mínimas e separação de planos.</td></tr>
    <tr><td>Confidencialidade e integridade</td><td>Como proteger segredos e dados contra leitura ou alteração indevida?</td><td>Secret Manager, criptografia, TLS, IAM, auditoria e políticas de dados.</td></tr>
    <tr><td>Disponibilidade e resposta</td><td>Como prevenir, detectar e recuperar incidentes?</td><td>Rate limiting, quotas, monitoramento, backups, patching e runbooks.</td></tr>
   </tbody>
  </table>
 </div>

 <div class="panel">
  <h3>2. Componentes e fronteiras de confiança no Airflow 3</h3>
  <p>O Airflow 3 reforça a separação entre o plano de controle e o plano de execução. Em particular, Workers executam tarefas e se comunicam com o API Server por meio da Execution API autenticada por JWT, sem receber credenciais diretas do metadata database.</p>
  <div class="diagram">
   <div class="diagram-row"><span class="node">Usuários / UI / CLI / clientes</span><span class="arrow">→ JWT</span><span class="node">API Server</span><span class="arrow">→ SQL</span><span class="node">Metadata DB</span></div>
   <div class="diagram-row"><span class="node">Scheduler</span><span class="arrow">→</span><span class="node">API Server / Metadata DB</span></div>
   <div class="diagram-row"><span class="node">DAG Processor</span><span class="arrow">→</span><span class="node">Parsing de DAGs / Metadata DB</span></div>
   <div class="diagram-row"><span class="node">Triggerer</span><span class="arrow">→</span><span class="node">Triggers / estado</span></div>
   <div class="diagram-row"><span class="node">Worker / Task</span><span class="arrow">→ JWT • Execution API</span><span class="node">API Server</span></div>
  </div>
  <p class="note">Diagrama conceitual. A topologia e as conexões concretas dependem do executor e do modo de implantação. A documentação oficial detalha quais componentes precisam de acesso direto ao banco e quais usam APIs autenticadas.</p>
  <h4>Responsabilidades e nível de confiança</h4>
  <table>
   <thead><tr><th>Componente</th><th>Responsabilidade</th><th>Implicação de segurança</th></tr></thead>
   <tbody>
    <tr><td>API Server</td><td>UI, API pública, autenticação/autorização e Execution API.</td><td>Componente altamente sensível; protege endpoints, tokens e acesso a recursos.</td></tr>
    <tr><td>Scheduler</td><td>Decide quando tasks devem ser executadas e coordena agendamento.</td><td>Precisa de acesso ao metadata DB e de material criptográfico para fluxos internos conforme configuração.</td></tr>
    <tr><td>DAG Processor</td><td>Descobre, importa e processa arquivos de DAG.</td><td>Executa código de parsing fornecido por autores; deve ser tratado como parte da fronteira de confiança do plano de controle.</td></tr>
    <tr><td>Triggerer</td><td>Executa triggers assíncronos e acompanha eventos.</td><td>Executa código de trigger; pode precisar de acesso a estado e credenciais conforme funcionalidades habilitadas.</td></tr>
    <tr><td>Worker</td><td>Executa o código das tasks.</td><td>Não deve ter credenciais diretas do metadata DB; precisa apenas dos recursos externos necessários à tarefa.</td></tr>
    <tr><td>Metadata DB</td><td>Armazena estado, metadados e informações operacionais.</td><td>Ativo crítico; acesso de rede e credenciais devem ser restritos aos componentes necessários.</td></tr>
   </tbody>
  </table>
  <div class="callout"><b>Distinção importante:</b> Workers não recebem credenciais do metadata database e usam a Execution API. Já DAG Processor e Triggerer ainda pertencem à fronteira de confiança do plano de controle em aspectos relevantes. Não assuma isolamento perfeito entre autores de DAGs apenas porque o Airflow 3 separou o acesso do Worker.</div>
 </div>

 <div class="panel">
  <h3>3. Autenticação, autorização e Auth Manager</h3>
  <p>Autenticação confirma a identidade; autorização decide quais operações essa identidade pode executar. No Airflow 3, a responsabilidade de autenticação e autorização é concentrada em um <code>Auth Manager</code> configurável. Apenas um Auth Manager fica ativo por instalação.</p>
  <ul>
   <li>O Auth Manager é configurado em <code>[core] auth_manager</code>.</li>
   <li>O gerenciador padrão simples é voltado a desenvolvimento e testes, não a produção.</li>
   <li>Para produção, selecione um gerenciador compatível com os requisitos corporativos, como integração com identidade externa quando suportada.</li>
   <li>Não confunda login na UI com autorização suficiente para acessar cada DAG, API ou recurso.</li>
   <li>Revise permissões de usuários humanos, contas de serviço e clientes automatizados separadamente.</li>
  </ul>
  <h4>Verificar o Auth Manager ativo</h4>
  <pre><code>airflow config get-value core auth_manager</code></pre>
  <h4>Exemplo de configuração por variável de ambiente</h4>
  <pre><code># Exemplo ilustrativo: use a classe documentada
# pelo provider do Auth Manager escolhido.
AIRFLOW__CORE__AUTH_MANAGER="caminho.completo.do.AuthManager"</code></pre>
  <p class="note">Não copie literalmente o caminho ilustrativo acima. A classe exata depende do provider instalado e da solução de identidade escolhida. Confirme a documentação e compatibilidade da versão do provider com Airflow 3.4.1.</p>
  <h4>JWT e API pública</h4>
  <p>A API pública do Airflow 3 utiliza JWT no cabeçalho <code>Authorization: Bearer</code>. A obtenção do token depende do Auth Manager configurado; o endpoint e o formato de autenticação devem ser confirmados na documentação daquele gerenciador.</p>
  <pre><code>curl -X GET "$AIRFLOW_URL/api/v2/dags" \
  -H "Authorization: Bearer $AIRFLOW_TOKEN"</code></pre>
  <p>Não coloque tokens em repositórios, imagens Docker, logs, argumentos de processos compartilhados ou exemplos de documentação. Prefira mecanismos seguros de emissão, armazenamento temporário e rotação.</p>
 </div>

 <div class="panel">
  <h3>4. Isolamento: o que o Airflow 3 melhora e o que ainda exige hardening</h3>
  <p>O isolamento precisa ser analisado por componente e por tipo de código executado. Uma proteção contra acesso acidental não equivale a uma barreira contra código deliberadamente malicioso.</p>
  <h4>Worker e metadata database</h4>
  <p>O Worker utiliza a Execution API autenticada para interagir com recursos do Airflow. Ele não recebe credenciais diretas do metadata DB. Essa separação reduz o impacto de uma task comprometida sobre o banco de metadados.</p>
  <h4>DAG Processor e Triggerer</h4>
  <p>O DAG Processor importa arquivos de DAG, e o Triggerer executa código de triggers. A documentação de segurança do Airflow 3.4.1 descreve limitações importantes: esses processos podem compartilhar a identidade Unix e o contexto privilegiado de seus processos gerenciadores. Há proteções de software contra acesso acidental, mas código deliberadamente malicioso pode tentar alcançar credenciais do processo pai.</p>
  <div class="callout"><b>Conclusão operacional:</b> se autores de DAG não forem igualmente confiáveis, não basta separar permissões na UI. Implemente revisão obrigatória de código, segregação de quem pode publicar bundles, análise estática, isolamento de rede e, quando necessário, ambientes de execução separados por domínio de confiança.</div>
  <h4>Medidas de hardening recomendadas</h4>
  <ol>
   <li>Exigir Pull Request e aprovação para qualquer alteração em DAGs e triggers.</li>
   <li>Executar lint, análise estática e verificações de padrões perigosos antes da publicação.</li>
   <li>Restringir quem escreve nos DAG Bundles e nos repositórios de implantação.</li>
   <li>Não compartilhar todos os segredos e configurações sensíveis com todos os componentes.</li>
   <li>Restringir rede: Workers devem alcançar a Execution API e apenas os serviços externos necessários às tasks.</li>
   <li>Bloquear acesso desnecessário dos Workers ao metadata DB, interfaces administrativas e serviços internos.</li>
   <li>Separar workloads de equipes com níveis de confiança incompatíveis.</li>
  </ol>
 </div>

 <div class="panel">
  <h3>5. Segredos, chaves e dados sensíveis</h3>
  <p>Airflow trabalha com diferentes classes de material sensível. O segredo não deve ser distribuído indiscriminadamente: cada componente recebe somente o que precisa para cumprir sua função.</p>
  <table>
   <thead><tr><th>Material</th><th>Finalidade</th><th>Prática de proteção</th></tr></thead>
   <tbody>
    <tr><td>Credencial do metadata DB</td><td>Acesso ao banco operacional do Airflow.</td><td>Disponibilizar somente aos componentes que realmente necessitam de acesso direto.</td></tr>
    <tr><td>Chave JWT</td><td>Assinatura e validação de tokens internos/API.</td><td>Restringir aos componentes necessários; considerar chaves assimétricas quando suportadas.</td></tr>
    <tr><td>Fernet key</td><td>Criptografia de campos sensíveis armazenados pelo Airflow.</td><td>Gerenciar como segredo crítico, com backup seguro e processo de rotação planejado.</td></tr>
    <tr><td>Credenciais de sistemas externos</td><td>GCS, BigQuery, APIs e outros serviços.</td><td>Usar identidade de workload e Secret Manager; escopo por serviço e ambiente.</td></tr>
    <tr><td>Tokens de API</td><td>Integrações e automações.</td><td>Expiração curta quando possível, rotação e ausência em logs/código.</td></tr>
   </tbody>
  </table>
  <p>O capítulo será aprofundado nas aulas 29 e 30. Nesta aula, a regra é arquitetural: não gravar segredos em arquivos versionados, não embutir credenciais em imagens e não distribuir uma chave privilegiada a todos os containers por conveniência.</p>
 </div>

 <div class="panel">
  <h3>6. Segurança de rede e exposição da plataforma</h3>
  <p>Airflow não deve ser exposto indiscriminadamente à internet pública. A superfície de ataque inclui UI, API, endpoints administrativos, serviços internos, metadata DB, interfaces de monitoramento e canais entre componentes.</p>
  <ul>
   <li>Exponha a UI/API por HTTPS com TLS válido e controles de acesso apropriados.</li>
   <li>Coloque componentes internos em sub-redes privadas sempre que a arquitetura permitir.</li>
   <li>Use firewall e regras de rede para permitir somente fluxos necessários entre componentes.</li>
   <li>Restrinja acesso ao metadata DB a partir dos componentes autorizados.</li>
   <li>Implemente proteção contra abuso: rate limiting, quotas, limites de concorrência e monitoramento.</li>
   <li>Proteja interfaces auxiliares, como Flower, dashboards administrativos e endpoints de métricas.</li>
   <li>Defina política de sessão, expiração, revogação e encerramento de acesso.</li>
  </ul>
  <h4>Exemplo de matriz de conectividade</h4>
  <table>
   <thead><tr><th>Origem</th><th>Destino</th><th>Diretriz</th></tr></thead>
   <tbody>
    <tr><td>Usuário corporativo</td><td>UI/API via gateway</td><td>Permitir com identidade autenticada e TLS.</td></tr>
    <tr><td>Worker</td><td>API Server / Execution API</td><td>Permitir o canal autenticado exigido pela arquitetura.</td></tr>
    <tr><td>Worker</td><td>Metadata DB</td><td>Negar acesso direto.</td></tr>
    <tr><td>Scheduler / componentes de controle</td><td>Metadata DB</td><td>Permitir somente quando necessário à topologia.</td></tr>
    <tr><td>Airflow</td><td>GCS / BigQuery / Secret Manager</td><td>Permitir via identidade de workload e IAM mínimo.</td></tr>
    <tr><td>Internet pública</td><td>Serviços internos</td><td>Negar por padrão; liberar exceções documentadas.</td></tr>
   </tbody>
  </table>
 </div>

 <div class="panel">
  <h3>7. Aplicando o modelo ao Google Cloud</h3>
  <p>Em uma implantação no GCP, a segurança do Airflow precisa se integrar aos controles nativos da nuvem. O desenho deve evitar chaves de service account persistentes sempre que a plataforma oferecer identidade de workload gerenciada.</p>
  <h4>Controles recomendados</h4>
  <ul>
   <li><b>IAM:</b> conceda papéis mínimos por serviço e por ambiente; evite papéis amplos como Owner ou Editor para workloads.</li>
   <li><b>Service accounts:</b> separe identidades para componentes de controle, execução e automações externas quando a topologia permitir.</li>
   <li><b>Workload Identity:</b> prefira credenciais federadas/gerenciadas em vez de arquivos JSON de chave longa duração.</li>
   <li><b>Secret Manager:</b> centralize segredos que realmente precisem existir; controle acesso por identidade e audite leituras.</li>
   <li><b>Cloud Storage:</b> use buckets privados, IAM uniforme quando adequado, política de retenção e proteção contra exclusão acidental.</li>
   <li><b>BigQuery:</b> separe permissões de leitura, escrita em staging e publicação em datasets/tabelas de consumo.</li>
   <li><b>Cloud Logging / Monitoring:</b> centralize logs e métricas, controle acesso e evite incluir payloads sensíveis.</li>
   <li><b>VPC:</b> restrinja tráfego entre serviços e evite endpoints administrativos expostos.</li>
  </ul>
  <div class="callout"><b>Composer:</b> se o ambiente for Cloud Composer, parte da infraestrutura e dos componentes é gerenciada pelo serviço. Aplique os controles específicos do Composer e não transplante configurações de uma instalação autogerenciada sem verificar o que é suportado pelo serviço.</div>
 </div>

 <div class="panel">
  <h3>8. Threat modeling: identificar ameaças antes do deploy</h3>
  <p>Uma análise simples e repetível ajuda a priorizar controles. Comece pelos ativos, identifique agentes e caminhos de ataque, estime impacto e documente mitigação e evidência.</p>
  <table>
   <thead><tr><th>Ameaça</th><th>Impacto potencial</th><th>Mitigação inicial</th></tr></thead>
   <tbody>
    <tr><td>Conta comprometida com permissão de publicar DAG</td><td>Execução de código não autorizado e acesso a recursos disponíveis ao workload.</td><td>MFA no IdP, branch protection, revisão obrigatória, auditoria e menor privilégio.</td></tr>
    <tr><td>Segredo incluído no repositório</td><td>Uso indevido de API, dados ou infraestrutura.</td><td>Secret Manager, secret scanning, revogação/rotação imediata e histórico limpo.</td></tr>
    <tr><td>Worker alcança o metadata DB</td><td>Comprometimento do estado e dos metadados do Airflow.</td><td>Bloqueio de rede e ausência de credenciais DB no Worker.</td></tr>
    <tr><td>API exposta sem proteção adequada</td><td>Acesso indevido, abuso de recursos ou vazamento de informações.</td><td>TLS, Auth Manager de produção, gateway, rate limiting e auditoria.</td></tr>
    <tr><td>Imagem ou provider vulnerável</td><td>Execução de código ou exploração de dependência vulnerável.</td><td>Inventário/SBOM, scan, atualização, imagem controlada e patch management.</td></tr>
    <tr><td>Logs com dados sensíveis</td><td>Exposição de tokens, dados pessoais ou segredos.</td><td>Redação de logs, revisão de payloads, acesso restrito e retenção adequada.</td></tr>
   </tbody>
  </table>
  <h4>Checklist de threat modeling</h4>
  <ul class="checklist">
   <li>Ativos críticos e responsáveis identificados.</li>
   <li>Perfis de usuário, operadores, autores de DAG e contas de serviço mapeados.</li>
   <li>Fronteiras de rede e fluxos entre componentes documentados.</li>
   <li>Credenciais e segredos classificados por criticidade.</li>
   <li>Caminhos de publicação de código revisados.</li>
   <li>Ameaças, impactos, controles e evidências registrados.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>9. Laboratório guiado — revisar a arquitetura de uma implantação</h3>
  <div class="lesson-meta"><span>Tempo sugerido: 45–60 min</span><span>Entrega: matriz de risco e plano de hardening</span></div>
  <h4>Cenário</h4>
  <p>Uma equipe mantém Airflow 3.4.1 com API Server, Scheduler, DAG Processor, Triggerer e Workers. A UI está acessível por um endereço público; o código de DAG é atualizado diretamente por um grupo amplo; uma única service account tem permissões amplas em GCS e BigQuery; e a mesma configuração é compartilhada por todos os componentes.</p>
  <h4>Atividades</h4>
  <ol>
   <li>Liste os ativos críticos: UI/API, metadata DB, JWT, Fernet key, DAG Bundle, buckets e datasets.</li>
   <li>Desenhe o plano de controle e o plano de execução, identificando quais componentes precisam de acesso direto ao banco.</li>
   <li>Identifique pelo menos cinco riscos concretos no cenário.</li>
   <li>Proponha uma matriz de identidade e permissões separando usuários, autores de DAG, operadores e workloads.</li>
   <li>Defina regras de rede que neguem acessos desnecessários e permitam somente os fluxos requeridos.</li>
   <li>Descreva um processo de publicação com Pull Request, revisão, testes e promoção controlada.</li>
   <li>Defina quais evidências demonstrariam que cada controle está funcionando.</li>
  </ol>
  <h4>Modelo de entrega</h4>
  <pre><code>Controle: Worker sem acesso direto ao metadata DB
Risco mitigado: comprometimento da task alcançar o banco operacional
Implementação: regra de rede + ausência de credencial DB no Worker
Evidência: teste de conectividade negado + inspeção de configuração
Responsável: plataforma / SRE
Periodicidade: revisão em cada mudança de topologia</code></pre>
  <div class="callout"><b>Desafio extra:</b> suponha que dois times com níveis de confiança diferentes compartilhem o mesmo ambiente Airflow. Proponha controles adicionais e explique quando a separação em ambientes distintos é mais segura do que tentar resolver tudo apenas com permissões de UI.</div>
 </div>

 <div class="panel">
  <h3>10. Exercícios de consolidação</h3>
  <ol>
   <li>Explique a diferença entre autenticação e autorização e dê um exemplo de falha em cada uma.</li>
   <li>Por que é importante que Workers não tenham credenciais diretas do metadata DB?</li>
   <li>Quais riscos permanecem para DAG Processor e Triggerer mesmo com as proteções do Airflow 3?</li>
   <li>Por que o Simple Auth Manager não deve ser tratado como solução de autenticação corporativa em produção?</li>
   <li>Uma equipe quer compartilhar uma única service account com permissões amplas entre todos os componentes. Quais problemas isso cria?</li>
   <li>Quais controles externos ao Airflow são necessários para uma implantação segura?</li>
  </ol>
  <details><summary>Ver gabarito comentado</summary>
   <ol>
    <li>Autenticação valida quem é o usuário; autorização determina o que ele pode acessar. Exemplo: login aceito para uma identidade não autorizada é falha de autorização; credenciais roubadas aceitas são falha de autenticação/gestão de identidade.</li>
    <li>Porque reduz o impacto de uma task comprometida, impedindo que ela acesse diretamente o banco operacional e manipule estado/metadados do Airflow.</li>
    <li>O código de DAG e de triggers é executado em processos que pertencem à fronteira de confiança do plano de controle; proteções contra acesso acidental não equivalem a isolamento forte contra código malicioso. Revisão e hardening de implantação continuam necessários.</li>
    <li>O gerenciador simples é voltado a desenvolvimento/testes e não fornece, por si só, todos os controles exigidos por um ambiente corporativo de produção.</li>
    <li>Amplia o raio de impacto, dificulta atribuição, viola menor privilégio e permite que um componente comprometido herde permissões que não necessita.</li>
    <li>TLS, VPC/firewall, IAM, Secret Manager, revisão de código, CI, gestão de vulnerabilidades, logging/auditoria, quotas, rate limiting, backup e resposta a incidentes.</li>
  </ol>
  </details>
 </div>

 <div class="panel quiz">
  <h3>11. Quiz — avaliação da aula 27</h3>
  <p>Selecione uma alternativa por questão e confira seu entendimento.</p>
  <div class="question"><b>1. Qual componente recebe as requisições da UI e da API pública?</b>
   <label><input type="radio" name="q27a" value="a"> Worker</label>
   <label><input type="radio" name="q27a" value="b"> API Server</label>
   <label><input type="radio" name="q27a" value="c"> Triggerer</label>
   <button class="btn" onclick="checkA27('q27a','b','r27a')">Corrigir</button><p class="result" id="r27a"></p>
  </div>
  <div class="question"><b>2. Como o Worker se comunica com o Airflow para operações de task?</b>
   <label><input type="radio" name="q27b" value="a"> Conectando diretamente ao metadata DB.</label>
   <label><input type="radio" name="q27b" value="b"> Por arquivos compartilhados com a UI.</label>
   <label><input type="radio" name="q27b" value="c"> Pela Execution API autenticada por JWT.</label>
   <button class="btn" onclick="checkA27('q27b','c','r27b')">Corrigir</button><p class="result" id="r27b"></p>
  </div>
  <div class="question"><b>3. Qual afirmação sobre DAG Processor e Triggerer é correta?</b>
   <label><input type="radio" name="q27c" value="a"> Não executam código fornecido pelo usuário.</label>
   <label><input type="radio" name="q27c" value="b"> Devem ser tratados como parte da fronteira de confiança do plano de controle.</label>
   <label><input type="radio" name="q27c" value="c"> São sempre isolados por usuário Unix diferente.</label>
   <button class="btn" onclick="checkA27('q27c','b','r27c')">Corrigir</button><p class="result" id="r27c"></p>
  </div>
  <div class="question"><b>4. Qual é a recomendação para autenticação em produção?</b>
   <label><input type="radio" name="q27d" value="a"> Usar sempre o Simple Auth Manager.</label>
   <label><input type="radio" name="q27d" value="b"> Desabilitar autenticação e confiar na rede privada.</label>
   <label><input type="radio" name="q27d" value="c"> Escolher um Auth Manager de produção adequado ao contexto corporativo.</label>
   <button class="btn" onclick="checkA27('q27d','c','r27d')">Corrigir</button><p class="result" id="r27d"></p>
  </div>
  <div class="question"><b>5. Qual princípio deve orientar a distribuição de credenciais?</b>
   <label><input type="radio" name="q27e" value="a"> Todos os componentes recebem todos os segredos.</label>
   <label><input type="radio" name="q27e" value="b"> Cada componente recebe somente o material sensível necessário.</label>
   <label><input type="radio" name="q27e" value="c"> Credenciais devem ser gravadas no código para facilitar deploy.</label>
   <button class="btn" onclick="checkA27('q27e','b','r27e')">Corrigir</button><p class="result" id="r27e"></p>
  </div>
 </div>

 <div class="panel">
  <h3>12. Checklist de conclusão</h3>
  <ul class="checklist">
   <li>Consigo explicar o plano de controle e o plano de execução do Airflow 3.</li>
   <li>Sei distinguir autenticação, autorização e isolamento.</li>
   <li>Entendo o papel do Auth Manager e por que o gerenciador simples não é para produção.</li>
   <li>Sei explicar a proteção de acesso ao metadata DB pelos Workers.</li>
   <li>Reconheço as limitações de isolamento envolvendo DAG Processor e Triggerer.</li>
   <li>Consigo propor controles de rede, IAM, revisão de código e gestão de segredos.</li>
   <li>Tenho uma primeira matriz de riscos para uma implantação em GCP.</li>
  </ul>
  <div class="callout"><b>Próxima aula:</b> Aula 28 — Autenticação, autorização e controle de acesso (RBAC). Vamos transformar o modelo arquitetural em políticas de identidade, papéis e permissões concretas.</div>
 </div>

 <div class="panel">
  <h3>Referências oficiais</h3>
  <ul>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/security/index.html" target="_blank" rel="noopener">Airflow 3.4.1 — Security</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/security/security_model.html" target="_blank" rel="noopener">Airflow 3.4.1 — Security Model</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/auth-manager/index.html" target="_blank" rel="noopener">Airflow 3.4.1 — Auth Manager</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/security/api.html" target="_blank" rel="noopener">Airflow 3.4.1 — Public API</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/configurations-ref.html" target="_blank" rel="noopener">Airflow 3.4.1 — Configuration Reference</a></li>
  </ul>
  <p class="note">A documentação de segurança evolui com as versões. Revalide as configurações, providers e recomendações no ambiente exato de implantação antes de aplicar mudanças em produção.</p>
 </div>
</section>
