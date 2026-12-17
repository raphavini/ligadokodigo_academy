## Objetivos de aprendizagem

- Criar instâncias de tarefas a partir de uma lista produzida em runtime.
- Distinguir expand, partial e argumentos pareados.
- Controlar quantidade, pressão sobre serviços e custo do reduce.

**Pré-requisitos:** TaskFlow, XCom, pools e listas/dicionários Python.

## Uma tarefa por arquivo, sem consultar o storage durante o parsing

Imagine que cada janela recebe uma quantidade diferente de arquivos. Consultar GCS no topo do arquivo da DAG mistura descoberta de trabalho com parsing. A lista deve ser produzida por uma tarefa; o Scheduler poderá então expandir as instâncias mapeadas. A definição permanece estável mesmo quando chegam quantidades diferentes de objetos.

## Expandir com um contrato pequeno

`expand` recebe argumentos nomeados. Cada item deve ser serializável e pequeno: URI, identificador e tamanho, não o conteúdo inteiro do arquivo. `partial` fixa os argumentos comuns antes de expandir os demais. Para pares que não devem formar um produto cartesiano, forneça uma lista de dicionários com `expand_kwargs` em vez de expandir duas listas independentes.

O reduce recebe uma sequência preguiçosa dos resultados. Convertê-la indiscriminadamente em lista traz todos os valores para a memória de uma tarefa. Agregue metadados pequenos; persistência e processamento volumosos pertencem ao storage ou ao motor analítico.

{{arquivo:aula16_mapping.py}}

## Cardinalidade é uma decisão de capacidade

Mil arquivos não significam que mil tarefas são uma boa unidade de trabalho. A sobrecarga de agendamento, logs e operações externas pode superar o processamento. Agrupe arquivos em lotes quando necessário. `max_active_tis_per_dag` limita instâncias concorrentes da tarefa entre execuções, não apenas a lista atual. Pools protegem recursos compartilhados por várias DAGs. Confira também `max_map_length` na configuração do ambiente.

Uma lista vazia faz a tarefa mapeada ser ignorada. Planeje explicitamente a consequência para o reduce e para a publicação de um Asset. Não crie uma publicação de sucesso apenas para deixar o grafo verde.

## Laboratório guiado

1. Execute a DAG e encontre três valores de `map_index` na Grid.
2. Confirme o total esperado: três arquivos e 600 bytes declarados. Trata-se de metadado simulado; o exemplo não lê arquivos reais.
3. Faça a função de descoberta devolver `[]` e registre quais tarefas ficam `skipped`.
4. Faça um item levantar erro. Limpe apenas a instância afetada após corrigir a causa; observe que o reduce aguarda o resultado necessário.
5. Aumente a lista para 30 itens e observe o limite de duas instâncias ativas. Não use um serviço externo real para gerar carga.
6. Desenhe a estratégia de lotes para 100 mil objetos: tamanho de lote, limite de concorrência e manifesto externo.

## Exercícios e gabarito comentado

1. Duas listas passadas a expand são necessariamente percorridas em pares?

<details><summary>Consultar gabarito do exercício 1</summary><p>Não. A expansão pode representar combinações. Use expand_kwargs com dicionários quando cada par formar uma unidade.</p></details>

2. O limite por DAG substitui pools?

<details><summary>Consultar gabarito do exercício 2</summary><p>Não. Pools podem controlar a capacidade compartilhada por diferentes DAGs e consumidores.</p></details>

3. Por que não devolver DataFrames no mapping?

<details><summary>Consultar gabarito do exercício 3</summary><p>A lista de trabalho precisa ser pequena e serializável; dados grandes devem permanecer em storage externo.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. Quando a lista de trabalho deve ser descoberta?</p>
<label><input type="radio" name="aula16-quiz-1" value="a">Durante o parsing</label>
<label><input type="radio" name="aula16-quiz-1" value="b">Dentro de uma tarefa</label>
<label><input type="radio" name="aula16-quiz-1" value="c">No navegador do aluno</label>
<button type="button" data-quiz-name="aula16-quiz-1" data-answer="b" data-feedback="aula16-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula16-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>A descoberta em runtime evita I/O no parsing e permite listas diferentes por execução.</p></details>

<div class="quiz"><p>2. O que identifica cada instância mapeada?</p>
<label><input type="radio" name="aula16-quiz-2" value="a">map_index</label>
<label><input type="radio" name="aula16-quiz-2" value="b">Número da linha no arquivo</label>
<label><input type="radio" name="aula16-quiz-2" value="c">Uma DAG diferente</label>
<button type="button" data-quiz-name="aula16-quiz-2" data-answer="a" data-feedback="aula16-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula16-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>As instâncias compartilham task_id e são diferenciadas pelo índice do mapeamento.</p></details>

<div class="quiz"><p>3. Qual é um risco do reduce?</p>
<label><input type="radio" name="aula16-quiz-3" value="a">Nunca acessar XCom</label>
<label><input type="radio" name="aula16-quiz-3" value="b">Eliminar retries</label>
<label><input type="radio" name="aula16-quiz-3" value="c">Materializar resultados grandes em memória</label>
<button type="button" data-quiz-name="aula16-quiz-3" data-answer="c" data-feedback="aula16-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula16-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>A agregação deve ser proporcional à memória disponível e ao volume de metadados.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Dynamic Task Mapping](https://airflow.apache.org/docs/apache-airflow/3.4.1/authoring-and-scheduling/dynamic-task-mapping.html)
- [Pools](https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/pools.html)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
