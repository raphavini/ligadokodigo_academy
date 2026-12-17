## Objetivos de aprendizagem

- Separar projetos, identidades, segredos e destinos.
- Promover o mesmo artefato entre ambientes.
- Bloquear configurações incompatíveis antes de produzir efeitos.

**Pré-requisitos:** Aulas 27–31; configuração por ambiente e fundamentos de CI/CD.

## O mesmo código não significa o mesmo acesso

Uma DAG em desenvolvimento pode ter o mesmo grafo que a versão de produção e ainda precisar de outras identidades, rede, dados e limites. A fronteira mais forte costuma envolver projetos/instalações separados; um nome de variável não cria isolamento. O ambiente dev não deveria ter credenciais de gravação em produção.

## Configuração como contrato validável

Mantenha parâmetros não sensíveis versionados e segredos fora do repositório. O exemplo valida projeto e dataset a partir de uma configuração explícita. Uma configuração inválida deve falhar antes de chamar GCS ou BigQuery, e não depois de gravar no destino errado.

{{arquivo:config_ambiente.py}}

{{arquivo:dev.json}}

Os nomes são exemplos. Antes de executar integrações, substitua o mapa de projetos pelos projetos reais aprovados. A validação não substitui IAM: se a identidade de dev continuar tendo acesso a produção, um defeito ou código malicioso pode contornar a convenção. Faça também testes negativos de autorização.

## Promover artefato, não reconstruir uma intenção

Uma promoção deve apontar para o mesmo commit, pacote ou imagem já validado. Registre digest, versões, aprovação, destino e forma de rollback. Reconstruir dependências diferentes em cada ambiente torna a homologação menos representativa. Conexões e secrets são configurados no destino; não copie exportações contendo senhas de produção para desenvolvimento.

| Responsabilidade | Desenvolvimento | Homologação | Produção |
| --- | --- | --- | --- |
| Dados | Sintéticos ou tratados | Amostra autorizada | Dados operacionais |
| Deploy | Automático após checks | Promoção rastreável | Processo aprovado |
| Execução | Identidade dev | Identidade hml | Identidade prod |
| Reprocessamento | Livre em recursos descartáveis | Cenários controlados | Janela e concorrência autorizadas |

## Proteger a mudança

Separe quem prepara infraestrutura de quem publica DAGs e de quem processa dados. Configurações que alteram destinos merecem revisão assim como código. Use limites de concorrência e orçamento por ambiente. Após uma promoção, valide parsing, autenticação, acesso permitido, acesso negado e reconciliação de um lote pequeno antes de liberar a cadência normal.

## Laboratório guiado

1. Salve os dois arquivos e execute a função de configuração com `dev.json` num terminal Python.
2. Confirme o retorno para dev e depois tente associar dev ao projeto de produção. A função deve rejeitar a configuração.
3. Adicione um campo desconhecido e registre a falha de contrato.
4. Desenhe a matriz de projetos, contas, buckets, datasets e secrets dos três ambientes.
5. Defina um processo de promoção com o mesmo hash de artefato e uma verificação pós-deploy.
6. Entregue os testes de configuração e a matriz de acessos esperados/negados.

## Exercícios e gabarito comentado

1. Mudar a variável ENV isola produção?

<details><summary>Consultar gabarito do exercício 1</summary><p>Não. São necessários controles de identidade, recursos, rede e implantação compatíveis.</p></details>

2. Por que promover um digest?

<details><summary>Consultar gabarito do exercício 2</summary><p>Para identificar exatamente o artefato validado e evitar dependências diferentes entre ambientes.</p></details>

3. O que fazer se a configuração dev apontar para prod?

<details><summary>Consultar gabarito do exercício 3</summary><p>Falhar antes dos efeitos externos e corrigir a configuração; IAM deve negar o acesso mesmo se o código falhar.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. O que deve mudar por ambiente?</p>
<label><input type="radio" name="aula32-quiz-1" value="a">Destinos e identidades</label>
<label><input type="radio" name="aula32-quiz-1" value="b">A definição inteira sem controle</label>
<label><input type="radio" name="aula32-quiz-1" value="c">A licença do Python</label>
<button type="button" data-quiz-name="aula32-quiz-1" data-answer="a" data-feedback="aula32-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula32-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>O mesmo artefato pode receber configuração validada específica do destino.</p></details>

<div class="quiz"><p>2. Onde guardar a senha de produção?</p>
<label><input type="radio" name="aula32-quiz-2" value="a">No JSON versionado</label>
<label><input type="radio" name="aula32-quiz-2" value="b">Em backend de segredos</label>
<label><input type="radio" name="aula32-quiz-2" value="c">No título da DAG</label>
<button type="button" data-quiz-name="aula32-quiz-2" data-answer="b" data-feedback="aula32-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula32-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>Configuração não sensível e segredos têm ciclos e controles distintos.</p></details>

<div class="quiz"><p>3. O que comprova a promoção?</p>
<label><input type="radio" name="aula32-quiz-3" value="a">Uma captura do editor</label>
<label><input type="radio" name="aula32-quiz-3" value="b">O nome main</label>
<label><input type="radio" name="aula32-quiz-3" value="c">Hash do artefato e evidências do destino</label>
<button type="button" data-quiz-name="aula32-quiz-3" data-answer="c" data-feedback="aula32-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula32-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>Rastreabilidade liga a alteração ao que realmente foi implantado.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Boas práticas](https://airflow.apache.org/docs/apache-airflow/3.4.1/best-practices.html)
- [Modelo de segurança](https://airflow.apache.org/docs/apache-airflow/3.4.1/security/security_model.html)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
