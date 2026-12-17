<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->

<section class="course-unit" id="aula28">
 <div class="lesson-hero">
  <div class="eyebrow">MÓDULO 6 • AULA 28 • IDENTIDADE E AUTORIZAÇÃO</div>
  <h2>Autenticação, autorização e controle de acesso (RBAC)</h2>
  <p>Transforme os princípios de segurança em políticas concretas de acesso. Nesta aula você vai mapear identidades, diferenciar os Auth Managers do Airflow 3.4.1, modelar papéis por responsabilidade, limitar o acesso a DAGs e recursos e validar permissões sem confundir RBAC da interface com isolamento de código executado.</p>
  <div class="lesson-meta"><span>100–120 minutos</span><span>Nível: intermediário/avançado</span><span>Airflow 3.4.1</span><span>Laboratório RBAC</span></div>
 </div>

 <div class="panel">
  <h3>Objetivos de aprendizagem</h3>
  <ul>
   <li>Distinguir autenticação, autorização, identidade, papel, permissão e escopo.</li>
   <li>Entender o papel do Auth Manager e a configuração ativa no Airflow 3.</li>
   <li>Comparar Simple Auth Manager, FAB Auth Manager e opções de identidade corporativa.</li>
   <li>Desenhar uma matriz de acesso por função e aplicar menor privilégio.</li>
   <li>Entender as permissões de DAG, Dag Runs, Tasks, Connections, Variables, Pools e Dag Bundles.</li>
   <li>Reconhecer as limitações de <code>DAG.access_control</code> e de recursos multi-team.</li>
   <li>Testar acesso permitido e negado na UI e na Public API.</li>
   <li>Documentar o ciclo de vida de concessão, revisão e revogação de acessos.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>1. Conceitos fundamentais: identidade não é permissão</h3>
  <table>
   <thead><tr><th>Conceito</th><th>Definição</th><th>Exemplo</th></tr></thead>
   <tbody>
    <tr><td>Identidade</td><td>Representação de uma pessoa, serviço ou workload.</td><td>Usuário corporativo, service account, cliente de API.</td></tr>
    <tr><td>Autenticação</td><td>Processo que comprova a identidade.</td><td>Login via provedor corporativo ou token válido.</td></tr>
    <tr><td>Autorização</td><td>Decisão sobre a ação permitida em um recurso.</td><td>Pode visualizar uma DAG, disparar um run ou editar uma conexão?</td></tr>
    <tr><td>Papel (role)</td><td>Conjunto nomeado de permissões associado a uma identidade.</td><td>Viewer, operador de pipelines ou administrador.</td></tr>
    <tr><td>Permissão</td><td>Regra de ação sobre um recurso.</td><td>Ler DAG, criar Dag Run, editar Pool.</td></tr>
    <tr><td>Escopo</td><td>Limite em que a permissão se aplica.</td><td>Uma DAG, um conjunto de DAGs, um time ou toda a instalação.</td></tr>
   </tbody>
  </table>
  <div class="callout"><b>RBAC — Role-Based Access Control:</b> em vez de conceder permissões individualmente para cada usuário, associe usuários a papéis e papéis a permissões. A governança fica mais simples, desde que os papéis representem responsabilidades reais e não sejam excessivamente amplos.</div>
  <h4>Exemplo de decisão de autorização</h4>
  <p>Uma pessoa autenticada como analista pode visualizar a DAG <code>sales_daily</code>, mas não pode alterar seu código, modificar Connections ou editar configurações globais. Estar autenticado não significa ter acesso irrestrito.</p>
 </div>

 <div class="panel">
  <h3>2. Auth Manager no Airflow 3.4.1</h3>
  <p>No Airflow 3, autenticação e autorização são responsabilidade de um componente plugável chamado <code>Auth Manager</code>. Apenas um Auth Manager fica ativo por instalação, definido em <code>[core] auth_manager</code>. Ele centraliza a lógica de login, representação do usuário e decisões de autorização para recursos e operações.</p>
  <h4>Descobrir o gerenciador configurado</h4>
  <pre><code>airflow config get-value core auth_manager</code></pre>
  <p>O valor retornado é o caminho da classe Python ativa. Não conclua que um ambiente usa FAB apenas porque a instalação contém o provider FAB: confira a configuração efetiva do ambiente.</p>
  <h4>Principais opções</h4>
  <table>
   <thead><tr><th>Opção</th><th>Características</th><th>Uso típico</th></tr></thead>
   <tbody>
    <tr><td>Simple Auth Manager</td><td>Gerenciador simples incluído no Airflow 3; papéis predefinidos; usuários declarados em configuração.</td><td>Desenvolvimento, laboratório e testes controlados.</td></tr>
    <tr><td>FAB Auth Manager</td><td>Gerenciador fornecido pelo provider FAB, com modelo de usuários, papéis e permissões configuráveis.</td><td>Instalações que adotam explicitamente o modelo FAB e seus recursos.</td></tr>
    <tr><td>Auth Manager de identidade externa</td><td>Integração com provedor de identidade, conforme o provider e a compatibilidade.</td><td>Ambientes corporativos com SSO, grupos e ciclo de vida centralizado.</td></tr>
    <tr><td>Custom Auth Manager</td><td>Implementação própria da interface pública.</td><td>Necessidade específica que não seja atendida por um provider existente.</td></tr>
   </tbody>
  </table>
  <div class="callout"><b>Decisão importante:</b> escolher ou trocar o Auth Manager é uma mudança arquitetural. Planeje migração de usuários, papéis, permissões, sessões e experiência de login; não trate a troca como simples ajuste visual.</div>
 </div>

 <div class="panel">
  <h3>3. Simple Auth Manager: papéis e configuração</h3>
  <p>O Simple Auth Manager vem com o Airflow 3 e é intencionalmente simples. Seus papéis são predefinidos e não podem ser customizados. A documentação o destina a desenvolvimento e testes; em produção, o acesso precisaria ser protegido por outros meios, o que não o transforma automaticamente em uma solução corporativa de identidade.</p>
  <table>
   <thead><tr><th>Papel</th><th>Capacidade geral</th><th>Interpretação didática</th></tr></thead>
   <tbody>
    <tr><td><code>viewer</code></td><td>Leitura de DAGs, assets e pools.</td><td>Consulta e acompanhamento.</td></tr>
    <tr><td><code>user</code></td><td>Permissões de viewer mais ações de criação, edição e exclusão em DAGs.</td><td>Usuário com operação mais ampla sobre DAGs.</td></tr>
    <tr><td><code>op</code></td><td>Permissões de user mais ações sobre pools, assets, configuração, connections e variables.</td><td>Operação administrativa ampliada; requer confiança elevada.</td></tr>
    <tr><td><code>admin</code></td><td>Todas as permissões.</td><td>Administração total.</td></tr>
   </tbody>
  </table>
  <h4>Declarar usuários no laboratório</h4>
  <pre><code>[core]
