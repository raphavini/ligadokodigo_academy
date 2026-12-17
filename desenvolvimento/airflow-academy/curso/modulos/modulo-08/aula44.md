## Objetivos de aprendizagem

- Planejar atualização como mudança de código, dados e plataforma.
- Distinguir versionamento de definição de disponibilidade de código.
- Definir critérios de go/no-go e rollback praticável.

**Pré-requisitos:** Aulas 32, 37, 41 e 42; inventário de versões e backup recuperável.

## Atualização tem mais de um estado

Uma mudança pode envolver core, providers, Python, schema do metadata DB, configuração e código das DAGs. Atualizar só o pacote de um componente pode criar uma instalação inconsistente. Mantenha uma matriz antes/depois e valide o conjunto em homologação.

DAG Bundles ajudam a distribuir e versionar o código conforme o backend configurado. O versionamento da definição não é, por si só, garantia de que todo worker tem todas as dependências históricas. Confira como a instalação obtém a versão exigida e como trata execuções iniciadas antes da mudança.

## Um plano verificável

{{arquivo:plano_mudanca.json}}

Preencha o plano com versões reais e um ponto de restauração testado. Consulte release notes do core, dos providers e do ambiente gerenciado. Antes da mudança, avalie tarefas em execução, filas, backfills e jobs externos que continuarão mesmo se o Scheduler parar.

## A migração do banco

No Airflow 3, o comando administrativo é `airflow db migrate`, executado pelo processo de implantação compatível com a topologia. Não o rode de dentro de uma task e não dê credencial de banco aos workers para facilitar a operação. Em Helm ou serviços gerenciados, o mecanismo de atualização pode já incluir essa etapa.

Downgrade de pacote não é automaticamente rollback do schema. Pode ser necessário restaurar backup e reconciliar efeitos ocorridos depois dele. Não prometa reversão instantânea sem um ensaio. Uma mudança destrutiva de dados de negócio também exige estratégia própria.

## Liberar em etapas

Contenha novos disparos quando o procedimento exigir, preserve evidências, aplique a mudança e verifique componentes, parsing, smoke e integrações críticas. Use um lote pequeno antes de reabrir a cadência. Decida previamente limites de erro, tempo máximo e responsáveis por interromper.

Rollback e correção para frente são opções diferentes. Escolha pelo estado real dos dados, compatibilidade e prazo do consumidor. Encerrar a janela de manutenção sem reconciliar produto e recursos externos deixa o incidente apenas menos visível.

## Laboratório guiado

1. Preencha o plano para uma atualização hipotética de core/provider, sem alterar produção.
2. Identifique mudanças de API, comportamento e schema nas release notes.
3. Restaure um ambiente de homologação e execute os testes da aula 42.
4. Simule uma incompatibilidade de pacote e aplique o critério de no-go.
5. Faça um exercício de reversão com backup em ambiente descartável.
6. Entregue tempos medidos, estado das execuções em voo e critérios de reabertura.

## Exercícios e gabarito comentado

1. Reverter a imagem basta para qualquer mudança?

<details><summary>Consultar gabarito do exercício 1</summary><p>Não. Banco, configuração e efeitos nos dados podem exigir outras ações e reconciliação.</p></details>

2. Quem deve migrar o banco?

<details><summary>Consultar gabarito do exercício 2</summary><p>O mecanismo de implantação/administração apropriado, não uma tarefa de negócio.</p></details>

3. Bundle elimina a necessidade de validar dependências?

<details><summary>Consultar gabarito do exercício 3</summary><p>Não. A versão de código precisa estar disponível e ser compatível com o runtime que a executa.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. Qual comando substitui db upgrade no fluxo atual?</p>
<label><input type="radio" name="aula44-quiz-1" value="a">airflow db migrate</label>
<label><input type="radio" name="aula44-quiz-1" value="b">airflow dags delete</label>
<label><input type="radio" name="aula44-quiz-1" value="c">pip freeze</label>
<button type="button" data-quiz-name="aula44-quiz-1" data-answer="a" data-feedback="aula44-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula44-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>Migrations fazem parte da atualização administrativa da plataforma.</p></details>

<div class="quiz"><p>2. O que deve existir antes do rollout?</p>
<label><input type="radio" name="aula44-quiz-2" value="a">Somente uma tag</label>
<label><input type="radio" name="aula44-quiz-2" value="b">Critérios de interrupção e recuperação</label>
<label><input type="radio" name="aula44-quiz-2" value="c">Uma captura da UI</label>
<button type="button" data-quiz-name="aula44-quiz-2" data-answer="b" data-feedback="aula44-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula44-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>A equipe precisa saber quando parar e como recuperar.</p></details>

<div class="quiz"><p>3. O que reconciliar após rollback?</p>
<label><input type="radio" name="aula44-quiz-3" value="a">Somente a cor do dashboard</label>
<label><input type="radio" name="aula44-quiz-3" value="b">Nada</label>
<label><input type="radio" name="aula44-quiz-3" value="c">Estado e efeitos externos ocorridos</label>
<button type="button" data-quiz-name="aula44-quiz-3" data-answer="c" data-feedback="aula44-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula44-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>Restaurar metadados pode deixar diferenças em relação a jobs e dados já publicados.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Atualização](https://airflow.apache.org/docs/apache-airflow/3.4.1/installation/upgrading.html)
- [DAG Bundles](https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/dag-bundles.html)
- [Release notes](https://airflow.apache.org/docs/apache-airflow/3.4.1/release_notes.html)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
