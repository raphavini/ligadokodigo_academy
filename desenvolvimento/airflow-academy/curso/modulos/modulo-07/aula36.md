## Objetivos de aprendizagem

- Criar ambiente com configuração explícita.
- Acompanhar provisionamento e diagnóstico.
- Encerrar recursos sem presumir remoção automática de dados.

**Pré-requisitos:** Inventário da aula 35; projeto autorizado, billing e APIs habilitados; conta de ambiente preparada.

## Estabelecer o prazo antes de criar

Um laboratório gerenciado tem custo mesmo sem DAGs de negócio executando. Escolha responsável, prazo e orçamento antes de provisionar. Alertas de orçamento não são um limite rígido de gastos. Para estudar sem esse custo, mantenha os exercícios de Airflow local e execute esta prática somente quando o ambiente for necessário.

O script exige parâmetros e restringe o nome ao prefixo academy-lab-. Ele não habilita APIs nem concede papéis administrativos silenciosamente. Prepare esses requisitos com a identidade de provisionamento e confira as restrições organizacionais.

{{arquivo:criar_composer.sh}}

A imagem deve vir da lista suportada na região, e não de um número copiado do curso. A conta do ambiente merece planejamento: permissões excessivas ficam disponíveis ao código de DAG. A criação pode levar vários minutos; não dispare outra criação só porque a primeira chamada ainda está em andamento.

## Verificar prontidão

Depois de criado, confirme saúde dos componentes, acesso da UI, bucket de DAGs, autenticação e uma DAG pequena. Guarde nome, projeto, região e imagem. Uma página de login acessível não prova que workers conseguem ler os dados. Reutilize os testes positivos e negativos das aulas anteriores.

## Encerramento com inventário

{{arquivo:encerrar_composer.sh}}

A exclusão do ambiente não remove automaticamente seu bucket e logs. Registre o prefixo antes de excluir, preserve o que precisar e avalie os recursos remanescentes. Só remova objetos de um bucket comprovadamente descartável, conforme retenção e procedimento aprovado. Evite comandos recursivos genéricos em exemplos de limpeza.

Snapshots, logs e políticas de alerta também têm ciclo de vida. O relatório final deve mostrar o que foi removido, o que foi mantido deliberadamente e quem responde pelos custos restantes.

## Laboratório guiado

1. Complete o inventário da aula 35 e obtenha uma imagem suportada.
2. Defina as variáveis exigidas pelo script em um terminal Bash/WSL. Não cole segredos no arquivo.
3. Revise o comando e execute somente no projeto de laboratório autorizado.
4. Acompanhe a operação, confira a imagem e execute uma DAG pequena.
5. Registre o bucket de DAGs, os recursos criados e a evidência de acesso.
6. Encerre o ambiente pelo script e confira o resultado no serviço.
7. Examine bucket, logs, snapshots e alertas restantes; preserve ou remova cada item conforme o inventário. Entregue o relatório de encerramento.

## Exercícios e gabarito comentado

1. Um alerta de orçamento interrompe todos os recursos?

<details><summary>Consultar gabarito do exercício 1</summary><p>Não. Ele sinaliza consumo; limites e ações precisam ser planejados separadamente.</p></details>

2. Por que registrar o bucket antes da exclusão?

<details><summary>Consultar gabarito do exercício 2</summary><p>Para reconciliar dados e recursos que podem permanecer após remover o ambiente.</p></details>

3. Provisionamento lento significa que nada foi criado?

<details><summary>Consultar gabarito do exercício 3</summary><p>Não. Consulte a operação existente antes de repetir uma criação.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. De onde vem a versão da imagem?</p>
<label><input type="radio" name="aula36-quiz-1" value="a">Lista suportada da região</label>
<label><input type="radio" name="aula36-quiz-1" value="b">Sempre da versão local</label>
<label><input type="radio" name="aula36-quiz-1" value="c">Do nome da DAG</label>
<button type="button" data-quiz-name="aula36-quiz-1" data-answer="a" data-feedback="aula36-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula36-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>A disponibilidade do serviço é uma restrição própria.</p></details>

<div class="quiz"><p>2. Excluir o ambiente remove automaticamente o bucket?</p>
<label><input type="radio" name="aula36-quiz-2" value="a">Sim</label>
<label><input type="radio" name="aula36-quiz-2" value="b">Não</label>
<label><input type="radio" name="aula36-quiz-2" value="c">Só aos domingos</label>
<button type="button" data-quiz-name="aula36-quiz-2" data-answer="b" data-feedback="aula36-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula36-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>O inventário precisa abranger os recursos que permanecem.</p></details>

<div class="quiz"><p>3. Qual projeto usar?</p>
<label><input type="radio" name="aula36-quiz-3" value="a">Produção compartilhada sem revisão</label>
<label><input type="radio" name="aula36-quiz-3" value="b">Qualquer projeto aberto</label>
<label><input type="radio" name="aula36-quiz-3" value="c">Projeto autorizado e isolado de laboratório</label>
<button type="button" data-quiz-name="aula36-quiz-3" data-answer="c" data-feedback="aula36-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula36-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>Escopo e responsabilidade precisam ser definidos antes dos efeitos e custos.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Criar ambiente](https://docs.cloud.google.com/composer/docs/composer-3/create-environments)
- [Excluir ambiente](https://docs.cloud.google.com/composer/docs/composer-3/delete-environments)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
