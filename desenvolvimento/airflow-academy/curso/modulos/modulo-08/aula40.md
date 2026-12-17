## Objetivos de aprendizagem

- Comparar Local, Celery e Kubernetes sem confundir isolamento com segurança completa.
- Estimar concorrência e identificar o gargalo real.
- Proteger serviços compartilhados com pools e limites.

**Pré-requisitos:** Aulas 3, 11, 17 e 31; duração, fila e limites dos serviços externos.

## Capacidade começa pela carga, não pelo executor

Se chegam cinco tarefas por minuto e cada uma ocupa em média noventa segundos, a ocupação média é de 7,5 slots. Operar permanentemente a 100% deixa pouca margem para variação, retries e incidentes. Com alvo de utilização de 70%, a estimativa inicial é onze slots. Isso é um modelo de fila, não uma garantia de SLO.

{{arquivo:capacidade.py}}

Tempo de CPU, memória, I/O, volume e percentis também importam. Uma task que chama uma API por dez segundos tem perfil diferente de uma task que mantém um processo pesado por dez minutos. Separar processamento externo e espera deferrable pode melhorar mais que simplesmente adicionar workers.

## Comparar topologias

| Executor | Pergunta de planejamento |
| --- | --- |
| Local | Os recursos e a concorrência do host atendem a carga? |
| Celery | Filas, broker e workers estão dimensionados e observáveis? |
| Kubernetes | Criação de Pods, requests, limits e capacidade do cluster atendem a latência? |

Um Pod por tarefa não garante isolamento entre autores não confiáveis. Rede, credenciais, permissões e componentes de parsing continuam fazendo parte da fronteira de confiança. Revisite a aula 31 antes de tratar o executor como controle de segurança suficiente.

## Onde limitar

Paralelismo global, active runs, concorrência por tarefa e pools controlam escopos diferentes. Um pool pode limitar uma API compartilhada por várias DAGs mesmo quando há muitos workers. A prioridade não cria capacidade e não deve permitir que um backfill ocupe todos os slots de uma carga crítica.

Para um provedor que suporta duas chamadas concorrentes, onze slots de worker não autorizam onze chamadas simultâneas. Defina a capacidade do pool pelo contrato externo e observe fila, ocupação, retries e tempo de conclusão. Sensores adiados podem não ocupar o pool por padrão; configure isso conscientemente.

## Experimento controlado

Use tasks curtas e um sistema simulado, sem pressionar APIs de terceiros. Meça baseline, altere um limite por vez e compare a fila. Registre a hipótese antes do teste. Se mais workers não reduzem a fila, investigue pools, Scheduler, parsing, broker, limites de Pods e serviços externos.

## Laboratório guiado

1. Execute `python capacidade.py` e confirme a estimativa de onze slots.
2. Monte uma carga local curta com vinte tarefas e um pool de duas vagas.
3. Compare capacidade do pool, slots livres e número de tarefas running/queued.
4. Aumente workers sem mudar o pool: explique por que a API simulada não recebe mais concorrência.
5. Modele a execução simultânea de carga diária e backfill e reserve capacidade para o produto crítico.
6. Entregue cálculo, medições e uma decisão de executor com limitações.

## Exercícios e gabarito comentado

1. Onze slots garantem o prazo?

<details><summary>Consultar gabarito do exercício 1</summary><p>Não. A estimativa usa médias e precisa de validação com distribuição de duração, recursos e limites reais.</p></details>

2. Pool e worker controlam a mesma coisa?

<details><summary>Consultar gabarito do exercício 2</summary><p>Não. O worker oferece capacidade de execução; o pool pode proteger um serviço compartilhado.</p></details>

3. Kubernetes elimina a confiança nos autores?

<details><summary>Consultar gabarito do exercício 3</summary><p>Não. Código, identidade, rede e componentes compartilhados continuam relevantes.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. Qual demanda média resulta de 5 tasks/min e 90 s?</p>
<label><input type="radio" name="aula40-quiz-1" value="a">7,5 slots</label>
<label><input type="radio" name="aula40-quiz-1" value="b">90 slots</label>
<label><input type="radio" name="aula40-quiz-1" value="c">0,5 slot</label>
<button type="button" data-quiz-name="aula40-quiz-1" data-answer="a" data-feedback="aula40-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula40-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>Converta duração para 1,5 minuto e multiplique pela taxa de chegada.</p></details>

<div class="quiz"><p>2. Qual controle protege uma API entre DAGs?</p>
<label><input type="radio" name="aula40-quiz-2" value="a">Nome da DAG</label>
<label><input type="radio" name="aula40-quiz-2" value="b">Pool compartilhado</label>
<label><input type="radio" name="aula40-quiz-2" value="c">Cor da task</label>
<button type="button" data-quiz-name="aula40-quiz-2" data-answer="b" data-feedback="aula40-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula40-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>O pool representa uma capacidade externa comum.</p></details>

<div class="quiz"><p>3. O que fazer quando mais workers não ajudam?</p>
<label><input type="radio" name="aula40-quiz-3" value="a">Aumentar indefinidamente</label>
<label><input type="radio" name="aula40-quiz-3" value="b">Desligar logs</label>
<label><input type="radio" name="aula40-quiz-3" value="c">Investigar o gargalo</label>
<button type="button" data-quiz-name="aula40-quiz-3" data-answer="c" data-feedback="aula40-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula40-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>A capacidade efetiva pode estar limitada em outra camada.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Executores](https://airflow.apache.org/docs/apache-airflow/3.4.1/core-concepts/executor/index.html)
- [Pools](https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/pools.html)
- [Produção](https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/production-deployment.html)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
