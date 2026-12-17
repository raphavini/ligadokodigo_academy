## Objetivos de aprendizagem

- Entregar uma solução de vendas com arquivos, DAG, SQL e testes.
- Provar idempotência e política de atualizações atrasadas.
- Reconciliar dados e recuperar falhas sem antecipar um evento de sucesso.

**Pré-requisitos:** Módulos 1–7; Python, HTTP mock da aula 4.2, providers da aula 4.1, bucket e dataset exclusivos, ADC/IAM autorizados.

## O produto que será entregue

Uma API paginada fornece pedidos. Airflow grava os registros brutos em GCS, valida e normaliza os dados em Silver, carrega uma staging isolada por execução e publica tabelas no BigQuery. Um Asset só é atualizado depois da validação de Gold. O produto inclui uma visão diária de pedidos e valor pago, sem movimentar o dataset pelo XCom.

A referência tem limites didáticos: até dez mil registros, cinco MiB por lote e uma janela de no máximo um dia UTC. Para volumes maiores, substitua a extração em worker por um serviço externo e use Spark/BigQuery para processamento. Não remova os limites apenas para fazer um lote grande caber.

## Plano de trabalho: 20 horas

| Etapa | Tempo reservado |
| --- | --- |
| Contrato, arquitetura e inventário | 2h |
| Ambiente, API e identidades | 3h |
| Bronze e normalização Silver | 4h |
| Staging e publicação BigQuery | 3h |
| Testes de falha e recuperação | 4h |
| Observabilidade e runbook | 2h |
| Reconciliação, limpeza e apresentação | 2h |

## Contratos de dados

order_id é uma string não vazia; amount é um valor finito entre zero e um bilhão, arredondado para centavos com ROUND_HALF_UP. updated_at precisa ter fuso. status pertence a paid, pending ou cancelled. A atualização mais recente vence por chave. Conteúdos diferentes no mesmo instante são conflito, não uma oportunidade de escolher aleatoriamente.

A normalização ordena o resultado e preserva valores monetários como strings decimais antes da conversão para NUMERIC no BigQuery. A Bronze mantém os registros recebidos antes dessa transformação. O mock da aula 4.2 devolve seis pedidos de 01/jan/2026 e soma 210; utilize a janela padrão para esse conjunto. Uma API real deve respeitar os filtros de início e fim. O pipeline rejeita um registro devolvido fora da janela.

{{arquivo:dags/academy_sales.py}}

## Preparar o ambiente

Use o Compose e a imagem com constraints da aula 4.1. Inicie o mock da aula 4.2 e configure a Connection HTTP `vendas_api` com um endereço alcançável pelo worker. Configure `google_cloud_default` para a identidade autorizada e use bucket e dataset compatíveis em localização. Os identificadores do exemplo precisam ser substituídos por recursos próprios de laboratório.

A identidade runtime precisa criar/ler os objetos do laboratório, criar jobs no projeto de execução e editar somente o dataset escolhido. Não conceda Owner para contornar um erro. Faça o teste de negação da aula 33 antes do pipeline. O dataset precisa existir; tabelas de Silver/Gold são criadas pelo SQL.

Mantenha esta estrutura no repositório do pipeline: `dags/academy_sales.py`, `dags/projeto_vendas.py`, `dags/sql/` e `tests/`. O diretório SQL precisa acompanhar a DAG na implantação, pois é um template local do artefato de código.

## Orquestração e metadados

{{arquivo:dags/projeto_vendas.py}}

A extração tem paginação limitada, timeout, classificação de erros e limite de bytes. A task Silver confere o checksum e rejeita o contrato inválido. Os dados ficam no GCS; o manifesto no XCom contém referências e contagens. Nomes por run_id ajudam a recuperar retries e staging dedicada evita misturar execuções. Escritas Bronze desse laboratório pressupõem uma origem repetível para a mesma janela; para arquivo imutável real, acrescente as precondições de geração estudadas na aula 21.

A DAG é manual para manter a janela explícita durante o laboratório. Ao automatizar, derive início e fim da timetable escolhida e preserve a semântica semiaberta. Não troque a janela por agora() no meio da recuperação.

## Publicar sem regredir dados

{{arquivo:dags/sql/publicar.sql}}

Silver e Gold têm uma linha vigente por chave. Uma versão antiga não substitui uma nova. Empates conflitantes com a Silver já publicada são bloqueados. As duas atualizações de dados são agrupadas em uma transação; a visão é criada fora dela. A visão agrupa pela data de atualização, não pela data de criação do pedido: esse significado deve constar no dicionário de dados.

{{arquivo:dags/sql/validar.sql}}

Uma falha depois do MERGE e antes do reconhecimento da task pode levar a nova execução. O SQL preserva o estado de negócio por chave, mas a submissão repetida ainda pode ter custo. Registre job IDs e confira o estado externo quando a resposta for perdida. Mantenha um inventário de staging por lote e remova tabelas antigas conforme a política de retenção, sem apagar evidências de um incidente em investigação.

## Testes que acompanham a referência

{{arquivo:tests/test_sales.py}}