auth_manager = airflow.api_fastapi.auth.managers.simple.simple_auth_manager.SimpleAuthManager
simple_auth_manager_users = "ana:viewer,bruno:user,carla:op,diego:admin"</code></pre>
  <p class="note">O caminho da classe acima corresponde ao Simple Auth Manager do Airflow 3. Confirme a configuração efetiva e a sintaxe da versão instalada. As senhas são geradas automaticamente e registradas no arquivo configurado para o gerenciador; proteja esse arquivo como credencial sensível.</p>
  <h4>Variáveis de ambiente equivalentes</h4>
  <pre><code>AIRFLOW__CORE__AUTH_MANAGER="airflow.api_fastapi.auth.managers.simple.simple_auth_manager.SimpleAuthManager"
AIRFLOW__CORE__SIMPLE_AUTH_MANAGER_USERS="ana:viewer,bruno:user,carla:op,diego:admin"</code></pre>
  <p>O Simple Auth Manager não oferece administração customizada de papéis e permissões. Não use o papel <code>op</code> como se fosse um operador restrito a executar DAGs: ele possui permissões amplas sobre outros recursos.</p>
 </div>

 <div class="panel">
  <h3>4. Modelo de papéis para uma equipe de dados</h3>
  <p>Antes de configurar qualquer provider, defina as responsabilidades do negócio. A matriz abaixo é uma proposta inicial para uma plataforma compartilhada por engenharia, analytics e operação.</p>
  <table>
   <thead><tr><th>Papel organizacional</th><th>DAGs</th><th>Runs / Tasks</th><th>Connections / Variables</th><th>Administração</th></tr></thead>
   <tbody>
    <tr><td>Leitor / auditor</td><td>Visualizar</td><td>Visualizar</td><td>Sem acesso ou leitura estritamente necessária</td><td>Não</td></tr>
    <tr><td>Operador de pipelines</td><td>Visualizar</td><td>Disparar, monitorar e executar ações operacionais permitidas</td><td>Sem acesso a segredos</td><td>Não</td></tr>
    <tr><td>Autor de DAG</td><td>Desenvolver e propor alterações via repositório</td><td>Testar e acompanhar</td><td>Sem acesso amplo a credenciais</td><td>Não</td></tr>
    <tr><td>Administrador Airflow</td><td>Gerenciar conforme política</td><td>Gerenciar</td><td>Administrar com auditoria</td><td>Sim, limitado à plataforma</td></tr>
    <tr><td>Administrador de implantação</td><td>Publicar bundles e infraestrutura</td><td>Operar a plataforma</td><td>Gerenciar segredos e IAM conforme função</td><td>Administração da infraestrutura</td></tr>
   </tbody>
  </table>
  <p class="note">Os nomes acima são papéis organizacionais, não roles nativas do Simple Auth Manager. Um Auth Manager configurável precisa mapear essas responsabilidades para permissões reais e escopos compatíveis.</p>
  <h4>Princípios para desenhar os papéis</h4>
  <ul>
   <li>Separação de funções: quem desenvolve não precisa automaticamente administrar o ambiente.</li>
   <li>Menor privilégio: conceda apenas ações necessárias ao trabalho.</li>
   <li>Escopo mínimo: prefira acesso a DAGs específicas quando o gerenciador suportar esse nível.</li>
   <li>Sem privilégios por conveniência: não transforme todos em <code>admin</code> para evitar chamados.</li>
   <li>Conta individual: evite usuários compartilhados; identifique pessoas e serviços de forma distinta.</li>
   <li>Revisão periódica: remova acessos sem justificativa ou sem proprietário.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>5. Recursos e ações: o que precisa ser protegido?</h3>
  <p>O controle de acesso não se limita à tela da DAG. Considere as ações em cada tipo de recurso e seus subcomponentes.</p>
  <table>
   <thead><tr><th>Recurso</th><th>Ações sensíveis</th><th>Risco se amplo demais</th></tr></thead>
   <tbody>
    <tr><td>DAG</td><td>Ler, editar, excluir, pausar/retomar.</td><td>Alterar comportamento dos pipelines e disponibilidade.</td></tr>
    <tr><td>DAG Run</td><td>Criar, ler, limpar, alterar estado.</td><td>Reprocessamento indevido ou interrupção de operação.</td></tr>
    <tr><td>Task Instance</td><td>Ler, limpar, marcar estado, inspecionar detalhes.</td><td>Alterar estado de execução e interferir na recuperação.</td></tr>
    <tr><td>Connection</td><td>Ler metadados, criar, editar, excluir ou testar.</td><td>Exposição ou uso indevido de credenciais externas.</td></tr>
    <tr><td>Variable</td><td>Ler, criar, editar e excluir.</td><td>Exposição de configurações e segredos indevidamente armazenados.</td></tr>
    <tr><td>Pool</td><td>Ler e alterar capacidade.</td><td>Contenção de recursos ou execução excessiva.</td></tr>
    <tr><td>Dag Bundle</td><td>Visualizar metadados e arquivos do bundle.</td><td>Exposição de código e estrutura da implantação.</td></tr>
    <tr><td>Configuration</td><td>Consultar configurações permitidas.</td><td>Exposição de detalhes operacionais e informações sensíveis.</td></tr>
   </tbody>
  </table>
  <p>O Airflow 3.4.1 possui permissão própria de leitura de Dag Bundles. Ter permissão para ler uma DAG não implica automaticamente poder visualizar todos os arquivos e contagens do bundle. Em upgrades, confira as notas da versão e atualize o provider do Auth Manager quando necessário.</p>
 </div>

 <div class="panel">
  <h3>6. FAB Auth Manager e controle granular</h3>
  <p>O FAB Auth Manager é disponibilizado pelo provider Flask AppBuilder. Ele mantém um modelo de usuários, roles e permissões que pode ser configurado com granularidade. É importante distinguir esse modelo específico do conceito genérico de Auth Manager: nem todo gerenciador oferece as mesmas telas, papéis ou semânticas.</p>
  <h4>Quando considerar FAB</h4>
  <ul>
   <li>Quando a organização deseja gerenciar roles e permissões no modelo FAB.</li>
   <li>Quando precisa de controles granulares por recurso e DAG suportados pelo provider.</li>
   <li>Quando o time conhece o ciclo de vida, migração e manutenção das permissões FAB.</li>
  </ul>
  <h4>Cuidados de implementação</h4>
  <ol>
   <li>Instale uma versão do provider FAB compatível com Airflow 3.4.1.</li>
   <li>Configure explicitamente a classe do FAB Auth Manager em <code>[core] auth_manager</code>.</li>
   <li>Crie roles organizacionais com permissões mínimas, sem copiar cegamente papéis de ambientes antigos.</li>
   <li>Valide as permissões na UI e na API, incluindo recursos de Dag Bundles.</li>
   <li>Documente como provisionar e remover usuários, grupos e papéis.</li>
   <li>Teste o comportamento após upgrades e migrações do provider.</li>
  </ol>
  <div class="callout"><b>Não presuma compatibilidade:</b> a presença de FAB em um ambiente Airflow 2 ou em uma instalação antiga não garante que a configuração de autenticação seja idêntica no Airflow 3. Use a documentação do provider FAB para a versão efetivamente instalada.</div>
 </div>

 <div class="panel">
  <h3>7. Controle por DAG: access_control e suas limitações</h3>
  <p>Historicamente, instalações com FAB utilizam o atributo <code>access_control</code> na definição de uma DAG para declarar permissões por role. No Airflow 3.4.1, esse mecanismo é específico do FAB Auth Manager. Com outro Auth Manager, o atributo pode ser parseado e serializado, mas não concede nem revoga acesso.</p>
  <pre><code>from datetime import datetime, timezone
