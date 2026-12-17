## Objetivos de aprendizagem

- Modelar decisões com uma saída explícita para ausência de dados.
- Escolher uma regra de convergência que aceite caminhos ignorados.
- Diferenciar agrupamento visual, dependência e isolamento.

**Pré-requisitos:** Aulas 8, 11 e 14; ambiente local com provider standard.

## O problema: um caminho precisa ficar sem executar

Uma carga de vendas pode receber um lote vazio. Publicar uma tabela vazia e fingir que houve ingestão não é equivalente a registrar “sem dados”. Modele dois resultados operacionais: publicar um lote válido ou encerrar sem publicação. Uma falha de schema é um terceiro caso: deve falhar, não ser confundida com ausência de dados.

## Como a decisão se propaga

Uma tarefa `@task.branch` devolve o identificador de uma tarefa downstream, ou uma lista de identificadores. O retorno seleciona caminhos; não executa Python remotamente por conta própria. As tarefas dos caminhos não escolhidos são marcadas como `skipped`. Em Task Groups, os IDs normalmente recebem o prefixo do grupo: `carga.validar` é diferente de `validar`.

A regra padrão `all_success` exige sucesso dos upstreams. Depois de uma ramificação, isso frequentemente impede uma convergência legítima. `none_failed_min_one_success` aceita upstreams ignorados, exige pelo menos um sucesso e continua bloqueando falhas. `all_done` serve para ações que precisam acontecer após estados terminais, mas não prova que houve publicação válida. Usá-la na última tarefa pode esconder a falha do trabalho de negócio ao avaliar uma execução.

## Agrupar não é isolar

Task Group organiza o grafo e os nomes. Não cria um novo processo, uma transação ou uma fronteira de segurança. Uma política de retry continua pertencendo às tarefas. O exemplo usa operadores vazios para estudar estados sem depender de GCP; na integração, validar e publicar serão tarefas reais.

{{arquivo:aula15_branching.py}}

## E o ShortCircuit?

`@task.short_circuit` é útil quando uma condição booleana pode cancelar o restante de uma cadeia. Revise `ignore_downstream_trigger_rules`: ignorar todas as regras downstream é diferente de ignorar apenas os filhos diretos e permitir que outras regras sejam avaliadas. Para dois caminhos com efeitos distintos, branching costuma tornar o contrato mais claro.

## Laboratório guiado

1. Salve o arquivo em `dags/`, aguarde o parsing e confira os IDs no Graph.
2. Dispare com `quantidade=10`: `carga.validar` e `carga.publicar` devem ter sucesso, `sem_dados` deve ser ignorada e `concluir` deve executar.
3. Dispare com `quantidade=0`: o grupo deve ser ignorado e `sem_dados` deve executar.
4. Troque a regra de `concluir` para `all_success`, repita e explique o novo estado.
5. Restaure a regra e substitua `publicar` por uma tarefa que lança `ValueError`. A convergência não deve transformar a carga em sucesso.
6. Entregue uma tabela com cada cenário e os estados observados. Não basta apresentar apenas o desenho do grafo.

## Exercícios e gabarito comentado

1. O branch pode retornar somente "validar" neste exemplo?

<details><summary>Consultar gabarito do exercício 1</summary><p>Não. A tarefa foi criada no grupo carga; o ID esperado é carga.validar.</p></details>

2. Por que não usar all_done para concluir?

<details><summary>Consultar gabarito do exercício 2</summary><p>Porque essa regra aceita upstreams que falharam. O encerramento de negócio deve preservar a falha da carga.</p></details>

3. Um Task Group garante uma transação única?

<details><summary>Consultar gabarito do exercício 3</summary><p>Não. Transações e compensações precisam ser implementadas nos sistemas de destino.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. Qual regra aceita skips, bloqueia falhas e exige sucesso?</p>
<label><input type="radio" name="aula15-quiz-1" value="a">all_done</label>
<label><input type="radio" name="aula15-quiz-1" value="b">none_failed_min_one_success</label>
<label><input type="radio" name="aula15-quiz-1" value="c">all_failed</label>
<button type="button" data-quiz-name="aula15-quiz-1" data-answer="b" data-feedback="aula15-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula15-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>A segunda regra representa a convergência desejada. all_done verifica término, não sucesso.</p></details>

<div class="quiz"><p>2. Task Group oferece qual capacidade?</p>
<label><input type="radio" name="aula15-quiz-2" value="a">Agrupamento e prefixo de IDs</label>
<label><input type="radio" name="aula15-quiz-2" value="b">Sandbox de código</label>
<label><input type="radio" name="aula15-quiz-2" value="c">Rollback automático</label>
<button type="button" data-quiz-name="aula15-quiz-2" data-answer="a" data-feedback="aula15-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula15-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>Task Group organiza a definição; isolamento e transações dependem da infraestrutura e dos serviços.</p></details>

<div class="quiz"><p>3. Um lote com schema inválido deve seguir qual política?</p>
<label><input type="radio" name="aula15-quiz-3" value="a">Virar lote vazio</label>
<label><input type="radio" name="aula15-quiz-3" value="b">Publicar sem validação</label>
<label><input type="radio" name="aula15-quiz-3" value="c">Falhar ou ir para quarentena conforme contrato</label>
<button type="button" data-quiz-name="aula15-quiz-3" data-answer="c" data-feedback="aula15-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula15-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>Ausência de dados e dados inválidos exigem decisões diferentes.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [DAGs e controle de fluxo](https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/dags.html)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