{{arquivo:tests/test_dags.py}}

Na raiz do projeto de pipeline, `python -m unittest discover -s tests` executa os oito casos puros da regra de dados sem instalar Airflow. Já `python -m pytest tests` no ambiente de validação com core/providers também executa o teste de parsing e do grafo. Não apresente a primeira execução como prova da segunda ou da integração cloud.

## Critérios de entrega e avaliação

| Item | Pontos |
| --- | --- |
| Contrato, janela e arquitetura | 15 |
| Bronze rastreável e Silver validada | 20 |
| Gold idempotente e atualização monotônica | 20 |
| Testes de falha, recuperação e reconciliação | 20 |
| Identidade, segredos e acessos negados | 10 |
| Observabilidade, runbook e inventário | 10 |
| Documentação e limpeza de recursos | 5 |

São obrigatórios, independentemente da pontuação: não divulgar segredos; não duplicar o lote em uma reexecução; não publicar um Asset após falha de qualidade. Apresente os limites da solução e o que ainda precisa de execução real antes de produção.

## Laboratório guiado

1. Baixe os arquivos mantendo a estrutura de diretórios. Prepare mock, imagem, bucket, dataset e identidades.
2. Execute os testes puros. Depois execute parsing/estrutura no ambiente Airflow com pytest.
3. Dispare a DAG com a janela padrão e os recursos do laboratório. Espere seis chaves e soma 210 em Gold; o manifesto não deve conter os registros.
4. Reexecute a mesma janela: seis chaves e soma 210 devem permanecer. Compare também Silver e a visão diária.
5. Provoque falha depois de gravar Bronze, antes de carregar staging, e recupere a mesma execução. Registre o caminho e checksum utilizados.
6. Insira um registro negativo ou conflito no mesmo timestamp. Preserve Bronze para investigação, bloqueie publicação e confira ausência de evento de sucesso.
7. Envie uma atualização mais nova e depois uma versão antiga. O estado Gold não pode regredir.
8. Confirme logs sem segredos, job IDs, métricas de completude e freshness, alertas e runbook.
9. Faça a revisão final de IAM e inventário e limpe os recursos descartáveis. Entregue evidências, não apenas uma captura do Graph.

## Exercícios e gabarito comentado

1. Por que o teste mais importante inclui reexecução?

<details><summary>Consultar gabarito do exercício 1</summary><p>Porque falhas entre efeito externo e reconhecimento da task são normais. O estado de negócio precisa continuar consistente.</p></details>

2. Como lidar com fonte fora da janela?

<details><summary>Consultar gabarito do exercício 2</summary><p>Rejeitar a violação do contrato e investigar o filtro ou semântica da origem antes de publicar.</p></details>

3. A execução dos testes Python prova o GCP?

<details><summary>Consultar gabarito do exercício 3</summary><p>Não. Ela demonstra as regras puras exercitadas; Airflow runtime, credenciais, rede e SQL BigQuery exigem os respectivos testes de integração.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. Quando o Asset deve ser atualizado?</p>
<label><input type="radio" name="aula45-quiz-1" value="a">Depois de extrair</label>
<label><input type="radio" name="aula45-quiz-1" value="b">Depois de validar Gold</label>
<label><input type="radio" name="aula45-quiz-1" value="c">Ao começar o MERGE</label>
<button type="button" data-quiz-name="aula45-quiz-1" data-answer="b" data-feedback="aula45-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula45-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>O evento precisa representar o produto reconciliado e disponível.</p></details>

<div class="quiz"><p>2. O que uma atualização antiga pode fazer?</p>
<label><input type="radio" name="aula45-quiz-2" value="a">Regredir o valor atual</label>
<label><input type="radio" name="aula45-quiz-2" value="b">Apagar a chave</label>
<label><input type="radio" name="aula45-quiz-2" value="c">Ser ignorada conforme a regra monotônica</label>
<button type="button" data-quiz-name="aula45-quiz-2" data-answer="c" data-feedback="aula45-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula45-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>O contrato preserva o maior updated_at e rejeita empate conflitante.</p></details>

<div class="quiz"><p>3. O que constitui a entrega final?</p>
<label><input type="radio" name="aula45-quiz-3" value="a">Código, testes, evidências e runbook</label>
<label><input type="radio" name="aula45-quiz-3" value="b">Somente a DAG</label>
<label><input type="radio" name="aula45-quiz-3" value="c">Um token de acesso</label>
<button type="button" data-quiz-name="aula45-quiz-3" data-answer="a" data-feedback="aula45-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula45-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>Uma solução operável inclui contratos, recuperação, segurança e validação do resultado.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Boas práticas](https://airflow.apache.org/docs/apache-airflow/3.4.1/best-practices.html)
- [Assets](https://airflow.apache.org/docs/apache-airflow/3.4.1/authoring-and-scheduling/assets.html)
- [BigQuery MERGE](https://docs.cloud.google.com/bigquery/docs/reference/standard-sql/dml-syntax#merge_statement)
- [GCS preconditions](https://docs.cloud.google.com/storage/docs/request-preconditions)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
