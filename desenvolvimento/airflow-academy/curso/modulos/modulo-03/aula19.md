## Objetivos de aprendizagem

- Combinar contrato de trabalho, mapping, branching e publicação.
- Escolher o comportamento para lista vazia e erro parcial.
- Definir critérios de recuperação sem mascarar falhas.

**Pré-requisitos:** Aulas 14–18; saber inspecionar instâncias mapeadas e estados skipped.

## Um pequeno sistema, com regras explícitas

O laboratório representa três arquivos recebidos para uma janela. A descoberta devolve referências e contagens, cada item é validado e o total é calculado antes de anunciar um Asset. Dados reais continuam fora de XCom. A tarefa de publicação é a fronteira de disponibilidade do produto.

Primeiro defina os contratos: um item precisa de uma URI não vazia e uma contagem inteira não negativa. Um resultado inválido bloqueia a publicação inteira neste cenário. Outros negócios poderiam colocar apenas aquele item em quarentena, mas isso exigiria anunciar que o produto é parcial. Nunca faça essa escolha silenciosamente.

{{arquivo:aula19_integrador.py}}

## Provar a recuperação

Não teste somente o caminho feliz. O manifesto vazio deve produzir uma decisão de ausência de trabalho, sem evento de produto publicado. Um item inválido deve falhar e impedir o outlet. Quando esse item é corrigido, a reexecução deve preservar a identidade da janela e não gerar cópias indiscriminadas dos objetos.

`max_active_runs=1` ajuda a evitar sobreposição neste exercício, mas não impede escritores externos no mesmo recurso. Na integração real, combine identidade de lote com staging isolada, política de concorrência e publicação idempotente. O resumo no XCom deve ser pequeno mesmo quando cada objeto físico for muito grande.

## Dividir para reutilizar

A função de validação do contrato pode morar em uma biblioteca testável. A DAG cuida de tempo, dependências e operações; a biblioteca cuida das regras dos dados. Parametrize o ambiente por configuração não sensível e resolva credenciais apenas em runtime. Evite gerar DAGs que fazem consultas durante a importação.

O exemplo não carrega GCS nem BigQuery. Seu resultado é uma especificação executável do grafo. O próximo módulo substitui as fronteiras simuladas por integrações e o projeto final reúne a implementação.

## Laboratório guiado

1. Execute a DAG e confirme total 6, três instâncias mapeadas e um evento de publicação.
2. Faça `descobrir` devolver uma lista vazia. O fluxo deve seguir `sem_trabalho`, sem publicar o Asset.
3. Insira uma contagem negativa e observe a falha de uma instância. A task `publicar` deve permanecer bloqueada.
4. Corrija o contrato e limpe o escopo necessário. Registre o que foi reexecutado e por quê.
5. Descreva a versão cloud: manifesto no GCS, tabelas de staging por janela e validação antes do MERGE.
6. Entregue DAG, tabela de cenários e runbook de uma página. Inclua quem decide se publicação parcial é aceitável.

## Exercícios e gabarito comentado

1. Por que não usar all_done em publicar?

<details><summary>Consultar gabarito do exercício 1</summary><p>Uma publicação com upstreams falhos quebraria o contrato do Asset. A regra de sucesso precisa representar a integridade do produto.</p></details>

2. A sequência de URIs é um dataset?

<details><summary>Consultar gabarito do exercício 2</summary><p>Não. Ela é o inventário de trabalho; os registros permanecem no storage.</p></details>

3. Como permitir publicação parcial?

<details><summary>Consultar gabarito do exercício 3</summary><p>Altere explicitamente o contrato, registre rejeições e indicadores de completude e faça os consumidores aceitarem essa semântica.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. O que bloqueia o evento neste contrato?</p>
<label><input type="radio" name="aula19-quiz-1" value="a">Um item inválido</label>
<label><input type="radio" name="aula19-quiz-1" value="b">Uma URI longa</label>
<label><input type="radio" name="aula19-quiz-1" value="c">Um log de informação</label>
<button type="button" data-quiz-name="aula19-quiz-1" data-answer="a" data-feedback="aula19-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula19-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>A publicação representa o lote completo e precisa esperar todas as validações.</p></details>

<div class="quiz"><p>2. O que deve entrar no XCom?</p>
<label><input type="radio" name="aula19-quiz-2" value="a">Todos os registros</label>
<label><input type="radio" name="aula19-quiz-2" value="b">Credenciais</label>
<label><input type="radio" name="aula19-quiz-2" value="c">Referências e contagens pequenas</label>
<button type="button" data-quiz-name="aula19-quiz-2" data-answer="c" data-feedback="aula19-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula19-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>O canal de metadados não substitui storage nem cofre de segredos.</p></details>

<div class="quiz"><p>3. Qual evidência comprova mais do que o caminho feliz?</p>
<label><input type="radio" name="aula19-quiz-3" value="a">Uma captura do Graph</label>
<label><input type="radio" name="aula19-quiz-3" value="b">Teste de falha e recuperação documentado</label>
<label><input type="radio" name="aula19-quiz-3" value="c">A quantidade de linhas do código</label>
<button type="button" data-quiz-name="aula19-quiz-3" data-answer="b" data-feedback="aula19-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula19-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>A recuperação demonstra que o contrato continua válido após um incidente.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Boas práticas](https://airflow.apache.org/docs/apache-airflow/3.4.1/best-practices.html)
- [Mapping](https://airflow.apache.org/docs/apache-airflow/3.4.1/authoring-and-scheduling/dynamic-task-mapping.html)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
