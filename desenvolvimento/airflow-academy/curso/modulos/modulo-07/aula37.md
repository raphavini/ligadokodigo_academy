## Objetivos de aprendizagem

- Publicar uma revisão identificável.
- Separar deploy de código de instalação de pacotes.
- Conferir parsing, execução e rollback no ambiente gerenciado.

**Pré-requisitos:** Aulas 25, 32 e 36; ambiente Composer de laboratório disponível.

## Upload não é implantação concluída

Copiar um arquivo para o bucket de DAGs inicia a descoberta do código. Ainda é preciso confirmar importação, revisão presente, dependências e execução. O inventário de publicação deve relacionar commit, arquivos, ambiente e validação pós-deploy.

A identidade de deploy escreve apenas no prefixo autorizado de DAGs e nos recursos necessários ao procedimento. Ela não precisa receber os privilégios de acesso aos dados do runtime. Quem pode publicar DAGs pode influenciar código executado no ambiente; proteja essa capacidade com revisão e branch controlada.

## Uma DAG de smoke test

{{arquivo:dag_smoke.py}}

Troque RELEASE por um identificador de revisão do seu processo de entrega. Use essa DAG pequena para separar defeitos da plataforma de defeitos do pipeline de negócio. Ela não testa GCS, BigQuery ou permissões de dados.

{{arquivo:publicar.sh}}

## Pacotes são uma alteração própria

Consulte primeiro os pacotes pré-instalados da imagem. Dependências PyPI adicionais devem ser compatíveis com core, Python e providers do serviço. Não copie cegamente o requirements local, não atualize o core gerenciado por pip e não faça instalação na execução da task. Aplique mudanças de dependências pelo mecanismo suportado pelo Composer e valide em homologação.

## Rollback com estado em mente

Manter o arquivo anterior ajuda reverter código, mas não reverte tabelas ou jobs externos que já ocorreram. Para uma DAG em execução, avalie compatibilidade dos task IDs, parâmetros e código disponibilizado aos workers. Planeje a promoção em vez de editar arquivos diretamente na UI.

Antes de remover uma DAG antiga, defina tratamento do histórico, possíveis execuções pendentes e responsabilidade por seus dados. Sincronizações com exclusão automática merecem escopo revisado: um caminho errado pode remover DAGs de outras equipes.

## Laboratório guiado

1. Defina RELEASE e revise nome, região e projeto do ambiente.
2. Importe o arquivo pela CLI e confirme sua presença no bucket correto.
3. Aguarde a descoberta e procure erros de importação.
4. Execute a DAG e registre a revisão impressa; espere sucesso de `smoke`.
5. Introduza um import inexistente em uma cópia de teste, observe o erro e restaure a revisão válida.
6. Execute uma DAG de integração com permissão de dados separadamente: o smoke não a substitui.
7. Entregue checklist de pós-deploy e procedimento de reversão.

## Exercícios e gabarito comentado

1. Upload bem-sucedido prova que a DAG executará?

<details><summary>Consultar gabarito do exercício 1</summary><p>Não. Parsing, dependências, configuração e autorização runtime ainda precisam ser conferidos.</p></details>

2. Por que separar deploy de runtime?

<details><summary>Consultar gabarito do exercício 2</summary><p>As permissões de publicar código e as de processar dados têm finalidades distintas e devem ser rastreáveis.</p></details>

3. Restaurar código reverte um MERGE já executado?

<details><summary>Consultar gabarito do exercício 3</summary><p>Não. Recuperação de dados exige estratégia própria, versão ou reprocessamento.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. O que o smoke comprova?</p>
<label><input type="radio" name="aula37-quiz-1" value="a">Todos os acessos de dados</label>
<label><input type="radio" name="aula37-quiz-1" value="b">Importação e execução da revisão pequena</label>
<label><input type="radio" name="aula37-quiz-1" value="c">Backup do banco</label>
<button type="button" data-quiz-name="aula37-quiz-1" data-answer="b" data-feedback="aula37-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula37-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>A evidência tem escopo limitado e deve ser complementada por testes de integração.</p></details>

<div class="quiz"><p>2. Como instalar pacotes adicionais?</p>
<label><input type="radio" name="aula37-quiz-2" value="a">Pelo mecanismo suportado do ambiente</label>
<label><input type="radio" name="aula37-quiz-2" value="b">Dentro de cada task</label>
<label><input type="radio" name="aula37-quiz-2" value="c">Editando o core por pip</label>
<button type="button" data-quiz-name="aula37-quiz-2" data-answer="a" data-feedback="aula37-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula37-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>Dependências são parte da configuração controlada do ambiente gerenciado.</p></details>

<div class="quiz"><p>3. Qual exclusão exige mais cuidado?</p>
<label><input type="radio" name="aula37-quiz-3" value="a">Uma variável local</label>
<label><input type="radio" name="aula37-quiz-3" value="b">Um comentário</label>
<label><input type="radio" name="aula37-quiz-3" value="c">Sincronização ampla com remoção de arquivos</label>
<button type="button" data-quiz-name="aula37-quiz-3" data-answer="c" data-feedback="aula37-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula37-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>Revise prefixos e propriedade antes de apagar DAGs.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Gerenciar DAGs](https://docs.cloud.google.com/composer/docs/composer-3/manage-dags)
- [Pacotes Python](https://docs.cloud.google.com/composer/docs/composer-3/install-python-dependencies)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
