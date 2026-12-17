## Objetivos de aprendizagem

- Relacionar saúde técnica e entrega de dados.
- Configurar um Deadline Alert compatível com a versão.
- Projetar alertas acionáveis e recuperação com reconciliação.

**Pré-requisitos:** Aulas 22–24 e 40; logs remotos e indicadores de qualidade.

## O consumidor não recebe uma task verde

O produto do pipeline é um conjunto de dados disponível e correto. Duração, fila e sucesso de tasks ajudam a operar, mas não comprovam freshness, completude ou qualidade. Defina um SLI de negócio, por exemplo a proporção de janelas publicadas até o prazo e aprovadas nas validações. O SLO é a meta para esse indicador ao longo de um período.

Freshness precisa de uma definição: agora menos o timestamp de publicação não mede a mesma coisa que agora menos a última atualização da origem. Um reprocessamento pode renovar a publicação sem trazer dados novos. Meça os dois quando a distinção importar e não esconda um atraso da fonte com um timestamp recente do pipeline.

## Deadline Alerts no Airflow 3

O mecanismo de SLA do Airflow 2 foi removido. Airflow 3.4.1 oferece Deadline Alerts, ainda experimental. Uma referência mais um intervalo define o prazo. O exemplo mede a partir da entrada em fila e registra um aviso; não envia mensagem externa.

{{arquivo:plugins/academy_deadline.py}}

{{arquivo:dags/aula43_deadline.py}}

Copie o callback para plugins e a DAG para dags. O callback precisa ser importável onde será executado. A verificação do prazo e o processamento do aviso não são uma garantia de tempo real. A escolha de callback síncrono ou assíncrono muda dependências e o componente responsável.

## Alerta que vira ação

Inclua ambiente, produto, janela, severidade, execução, link de logs e primeira ação. Deduplicate por incidente, não apenas por tentativa. Em métricas, evite run_id e order_id como labels de alta cardinalidade; eles pertencem à correlação de logs.

O runbook começa pelo impacto no consumidor, localiza a janela e classifica falha técnica, autorização ou dado inválido. Corrija a causa, recupere o escopo idempotente e reconcilie contagens, valores e freshness. Uma mensagem de recuperação só deve ocorrer depois de confirmar o produto, não apenas depois de reiniciar o worker.

## Laboratório guiado

1. Defina um SLI, SLO, período e política de alerta para o pipeline de vendas.
2. Copie os dois arquivos e confirme a importação do callback no ambiente.
3. Execute a DAG de laboratório; a espera de 90 segundos serve apenas para provocar atraso controlado.
4. Procure o registro de deadline ultrapassado. Considere a cadência de avaliação e a fila do callback ao interpretar o horário.
5. Compare atraso técnico com freshness dos dados; nenhum dos dois substitui o outro.
6. Entregue um alerta de exemplo e execute um exercício de mesa com contenção, recuperação e reconciliação.

## Exercícios e gabarito comentado

1. Publicar hoje um dado antigo garante freshness da origem?

<details><summary>Consultar gabarito do exercício 1</summary><p>Não. Horário de publicação e timestamp da fonte medem propriedades diferentes.</p></details>

2. O callback deve imprimir todo o contexto?

<details><summary>Consultar gabarito do exercício 2</summary><p>Não. Selecione identificadores úteis e evite expor configurações ou dados sensíveis.</p></details>

3. Por que não usar run_id como label de métrica?

<details><summary>Consultar gabarito do exercício 3</summary><p>A cardinalidade cresce continuamente e pode prejudicar custo e operação do sistema de séries temporais.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. O que mede um SLI de negócio?</p>
<label><input type="radio" name="aula43-quiz-1" value="a">Cor da task</label>
<label><input type="radio" name="aula43-quiz-1" value="b">Entrega de dados conforme contrato</label>
<label><input type="radio" name="aula43-quiz-1" value="c">Tamanho do editor</label>
<button type="button" data-quiz-name="aula43-quiz-1" data-answer="b" data-feedback="aula43-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula43-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>A medida precisa refletir disponibilidade e qualidade para o consumidor.</p></details>

<div class="quiz"><p>2. Deadline Alerts em 3.4.1 são?</p>
<label><input type="radio" name="aula43-quiz-2" value="a">Experimentais</label>
<label><input type="radio" name="aula43-quiz-2" value="b">Substitutos do IAM</label>
<label><input type="radio" name="aula43-quiz-2" value="c">Um banco de dados</label>
<button type="button" data-quiz-name="aula43-quiz-2" data-answer="a" data-feedback="aula43-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula43-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>A API e a operação merecem validação na versão e imagem utilizadas.</p></details>

<div class="quiz"><p>3. Quando comunicar recuperação?</p>
<label><input type="radio" name="aula43-quiz-3" value="a">Ao reiniciar o worker</label>
<label><input type="radio" name="aula43-quiz-3" value="b">Ao limpar a task</label>
<label><input type="radio" name="aula43-quiz-3" value="c">Após reconciliar o produto</label>
<button type="button" data-quiz-name="aula43-quiz-3" data-answer="c" data-feedback="aula43-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula43-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>Recuperação operacional inclui o estado dos dados, não apenas componentes ativos.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Deadline Alerts](https://airflow.apache.org/docs/apache-airflow/3.4.1/howto/deadline-alerts.html)
- [Métricas](https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/logging-monitoring/metrics.html)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
