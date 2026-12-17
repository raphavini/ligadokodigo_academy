## Objetivos de aprendizagem

- Testar regras de negócio fora da DAG.
- Falhar a entrega quando o conjunto de DAGs não é importável.
- Distinguir teste unitário, parsing e integração real.

**Pré-requisitos:** Aulas 25 e 39; pytest e dependências compatíveis instalados no ambiente de validação.

## Cada teste deve responder uma pergunta

Um teste unitário verifica uma regra sem depender de GCP. Um teste de parsing confirma que o ambiente consegue importar o código. Um teste de estrutura verifica decisões relevantes do grafo. Nenhum desses prova que a service account possui acesso ao bucket real: isso exige integração controlada.

Separe a biblioteca de contratos do código de orquestração. Use entradas pequenas e explícitas para testar chave ausente, valor inválido, duplicação, atualização tardia e empate conflitante. Evite testes que apenas repetem literalmente a implementação; prefira invariantes de negócio.

## Parsing precisa falhar de verdade

{{arquivo:test_dags.py}}

O teste exige ao menos uma DAG para impedir sucesso vazio por diretório errado. DagBag é utilizado aqui como ferramenta de teste/inspeção, não como API de autoria dentro das tarefas. O ambiente de CI deve conter a versão correta do core e os providers usados.

{{arquivo:pyproject.toml}}

## Contratos do projeto final

O projeto da aula 45 fornece `academy_sales.py` e seus testes de normalização. O teste exige um vencedor determinístico por chave, rejeita conteúdo conflitante no mesmo instante e demonstra que uma atualização antiga não deve substituir a mais recente. Execute a biblioteca com Python antes de conectar Airflow e cloud.

## Integração com escopo

Prepare um projeto ou dataset de teste, uma identidade própria e dados sintéticos. Teste escrita permitida, negação conhecida, chamada de API, job e reconciliação do resultado. Use nomes de lote únicos e limpeza inventariada. Não execute testes de PR com acesso a produção ou com segredos de uma origem não confiável.

Uma pipeline de validação deve produzir evidências legíveis: versão, conjunto de testes, falhas, commit e limites da execução. Uma marca verde sem explicar o que foi testado pode criar confiança indevida.

## Laboratório guiado

1. No repositório do pipeline, coloque DAGs em `dags/` e testes em `tests/`.
2. Copie o arquivo de configuração e o teste de parsing e execute `python -m pytest tests`.
3. Introduza um import inexistente numa cópia de DAG; espere falha da CI.
4. Aponte temporariamente para uma pasta vazia e confirme que isso também falha.
5. Execute os testes da biblioteca da aula 45 e registre os casos de dados cobertos.
6. Descreva quais verificações ainda exigem Airflow runtime, APIs ou GCP e em qual ambiente rodarão.

## Exercícios e gabarito comentado

1. Um teste sem DAGs deveria passar?

<details><summary>Consultar gabarito do exercício 1</summary><p>Não para esta política. Ele pode esconder um caminho errado ou uma entrega vazia.</p></details>

2. Por que testar regras fora da DAG?

<details><summary>Consultar gabarito do exercício 2</summary><p>Para verificar a lógica com entradas controladas, sem trazer dependências operacionais para todos os testes.</p></details>

3. Parsing comprova IAM?

<details><summary>Consultar gabarito do exercício 3</summary><p>Não. Ele comprova importação no ambiente de validação, não autorização do runtime nas APIs.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. O que deve falhar a entrega?</p>
<label><input type="radio" name="aula42-quiz-1" value="a">Um import inválido</label>
<label><input type="radio" name="aula42-quiz-1" value="b">Um comentário</label>
<label><input type="radio" name="aula42-quiz-1" value="c">Uma tag de curso</label>
<button type="button" data-quiz-name="aula42-quiz-1" data-answer="a" data-feedback="aula42-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula42-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>A DAG precisa ser importável pelo ambiente alvo.</p></details>

<div class="quiz"><p>2. O que o teste de negócio precisa representar?</p>
<label><input type="radio" name="aula42-quiz-2" value="a">A cor da UI</label>
<label><input type="radio" name="aula42-quiz-2" value="b">Uma regra e suas fronteiras</label>
<label><input type="radio" name="aula42-quiz-2" value="c">A quantidade de arquivos</label>
<button type="button" data-quiz-name="aula42-quiz-2" data-answer="b" data-feedback="aula42-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula42-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>Asserções devem capturar resultados e erros relevantes ao contrato.</p></details>

<div class="quiz"><p>3. Onde testar acesso real?</p>
<label><input type="radio" name="aula42-quiz-3" value="a">No teste puro sem credencial</label>
<label><input type="radio" name="aula42-quiz-3" value="b">No texto do README</label>
<label><input type="radio" name="aula42-quiz-3" value="c">Em integração isolada e autorizada</label>
<button type="button" data-quiz-name="aula42-quiz-3" data-answer="c" data-feedback="aula42-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula42-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>Somente execução contra o recurso pode demonstrar aquela permissão.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Testes e boas práticas](https://airflow.apache.org/docs/apache-airflow/3.4.1/best-practices.html)
- [Task SDK](https://airflow.apache.org/docs/apache-airflow/3.4.1/public-airflow-interface.html)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
