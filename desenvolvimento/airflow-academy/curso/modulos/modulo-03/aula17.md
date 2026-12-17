## Objetivos de aprendizagem

- Comparar poke, reschedule e deferred.
- Escolher timeout e política de ausência de evento.
- Diagnosticar uma tarefa adiada sem confundir espera com processamento.

**Pré-requisitos:** Estados de tarefas, timeouts e arquitetura do Triggerer.

## Esperar também consome capacidade

Uma API de processamento aceitou um job que demora vinte minutos. Manter um processo de worker dormindo durante todo esse período reduz a capacidade para outras tarefas. Separe submissão, espera e confirmação de resultado. Uma resposta HTTP 200 na submissão não prova que o job terminou com sucesso.

## Três modelos

| Modelo | Onde espera | Uso típico |
| --- | --- | --- |
| poke | Processo do worker | Esperas curtas e previsíveis |
| reschedule | Scheduler reprograma novas verificações | Polling espaçado e simples |
| deferrable | Triggerer executa a espera assíncrona | Muitos jobs externos aguardando eventos |

No estado `deferred`, a tarefa normalmente libera worker e, por padrão, não ocupa slot do pool; esse comportamento do pool pode ser alterado na administração. O Triggerer precisa estar saudável e com as dependências da integração. A retomada volta a disputar capacidade de execução.

## O exemplo de espera temporal

O sensor abaixo é uma experiência local curta. Ele aguarda o instante agendado mais o delta e então libera a próxima tarefa. Não representa monitoramento de disponibilidade de arquivo nem garante um atraso exato de relógio em toda execução: atraso na fila e semântica temporal influenciam o instante observado.

{{arquivo:aula17_sensor.py}}

## Limites e falhas

`execution_timeout` limita uma execução da tarefa; `timeout` do sensor e o timeout de uma deferral têm semânticas próprias. Consulte o operador escolhido, especialmente ao trocar de modo. Defina um prazo de negócio e uma política para o evento que não chega. `soft_fail` transforma determinadas falhas em skip; não é apropriado quando a ausência do dado significa indisponibilidade do produto.

`async def` em uma função TaskFlow não é sinônimo de liberar o worker. Também não basta adicionar um parâmetro `deferrable=True` a qualquer função Python. Use operadores que implementam a interface de deferral. Triggers customizadas devem ser assíncronas, serializáveis e sem credenciais nos argumentos registrados.

## Laboratório guiado

1. Confirme que o Triggerer está em execução no Compose da aula 5.
2. Execute o exemplo e procure o estado `deferred`, depois sucesso e execução de `continuar`.
3. Repita com `deferrable=False` e compare a ocupação do worker. O teste é pequeno; não espere grande diferença de duração total.
4. Em um ambiente descartável, pare o Triggerer durante a espera e registre o sintoma. Restaure-o antes de concluir o laboratório.
5. Documente a investigação: Triggerer, logs do sensor, evento, fila da retomada e saúde do worker.
6. Para um arquivo obrigatório até 08h, proponha prazo de espera e alerta. Justifique por que skip pode ser incorreto.

## Exercícios e gabarito comentado

1. Uma tarefa deferred deveria manter o processo original em memória?

<details><summary>Consultar gabarito do exercício 1</summary><p>Não. Não dependa de variáveis locais; informações necessárias à retomada precisam integrar o contrato do operador.</p></details>

2. Por que um sensor pode esperar mesmo com workers ociosos?

<details><summary>Consultar gabarito do exercício 2</summary><p>A causa pode estar no Triggerer ou no evento externo, não na capacidade dos workers.</p></details>

3. Quando considerar reschedule?

<details><summary>Consultar gabarito do exercício 3</summary><p>Para verificações espaçadas quando a integração não oferece deferral ou o modelo de polling é suficiente.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. Quem conduz a espera de um operador deferrable?</p>
<label><input type="radio" name="aula17-quiz-1" value="a">API Server</label>
<label><input type="radio" name="aula17-quiz-1" value="b">Triggerer</label>
<label><input type="radio" name="aula17-quiz-1" value="c">Metadata DB</label>
<button type="button" data-quiz-name="aula17-quiz-1" data-answer="b" data-feedback="aula17-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula17-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>O Triggerer acompanha o evento; o Scheduler agenda a retomada no worker.</p></details>

<div class="quiz"><p>2. Uma corrotina Python libera sempre o slot do worker?</p>
<label><input type="radio" name="aula17-quiz-2" value="a">Sim</label>
<label><input type="radio" name="aula17-quiz-2" value="b">Só com XCom</label>
<label><input type="radio" name="aula17-quiz-2" value="c">Não</label>
<button type="button" data-quiz-name="aula17-quiz-2" data-answer="c" data-feedback="aula17-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula17-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>Assincronia dentro do processo e deferral são mecanismos diferentes.</p></details>

<div class="quiz"><p>3. Ausência de dado obrigatório deve sempre ser skip?</p>
<label><input type="radio" name="aula17-quiz-3" value="a">Não; depende do contrato</label>
<label><input type="radio" name="aula17-quiz-3" value="b">Sim</label>
<label><input type="radio" name="aula17-quiz-3" value="c">Só em produção</label>
<button type="button" data-quiz-name="aula17-quiz-3" data-answer="a" data-feedback="aula17-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula17-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>A ausência pode ser falha de negócio e precisar bloquear a publicação.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Deferrable Operators](https://airflow.apache.org/docs/apache-airflow/3.4.1/authoring-and-scheduling/deferring.html)
- [Sensores temporais](https://airflow.apache.org/docs/apache-airflow-providers-standard/1.22.1/sensors/datetime.html)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