from airflow.sdk import DAG

with DAG(
    dag_id="sales_daily",
    start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
    schedule="@daily",
    catchup=False,
    access_control={
        "AnalyticsViewer": {"can_read"},
        "PipelineOperator": {"can_read", "can_edit"},
    },
) as dag:
    ...</code></pre>
  <p class="note">Fragmento ilustrativo para ambientes que usam FAB Auth Manager e roles previamente criadas. Os nomes e ações precisam existir no modelo de permissões do provider. Não use esse fragmento como controle de segurança em Simple Auth Manager ou em Auth Manager customizado.</p>
  <div class="callout"><b>Alerta de migração:</b> se sua instalação trocar FAB por outro Auth Manager, revisar apenas se o código da DAG ainda contém <code>access_control</code> não é suficiente. Migre as regras para a fonte de política consultada pelo novo Auth Manager; caso contrário, as permissões declaradas deixam de ser aplicadas.</div>
 </div>

 <div class="panel">
  <h3>8. Multi-team: isolamento lógico não é isolamento completo</h3>
  <p>O Airflow 3.4.1 possui funcionalidade multi-team, que depende de Auth Manager compatível e de configuração explícita. Ela pode limitar o acesso de usuários a recursos associados a times, mas deve ser avaliada com cuidado: a documentação classifica a funcionalidade como em evolução e alerta para limitações de isolamento no plano de execução.</p>
  <pre><code>[core]
