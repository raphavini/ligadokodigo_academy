## Objetivos de aprendizagem

- Implantar recursos isolados para um runtime com ADC.
- Comprovar acessos permitidos e negados.
- Registrar remoção dos recursos e evidências sem segredos.

**Pré-requisitos:** Aulas 29–32 e 4.4; projeto de laboratório, conta runtime existente e identidade de provisionamento separada.

## Arquitetura do laboratório

Você utilizará o Airflow local da aula 5 com acesso a um bucket dedicado no GCP. O objetivo é validar uma fronteira de identidade antes de migrar para o Composer. Não é uma instalação completa de produção do Airflow no GCP: provisionamento de Composer e operação gerenciada são abordados no módulo 7.

A identidade de provisionamento cria o bucket e a política IAM. A identidade runtime consegue operar apenas nos objetos do bucket de laboratório. Um segundo bucket existente, sem permissão para o runtime, representa o limite que deve ser negado. Ele não precisa conter dados sensíveis.

## Infraestrutura mínima e revisável

{{arquivo:main.tf}}

Execute `terraform init`, `terraform plan -out=plano` e revise o projeto, região, conta e bucket antes de aplicar o plano. Não versione estado local com dados sensíveis nem credenciais; no trabalho real, use backend de estado com acesso controlado. Esta configuração presume APIs habilitadas e uma conta runtime já criada, sem criar chaves.

## Teste positivo e negativo no runtime

{{arquivo:dag_probe_seguro.py}}

Configure ADC/impersonation conforme a aula 30 no processo que executa a task. Não presuma que o login da sua máquina foi transferido para todos os containers. Em um ambiente gerenciado, utilize a identidade do workload e a configuração suportada pelo serviço.

O teste negativo só aceita uma negação explícita. Bucket inexistente, rede indisponível ou credencial inválida não comprovam menor privilégio. O teste deve falhar se o runtime conseguir listar o bucket proibido. Não execute esse diagnóstico contra recursos de terceiros.

## Evidências e encerramento

Registre principal efetivo, recursos permitidos, negação observada, run_id, instante e revisão de IAM, sem exportar tokens. Logs de auditoria complementam o diagnóstico; a visibilidade depende da configuração de auditoria do projeto.

Antes de destruir, confira o inventário e remova apenas o objeto de teste pelo URI retornado. O bucket não permite destruição automática com objetos para evitar apagar dados por engano. Depois da limpeza, gere e revise um plano de destruição. A conclusão exige confirmar que o bucket descartável foi removido e que as políticas temporárias deixaram de existir.

## Laboratório guiado

1. Escolha um projeto descartável, região e nomes exclusivos; confirme quem provisiona e quem executa.
2. Passe as variáveis Terraform sem gravar segredos e revise o plano.
3. Prepare a identidade runtime com ADC ou impersonation e a conexão Google do Airflow.
4. Configure os buckets permitido e proibido e execute a DAG.
5. Espere sucesso de escrita no permitido e retorno `negado` no teste negativo. Qualquer outro erro precisa de investigação.
6. Confirme os eventos de auditoria e execute novamente após revisar a matriz de IAM.
7. Apague somente o objeto do teste, destrua os recursos do laboratório e guarde evidência da limpeza.

## Exercícios e gabarito comentado

1. Por que não testar apenas a escrita permitida?

<details><summary>Consultar gabarito do exercício 1</summary><p>Ela comprova capacidade, não ausência de privilégios indevidos. O acesso que deveria ser negado também precisa ser testado.</p></details>

2. 404 no bucket proibido prova segurança?

<details><summary>Consultar gabarito do exercício 2</summary><p>Não. O recurso pode não existir ou a resposta pode ser ambígua. Prepare um recurso conhecido e uma política verificável.</p></details>

3. Por que separar provisionador e runtime?

<details><summary>Consultar gabarito do exercício 3</summary><p>O runtime não precisa das permissões usadas para administrar infraestrutura e políticas de acesso.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. O que constitui a evidência negativa esperada?</p>
<label><input type="radio" name="aula33-quiz-1" value="a">Timeout</label>
<label><input type="radio" name="aula33-quiz-1" value="b">Negação explícita de autorização</label>
<label><input type="radio" name="aula33-quiz-1" value="c">Erro de sintaxe</label>
<button type="button" data-quiz-name="aula33-quiz-1" data-answer="b" data-feedback="aula33-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula33-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>Uma indisponibilidade não demonstra a política de acesso.</p></details>

<div class="quiz"><p>2. Onde a credencial precisa estar disponível?</p>
<label><input type="radio" name="aula33-quiz-2" value="a">No processo runtime autorizado</label>
<label><input type="radio" name="aula33-quiz-2" value="b">No GitHub público</label>
<label><input type="radio" name="aula33-quiz-2" value="c">No XCom</label>
<button type="button" data-quiz-name="aula33-quiz-2" data-answer="a" data-feedback="aula33-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula33-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>O processo que chama a API precisa resolver a identidade adequada sem expor segredo.</p></details>

<div class="quiz"><p>3. Qual recurso pode ser removido no encerramento?</p>
<label><input type="radio" name="aula33-quiz-3" value="a">Qualquer bucket do projeto</label>
<label><input type="radio" name="aula33-quiz-3" value="b">O bucket proibido de outra equipe</label>
<label><input type="radio" name="aula33-quiz-3" value="c">Somente o recurso descartável inventariado</label>
<button type="button" data-quiz-name="aula33-quiz-3" data-answer="c" data-feedback="aula33-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula33-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>A limpeza precisa respeitar propriedade e escopo do laboratório.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [GCS IAM](https://docs.cloud.google.com/storage/docs/access-control/iam-roles)
- [ADC](https://docs.cloud.google.com/docs/authentication/application-default-credentials)
- [Secrets backend](https://airflow.apache.org/docs/apache-airflow/3.4.1/security/secrets/secrets-backend/index.html)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
