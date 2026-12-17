## Objetivos de aprendizagem

- Identificar o principal que chama a API.
- Distinguir projeto de execução, dados e quota.
- Diagnosticar autorização sem exportar chaves permanentes.

**Pré-requisitos:** Aulas 30, 33, 4.4 e 4.5; projeto e bucket descartáveis.

## O login do navegador não é a identidade do worker

ADC procura credenciais conforme a configuração do processo. Um terminal autenticado no host e um container sem credencial montada são ambientes diferentes. O projeto padrão do gcloud também não garante que um job BigQuery será submetido no projeto esperado. Registre explicitamente projeto de execução, projeto dos dados e conta efetiva.

Para desenvolvimento, uma alternativa é ADC de usuário com impersonation autorizada; para workloads gerenciados, prefira a identidade associada ao serviço. Não versione o arquivo ADC nem copie chaves JSON permanentes para a pasta de DAGs. Evite montar todo o diretório de configuração do usuário em containers que não precisam desses arquivos.

## Três verificações distintas

Acessar um objeto, criar um job e ler uma tabela são capacidades diferentes. O exemplo lista no máximo um nome de objeto do bucket de teste e submete `SELECT 1` com limite de bytes. Ele não comprova acesso a um dataset de negócio. Para isso, use uma consulta autorizada específica, como o laboratório da aula 4.5.

{{arquivo:dag_adc.py}}

## Ler o erro por camada

| Sintoma | Primeira investigação |
| --- | --- |
| Credencial não encontrada | Configuração no processo runtime |
| 401 | Validade e mecanismo de autenticação |
| 403 | Principal, recurso, IAM e política organizacional |
| Projeto ou job em local inesperado | Configuração explícita e localização |
| Objeto ausente | Nome, geração, janela e permissões |

Não resolva um 403 concedendo Owner ao projeto inteiro. Determine a permissão necessária no recurso adequado. Impersonation exige autorização do chamador sobre a conta alvo e permissões dessa conta nos dados. Uma autorização não implica a outra.

Depois de configurar, confirme a identidade com ferramentas de auditoria e repita um teste negativo conhecido. Registre IDs dos jobs, sem imprimir access tokens, arquivos de credenciais ou headers.

## Laboratório guiado

1. Prepare ADC ou impersonation com a identidade escolhida, sem gerar chave permanente.
2. Disponibilize a credencial apenas ao runtime autorizado e configure a conexão Google.
3. Ajuste projeto, localização e bucket, então execute a DAG.
4. Confirme o job SELECT 1 e que a listagem retornou no máximo um objeto.
5. Repita com um bucket conhecido sem acesso e investigue a negação.
6. Entregue matriz de principal, projeto de jobs, recursos e permissões; distinga acesso testado de acesso ainda não testado.

## Exercícios e gabarito comentado

1. SELECT 1 prova leitura de Gold?

<details><summary>Consultar gabarito do exercício 1</summary><p>Não. Ele comprova a submissão do job; a leitura do dataset exige uma consulta aos dados autorizados.</p></details>

2. O gcloud do host configura automaticamente o worker?

<details><summary>Consultar gabarito do exercício 2</summary><p>Não. Confirme como ADC está disponível dentro do processo que faz a chamada.</p></details>

3. Como investigar 403 sem ampliar tudo?

<details><summary>Consultar gabarito do exercício 3</summary><p>Identifique principal, permissão e recurso e ajuste o menor escopo necessário.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. Qual projeto deve ser explícito?</p>
<label><input type="radio" name="aula34-quiz-1" value="a">O de execução do job</label>
<label><input type="radio" name="aula34-quiz-1" value="b">O do editor de texto</label>
<label><input type="radio" name="aula34-quiz-1" value="c">Nenhum</label>
<button type="button" data-quiz-name="aula34-quiz-1" data-answer="a" data-feedback="aula34-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula34-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>Padrões implícitos podem enviar jobs ao projeto errado.</p></details>

<div class="quiz"><p>2. Impersonation elimina IAM dos dados?</p>
<label><input type="radio" name="aula34-quiz-2" value="a">Sim</label>
<label><input type="radio" name="aula34-quiz-2" value="b">Não</label>
<label><input type="radio" name="aula34-quiz-2" value="c">Só no Composer</label>
<button type="button" data-quiz-name="aula34-quiz-2" data-answer="b" data-feedback="aula34-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula34-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>A conta alvo ainda precisa das permissões nos recursos.</p></details>

<div class="quiz"><p>3. O que não deve aparecer na evidência?</p>
<label><input type="radio" name="aula34-quiz-3" value="a">Job ID</label>
<label><input type="radio" name="aula34-quiz-3" value="b">Região</label>
<label><input type="radio" name="aula34-quiz-3" value="c">Access token</label>
<button type="button" data-quiz-name="aula34-quiz-3" data-answer="c" data-feedback="aula34-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula34-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>A evidência deve ajudar o diagnóstico sem divulgar credenciais.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [ADC](https://docs.cloud.google.com/docs/authentication/application-default-credentials)
- [Impersonation](https://docs.cloud.google.com/docs/authentication/use-service-account-impersonation)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