multi_team = True</code></pre>
  <p>Com Simple Auth Manager, a associação de usuário a times pode ser declarada como terceiro campo na configuração de usuários:</p>
  <pre><code>[core]
multi_team = True
simple_auth_manager_users = "ana:viewer:analytics,bruno:user:engineering,carla:op:analytics|engineering"</code></pre>
  <ul>
   <li>O Auth Manager precisa implementar as operações de autorização e descoberta de times exigidas pelo recurso.</li>
   <li>Recursos globais sem atribuição a um time podem continuar acessíveis a usuários com restrição de time.</li>
   <li>Administradores globais podem ter acesso amplo, independentemente da associação a times.</li>
   <li>A separação de acesso na UI/API não deve ser interpretada como isolamento forte entre workloads de equipes diferentes.</li>
   <li>Se os autores de DAG não forem igualmente confiáveis, considere ambientes Airflow separados.</li>
  </ul>
 </div>

 <div class="panel">
  <h3>9. Autorização da Public API e sessões</h3>
  <p>A autorização deve ser testada também na API pública, não apenas na interface web. O Auth Manager decide se o usuário pode executar a ação solicitada sobre o recurso. Em recursos hierárquicos, como DAGs, Dag Runs e Task Instances, a decisão considera também a entidade acessada.</p>
  <h4>Exemplo de chamada autenticada</h4>
  <pre><code>curl -i "$AIRFLOW_URL/api/v2/dags" \
  -H "Authorization: Bearer $AIRFLOW_TOKEN"</code></pre>
  <p>O token deve ser obtido pelo mecanismo de autenticação do Auth Manager configurado. Não reutilize endpoints ou fluxos de token de um provider diferente sem conferir a documentação correspondente.</p>
  <h4>Alterações de papéis e validade do token</h4>
  <p>Uma alteração de role pode não afetar imediatamente uma sessão já emitida. A autorização de Core API é resolvida na emissão do JWT; o refresh padrão não necessariamente recalcula as permissões atuais do usuário. A documentação informa validade padrão de 86.400 segundos para o Core API JWT, configurável, e revogação de token como mecanismo de efeito imediato quando suportado pelo fluxo.</p>
  <div class="callout"><b>Procedimento de revogação:</b> ao desligar um colaborador ou remover acesso privilegiado, desative a identidade no provedor, revogue sessões/tokens conforme o Auth Manager, remova papéis e verifique contas de serviço e credenciais externas. Não dependa apenas de esperar a expiração natural do token.</div>
 </div>

 <div class="panel">
  <h3>10. Laboratório — RBAC para uma plataforma de dados</h3>
  <div class="lesson-meta"><span>Tempo sugerido: 55–70 min</span><span>Entrega: matriz de acesso + evidências</span></div>
  <h4>Cenário</h4>
  <p>Uma empresa possui três grupos: Analytics, Engenharia de Dados e Plataforma. Analytics acompanha execuções e resultados; Engenharia mantém DAGs; Plataforma administra o Airflow e a infraestrutura. A empresa quer impedir que analistas alterem pipelines ou visualizem credenciais.</p>
  <h4>Parte A — descobrir a configuração ativa</h4>
  <ol>
   <li>Execute <code>airflow config get-value core auth_manager</code>.</li>
   <li>Registre a classe retornada e a versão do provider associado.</li>
   <li>Identifique se o ambiente usa Simple, FAB ou outro Auth Manager.</li>
   <li>Não altere a configuração de produção durante o exercício.</li>
  </ol>
  <h4>Parte B — desenhar papéis</h4>
  <ol>
   <li>Defina os papéis AnalyticsViewer, PipelineOperator, DagDeveloper e PlatformAdmin.</li>
   <li>Associe cada papel a ações concretas e recursos necessários.</li>
   <li>Marque explicitamente as permissões proibidas para cada grupo.</li>
   <li>Indique quais permissões são globais e quais devem ser restritas por DAG/time.</li>
  </ol>
  <h4>Parte C — configurar um ambiente de laboratório</h4>
  <p>Se o laboratório utilizar Simple Auth Manager, crie usuários de teste com os papéis predefinidos e observe a diferença entre viewer, user, op e admin. Não tente criar roles customizadas nesse gerenciador: ele não oferece essa capacidade.</p>
  <pre><code>[core]
