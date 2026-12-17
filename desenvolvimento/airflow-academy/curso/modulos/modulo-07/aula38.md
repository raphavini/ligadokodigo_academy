## Objetivos de aprendizagem

- Delegar processamento pesado ao serviço Spark.
- Separar identidade de submissão e de execução.
- Acompanhar batch, qualidade e destino de saída.

**Pré-requisitos:** Aulas 17, 30 e 4.6; rede, conta de workload, buckets e APIs de laboratório.

## O worker submete; o Spark processa

Airflow coordena o batch, acompanha seu estado e libera etapas seguintes. Os registros não precisam atravessar XCom. O script PySpark lê do storage, valida o contrato, deduplica e grava Silver. O worker não deveria coletar o DataFrame distribuído para depois devolvê-lo como resultado.

Serverless remove parte da administração de clusters; não elimina configuração de rede, quotas, IAM e dependências. A conta que submete precisa criar o batch e atuar como a identidade autorizada quando exigido. A conta do workload lê entrada e código e grava a saída. Restrinja o escopo por recurso.

## Transformação com regra de qualidade

{{arquivo:transformar.py}}

O exemplo rejeita campos essenciais inválidos e conflitos de conteúdo para a mesma chave e instante. Duplicatas idênticas não são outro fato de negócio. Para fontes com uma sequência de atualização, use essa sequência como desempate. O exemplo utiliza actions Spark de validação e deve começar com um volume pequeno.

## A DAG do batch

{{arquivo:dag_batch.py}}

O nome do batch deriva do run_id para ajudar a localizar uma submissão após falha de comunicação. Consulte o batch existente antes de decidir repetir uma operação. O destino deve ser exclusivo do lote de laboratório; overwrite não é uma licença para substituir uma Silver compartilhada.

Configure versão de runtime e bibliotecas de acordo com a disponibilidade regional e registre-as no inventário. Na modalidade deferrable, Triggerer e provider precisam oferecer o suporte correspondente. Acompanhe logs e job/batch IDs fora da UI do Airflow para investigar trabalho que continue depois de uma falha do orquestrador.

## Laboratório guiado

1. Prepare um NDJSON com os campos do script e coloque-o no bucket de entrada.
2. Envie o script ao bucket de jobs e revise a conta, sub-rede e permissões.
3. Configure os parâmetros da DAG, com saída exclusiva, e execute o batch.
4. Confirme que o Spark gravou Parquet sem duplicatas por order_id.
5. Envie dois conteúdos diferentes para a mesma chave/updated_at. Espere falha de contrato, sem aceitar um vencedor arbitrário.
6. Localize o batch pelo identificador após simular uma interrupção da observação no Airflow.
7. Registre duração, recursos, arquivos produzidos e encerramento do laboratório.

## Exercícios e gabarito comentado

1. Por que não usar collect para devolver os dados?

<details><summary>Consultar gabarito do exercício 1</summary><p>Isso concentra o resultado distribuído no driver e depois no canal de metadados do Airflow, quebrando o desenho de processamento externo.</p></details>

2. Um batch ID estável garante ausência de duplicação?

<details><summary>Consultar gabarito do exercício 2</summary><p>Ele ajuda a localizar a operação, mas submissão, retomada e escrita ainda precisam de contratos idempotentes.</p></details>

3. O que fazer com empates de atualização conflitantes?

<details><summary>Consultar gabarito do exercício 3</summary><p>Rejeitar ou aplicar uma regra de negócio explícita; não escolher um resultado aleatório.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. Onde os registros grandes devem circular?</p>
<label><input type="radio" name="aula38-quiz-1" value="a">Entre storage e Spark</label>
<label><input type="radio" name="aula38-quiz-1" value="b">Pelo XCom</label>
<label><input type="radio" name="aula38-quiz-1" value="c">Pelo log</label>
<button type="button" data-quiz-name="aula38-quiz-1" data-answer="a" data-feedback="aula38-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula38-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>O Airflow troca metadados e coordena os serviços.</p></details>

<div class="quiz"><p>2. Quem lê o bucket durante o Spark?</p>
<label><input type="radio" name="aula38-quiz-2" value="a">Sempre o usuário da UI</label>
<label><input type="radio" name="aula38-quiz-2" value="b">A identidade do workload</label>
<label><input type="radio" name="aula38-quiz-2" value="c">O GitHub Pages</label>
<button type="button" data-quiz-name="aula38-quiz-2" data-answer="b" data-feedback="aula38-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula38-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>A permissão precisa existir para a conta que efetivamente executa o processamento.</p></details>

<div class="quiz"><p>3. Overwrite é seguro em qualquer prefixo?</p>
<label><input type="radio" name="aula38-quiz-3" value="a">Sim</label>
<label><input type="radio" name="aula38-quiz-3" value="b">Quando há só uma task</label>
<label><input type="radio" name="aula38-quiz-3" value="c">Não; o destino precisa ser isolado</label>
<button type="button" data-quiz-name="aula38-quiz-3" data-answer="c" data-feedback="aula38-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula38-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>Substituição ampla pode apagar resultados de outros lotes ou equipes.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Dataproc operators](https://airflow.apache.org/docs/apache-airflow-providers-google/23.1.0/operators/cloud/dataproc.html)
- [Serverless Spark](https://docs.cloud.google.com/dataproc-serverless/docs/overview)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
