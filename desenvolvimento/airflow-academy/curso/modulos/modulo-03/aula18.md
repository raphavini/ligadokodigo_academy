## Objetivos de aprendizagem

- Conectar DAGs por contratos de dados.
- Publicar eventos somente após validação e commit.
- Distinguir atualização de Asset de transporte, histórico e exatamente uma vez.

**Pré-requisitos:** Aulas 12, 14 e 17; diferenças entre data interval e horário de execução.

## O evento representa uma promessa de disponibilidade

Executar a DAG Silver às 07h não prova que a Bronze terminou às 06h59. Agendamento orientado a Assets expressa a dependência no produto de dados. O produtor anuncia que um recurso ficou disponível; o consumidor passa a ser elegível conforme sua expressão de agendamento.

A URI identifica um contrato lógico. Não coloque tokens, credenciais ou dados pessoais nessa identificação nem nos metadados do evento. Airflow não lê o storage apenas porque uma URI começa com `gs://`. Existência, schema, atualização e permissões precisam ser verificados pela implementação.

## Quando publicar

Associe `outlets` à tarefa que conclui a publicação validada. Colocar o outlet em uma tarefa de extração, antes do commit no destino, permite que consumidores iniciem sobre dados incompletos. O exemplo local anuncia um contrato simulado depois de uma verificação. Ele demonstra o mecanismo de eventos; a aula 45 aplica o padrão a uma carga GCS/BigQuery.

{{arquivo:aula18_assets.py}}

## Concorrência, reprocessamento e múltiplos produtos

Uma lista em `schedule=[asset_a, asset_b]` expressa a necessidade de atualizações dos recursos, não a leitura de duas tabelas na memória. Expressões de Assets podem modelar condições mais elaboradas, mas cada consumidor ainda precisa identificar quais partições processará.

Eventos não substituem um manifesto de lotes nem garantem uma execução por arquivo. Um consumidor pausado e múltiplas atualizações podem produzir um comportamento diferente de uma fila de mensagens. Para recuperar histórico, use um inventário durável de partições, controle de publicação e uma política explícita de backfill. Não derive automaticamente uma partição de `agora()`.

No Airflow 2 o conceito se chamava Dataset. Na autoria desta edição use `Asset` do SDK. Migrar exige revisar produtores, consumidores, contexto, eventos e autenticação, não apenas substituir uma palavra.

## Laboratório guiado

1. Coloque o arquivo nas DAGs e ative produtor e consumidor.
2. Execute manualmente `aula18_produtor`. Confira o evento e a execução de `aula18_consumidor`.
3. Faça a tarefa de validação falhar e confirme que não foi anunciado um novo sucesso de publicação.
4. Pause o consumidor, gere mais de uma atualização e estude a fila de eventos ao retomá-lo. Registre o comportamento da versão instalada, sem presumir equivalência a uma fila de mensagens.
5. Desenhe o manifesto real: produto, janela, URI física, checksum, instante de publicação e versão de transformação.
6. Entregue um plano para reprocessar uma partição antiga sem confundi-la com o dado mais recente.

## Exercícios e gabarito comentado

1. A URI do Asset faz upload de arquivo?

<details><summary>Consultar gabarito do exercício 1</summary><p>Não. Ela identifica um recurso lógico; a integração implementa leitura e escrita.</p></details>

2. Onde colocar o outlet de Gold?

<details><summary>Consultar gabarito do exercício 2</summary><p>Depois que validação e publicação Gold estiverem concluídas; o evento deve corresponder ao produto disponível.</p></details>

3. Um evento prova exactly-once?

<details><summary>Consultar gabarito do exercício 3</summary><p>Não. O consumidor precisa ser idempotente e controlar o escopo processado.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. Qual tarefa deve anunciar disponibilidade?</p>
<label><input type="radio" name="aula18-quiz-1" value="a">A que iniciou a extração</label>
<label><input type="radio" name="aula18-quiz-1" value="b">A que concluiu a publicação validada</label>
<label><input type="radio" name="aula18-quiz-1" value="c">Uma tarefa de retry</label>
<button type="button" data-quiz-name="aula18-quiz-1" data-answer="b" data-feedback="aula18-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula18-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>O evento deve representar disponibilidade real, não intenção de processamento.</p></details>

<div class="quiz"><p>2. schedule com dois Assets substitui qual componente?</p>
<label><input type="radio" name="aula18-quiz-2" value="a">Nenhum storage ou motor de processamento</label>
<label><input type="radio" name="aula18-quiz-2" value="b">BigQuery</label>
<label><input type="radio" name="aula18-quiz-2" value="c">GCS</label>
<button type="button" data-quiz-name="aula18-quiz-2" data-answer="a" data-feedback="aula18-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula18-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>O agendamento descreve dependências; os dados continuam nos serviços apropriados.</p></details>

<div class="quiz"><p>3. Como recuperar partições perdidas?</p>
<label><input type="radio" name="aula18-quiz-3" value="a">Esperar o próximo evento</label>
<label><input type="radio" name="aula18-quiz-3" value="b">Usar agora() como chave</label>
<label><input type="radio" name="aula18-quiz-3" value="c">Consultar inventário e reprocessar explicitamente</label>
<button type="button" data-quiz-name="aula18-quiz-3" data-answer="c" data-feedback="aula18-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula18-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>Eventos e inventário durável têm responsabilidades diferentes.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Assets](https://airflow.apache.org/docs/apache-airflow/3.4.1/authoring-and-scheduling/assets.html)
- [DAG Runs](https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/dag-run.html)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