simple_auth_manager_users = "analyst:viewer,engineer:user,operator:op,platform:admin"</code></pre>
  <p>Se utilizar FAB ou outro Auth Manager, implemente a matriz por meio das ferramentas documentadas por aquele provider. Não misture a sintaxe de configuração do Simple com o modelo de roles de FAB.</p>
  <h4>Parte D — testar autorização</h4>
  <ol>
   <li>Como viewer, tente visualizar uma DAG autorizada.</li>
   <li>Verifique que o viewer não consegue editar ou disparar ações não permitidas pelo papel.</li>
   <li>Teste leitura de Connections e Variables sem expor valores sensíveis.</li>
   <li>Teste uma chamada API com identidade autorizada e outra sem permissão.</li>
   <li>Registre status HTTP, usuário, recurso, ação e resultado.</li>
  </ol>
  <h4>Parte E — evidências</h4>
  <pre><code>Identidade: analyst
Papel: viewer
Recurso: DAG sales_daily
Ação: GET /api/v2/dags/sales_daily
Resultado esperado: permitido

Identidade: analyst
Papel: viewer
Recurso: DAG sales_daily
Ação: ação de alteração/execução não concedida
Resultado esperado: negado

Evidência: captura da resposta, horário, ambiente e versão
Observação: não incluir tokens nem dados sensíveis no relatório</code></pre>
  <div class="callout"><b>Critério de sucesso:</b> cada teste demonstra uma permissão concedida e uma negada, com identidade identificável, escopo definido e evidência auditável. Um teste que apenas confirma que o usuário consegue entrar na UI não comprova RBAC.</div>
 </div>

 <div class="panel">
  <h3>11. Ciclo de vida e governança de acesso</h3>
  <table>
   <thead><tr><th>Evento</th><th>Controle necessário</th><th>Evidência</th></tr></thead>
   <tbody>
    <tr><td>Admissão</td><td>Solicitação aprovada pelo gestor e proprietário do recurso.</td><td>Ticket, identidade e papel concedido.</td></tr>
    <tr><td>Mudança de função</td><td>Reavaliar papéis e remover permissões antigas.</td><td>Histórico de alteração e revisão de acesso.</td></tr>
    <tr><td>Desligamento</td><td>Desativar identidade, revogar sessões e credenciais.</td><td>Confirmação de revogação e checklist de offboarding.</td></tr>
    <tr><td>Revisão periódica</td><td>Validar necessidade, escopo e proprietário.</td><td>Relatório de recertificação.</td></tr>
    <tr><td>Conta de serviço</td><td>Identificar sistema proprietário, finalidade, escopo e rotação.</td><td>Inventário de identidade não humana.</td></tr>
    <tr><td>Emergência</td><td>Acesso break-glass com aprovação, prazo e auditoria.</td><td>Registro de uso e revogação posterior.</td></tr>
   </tbody>
  </table>
  <p>Uma boa política de acesso define quem aprova, quem implementa, quem revisa e quem audita. A mesma pessoa não deve controlar silenciosamente todas as etapas para privilégios críticos.</p>
 </div>

 <div class="panel">
  <h3>12. Exercícios de consolidação</h3>
  <ol>
   <li>Um analista precisa acompanhar execuções de três DAGs, mas não pode disparar runs nem editar conexões. Como você modelaria esse acesso?</li>
   <li>Por que o Simple Auth Manager não atende diretamente uma exigência de roles customizadas?</li>
   <li>O que pode acontecer com <code>DAG.access_control</code> quando o ambiente migra do FAB para um Auth Manager customizado?</li>
   <li>Qual a diferença entre conceder leitura de uma DAG e leitura de um Dag Bundle no Airflow 3.4.1?</li>
   <li>Por que o modo multi-team não deve ser tratado automaticamente como isolamento de execução entre equipes?</li>
   <li>Um usuário teve seu papel reduzido, mas mantém uma sessão aberta. Que ações de revogação devem ser consideradas?</li>
  </ol>
  <details><summary>Ver gabarito comentado</summary>
   <ol>
    <li>Um papel de leitura limitado às DAGs necessárias, sem permissões de criação/alteração de runs e sem acesso a Connections/Variables. Verifique se o Auth Manager escolhido suporta o escopo requerido.</li>
    <li>Seus papéis são predefinidos e não há mecanismo para customizar roles e permissões. Use um Auth Manager configurável adequado ao requisito.</li>
    <li>As declarações podem deixar de ser aplicadas. O atributo é interpretado para autorização apenas pelo FAB Auth Manager; migre a política para a fonte de autorização do novo gerenciador.</li>
    <li>São recursos distintos. Airflow 3.4.1 exige permissão própria para leitura de Dag Bundles, que expõem arquivos e contagens do bundle.</li>
    <li>O isolamento multi-team é parcial e não garante isolamento forte de workloads; autores de DAG e recursos compartilhados ainda podem ter alcance além do esperado.</li>
    <li>Desativar a identidade no IdP, revogar token/sessão conforme suporte, remover roles e verificar credenciais e contas de serviço. A simples mudança de role pode não invalidar um JWT já emitido.</li>
   </ol>
  </details>
 </div>

 <div class="panel quiz">
  <h3>13. Quiz — avaliação da aula 28</h3>
  <p>Selecione uma alternativa por questão e confira seu entendimento.</p>
  <div class="question"><b>1. Qual componente centraliza autenticação e autorização no Airflow 3?</b>
   <label><input type="radio" name="q28a" value="a"> Executor</label>
   <label><input type="radio" name="q28a" value="b"> Auth Manager</label>
   <label><input type="radio" name="q28a" value="c"> Metadata DB isoladamente</label>
   <button class="btn" onclick="checkA28('q28a','b','r28a')">Corrigir</button><p class="result" id="r28a"></p>
  </div>
  <div class="question"><b>2. Qual afirmação sobre Simple Auth Manager é correta?</b>
   <label><input type="radio" name="q28b" value="a"> Permite criar qualquer role customizada.</label>
   <label><input type="radio" name="q28b" value="b"> É destinado a desenvolvimento e testes e possui papéis predefinidos.</label>
   <label><input type="radio" name="q28b" value="c"> Substitui o IAM do Google Cloud.</label>
   <button class="btn" onclick="checkA28('q28b','b','r28b')">Corrigir</button><p class="result" id="r28b"></p>
  </div>
  <div class="question"><b>3. Em qual Auth Manager o atributo DAG.access_control é aplicado?</b>
   <label><input type="radio" name="q28c" value="a"> FAB Auth Manager</label>
   <label><input type="radio" name="q28c" value="b"> Qualquer Auth Manager automaticamente</label>
   <label><input type="radio" name="q28c" value="c"> Somente Simple Auth Manager</label>
   <button class="btn" onclick="checkA28('q28c','a','r28c')">Corrigir</button><p class="result" id="r28c"></p>
  </div>
  <div class="question"><b>4. O que significa menor privilégio?</b>
   <label><input type="radio" name="q28d" value="a"> Conceder admin a todos os usuários internos.</label>
   <label><input type="radio" name="q28d" value="b"> Conceder somente as permissões necessárias para a função.</label>
   <label><input type="radio" name="q28d" value="c"> Compartilhar contas para reduzir cadastros.</label>
   <button class="btn" onclick="checkA28('q28d','b','r28d')">Corrigir</button><p class="result" id="r28d"></p>
  </div>
  <div class="question"><b>5. Qual é a postura correta diante do multi-team?</b>
   <label><input type="radio" name="q28e" value="a"> Considerar que garante isolamento total de execução.</label>
   <label><input type="radio" name="q28e" value="b"> Ignorar o Auth Manager compatível.</label>
   <label><input type="radio" name="q28e" value="c"> Usar com entendimento das limitações e avaliar ambientes separados para domínios de confiança distintos.</label>
   <button class="btn" onclick="checkA28('q28e','c','r28e')">Corrigir</button><p class="result" id="r28e"></p>
  </div>
 </div>

 <div class="panel">
  <h3>14. Checklist de conclusão</h3>
  <ul class="checklist">
   <li>Consigo explicar a diferença entre autenticação e autorização.</li>
   <li>Sei identificar o Auth Manager ativo em uma instalação.</li>
   <li>Entendo as diferenças entre Simple, FAB e Auth Managers externos.</li>
   <li>Consigo desenhar uma matriz de papéis e permissões por responsabilidade.</li>
   <li>Sei que DAG.access_control é específico do FAB Auth Manager.</li>
   <li>Entendo a permissão separada para Dag Bundles no Airflow 3.4.1.</li>
   <li>Sei testar acesso permitido e negado na UI e na API.</li>
   <li>Conheço as limitações do multi-team e o ciclo de revogação de sessões.</li>
  </ul>
  <div class="callout"><b>Próxima aula:</b> Aula 29 — Connections, Variables e gerenciamento de Secrets. Vamos aprofundar como armazenar e fornecer credenciais sem expor valores sensíveis a usuários ou workloads desnecessários.</div>
 </div>

 <div class="panel">
  <h3>Referências oficiais</h3>
  <ul>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/auth-manager/index.html" target="_blank" rel="noopener">Airflow 3.4.1 — Auth Manager</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/auth-manager/simple/index.html" target="_blank" rel="noopener">Airflow 3.4.1 — Simple Auth Manager</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/security/security_model.html" target="_blank" rel="noopener">Airflow 3.4.1 — Security Model</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/security/deprecated_permissions.html" target="_blank" rel="noopener">Airflow 3.4.1 — Deprecation Notice for permissions</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/multi-team.html" target="_blank" rel="noopener">Airflow 3.4.1 — Multi-Team</a></li>
   <li><a href="https://airflow.apache.org/docs/apache-airflow/3.4.1/release_notes.html" target="_blank" rel="noopener">Airflow 3.4.1 — Release Notes</a></li>
  </ul>
  <p class="note">Aula baseada na documentação da versão 3.4.1. Providers de autenticação têm ciclos de versão próprios; valide a matriz de compatibilidade do provider antes de instalar ou atualizar.</p>
 </div>
</section>
