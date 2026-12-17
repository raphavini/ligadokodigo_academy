## Objetivos de aprendizagem

- Distinguir backup criado de recuperação comprovada.
- Definir RPO e RTO do serviço.
- Planejar banco, configuração, logs e chaves como um conjunto recuperável.

**Pré-requisitos:** Arquitetura Airflow 3 e administração básica de PostgreSQL.

## O que você perde se o banco desaparecer?

O metadata database guarda estado operacional, agendamentos e informação que a plataforma usa para coordenar execuções. Ele não substitui o repositório de DAGs nem o armazenamento dos dados de negócio. Restaurá-lo para um instante antigo também pode recriar uma visão desatualizada sobre jobs que já rodaram fora do Airflow.

Defina RPO, o volume temporal de perda tolerada, e RTO, o tempo para retomar o serviço. Uma política de backup diária não atende automaticamente a um RPO de uma hora. Um arquivo de backup não comprova o RTO: é preciso restaurar e testar.

## Backup consistente e protegido

{{arquivo:backup_lab.sh}}

O script usa as opções de conexão PostgreSQL do ambiente e um arquivo de senha protegido quando necessário. Ele não imprime credenciais. A consistência depende do mecanismo de backup e da operação do ambiente. Antes de migrações, siga o procedimento da versão e quiesce os componentes quando a estratégia exigir.

Proteja backups com criptografia, controle de acesso e retenção. Mantenha configurações sensíveis, material necessário para descriptografar dados armazenados e referências de secrets de forma recuperável, com acesso separado. Não entregue credenciais de banco aos workers apenas para facilitar o teste.

## Restaurar sem reexecutar efeitos por acidente

Restaure primeiro em uma rede e banco isolados, usando a versão compatível do Airflow. Mantenha os agendamentos e acessos externos contidos até reconciliar o estado. Não conecte simultaneamente duas instalações independentes ao mesmo banco de produção para “comparar”.

O restore precisa conferir DAGs, autenticação, logs, referências de credenciais e estado de jobs externos. Não execute `db migrate` indiscriminadamente com uma versão diferente sobre a única cópia recuperável. Teste a atualização em uma cópia e mantenha um ponto de retorno.

## O runbook de desastre

Declare o incidente, contenha novos disparos, identifique o ponto recuperável, restaure em isolamento, valide componentes e reconcilie as janelas afetadas. Só então libere a cadência. A reconciliação considera arquivos, jobs e tabelas que podem existir mesmo se o estado restaurado do Airflow não os conhece.

## Laboratório guiado

1. Escolha um metadata DB local descartável, sem credenciais reais.
2. Registre versão do core e do banco e crie um backup pelo procedimento adequado.
3. Use `pg_restore --list airflow-lab.dump` para inspecionar o arquivo.
4. Restaure em outro banco vazio de laboratório, nunca sobre a única instalação existente.
5. Suba uma cópia isolada da mesma versão e confira DAGs e estados sem liberar integrações reais.
6. Meça tempo de restauração e disponibilidade e compare com o RTO.
7. Entregue checklist de recuperação e lista de reconciliação de efeitos externos.

## Exercícios e gabarito comentado

1. Backup existente prova RTO?

<details><summary>Consultar gabarito do exercício 1</summary><p>Não. O tempo de recuperação só é conhecido após um exercício de restauração e validação.</p></details>

2. Por que conter integrações depois do restore?

<details><summary>Consultar gabarito do exercício 2</summary><p>O estado recuperado pode não refletir efeitos externos já concluídos; reexecutá-los pode duplicar ou sobrescrever dados.</p></details>

3. O banco guarda todos os dados necessários à recuperação?

<details><summary>Consultar gabarito do exercício 3</summary><p>Não. Código, configuração, material de chaves, logs e recursos externos também têm ciclo de recuperação.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. O que RPO representa?</p>
<label><input type="radio" name="aula41-quiz-1" value="a">Perda tolerada de dados/estado no tempo</label>
<label><input type="radio" name="aula41-quiz-1" value="b">Quantidade de workers</label>
<label><input type="radio" name="aula41-quiz-1" value="c">Versão do Python</label>
<button type="button" data-quiz-name="aula41-quiz-1" data-answer="a" data-feedback="aula41-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula41-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>É uma meta de perda recuperável, distinta do tempo de retomada.</p></details>

<div class="quiz"><p>2. Onde testar o restore?</p>
<label><input type="radio" name="aula41-quiz-2" value="a">Diretamente no banco único</label>
<label><input type="radio" name="aula41-quiz-2" value="b">Em banco e ambiente isolados</label>
<label><input type="radio" name="aula41-quiz-2" value="c">No XCom</label>
<button type="button" data-quiz-name="aula41-quiz-2" data-answer="b" data-feedback="aula41-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula41-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>O ensaio não pode comprometer a instalação recuperável.</p></details>

<div class="quiz"><p>3. Qual etapa antecede liberar schedules?</p>
<label><input type="radio" name="aula41-quiz-3" value="a">Apagar os logs</label>
<label><input type="radio" name="aula41-quiz-3" value="b">Aumentar retries</label>
<label><input type="radio" name="aula41-quiz-3" value="c">Reconciliar os efeitos externos</label>
<button type="button" data-quiz-name="aula41-quiz-3" data-answer="c" data-feedback="aula41-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula41-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>A visão do banco restaurado pode estar atrasada em relação aos serviços de dados.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Backend de banco](https://airflow.apache.org/docs/apache-airflow/3.4.1/howto/set-up-database.html)
- [Atualização e backup](https://airflow.apache.org/docs/apache-airflow/3.4.1/installation/upgrading.html)
- [pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
