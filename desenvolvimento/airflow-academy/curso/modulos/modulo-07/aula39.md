## Objetivos de aprendizagem

- Validar antes de obter acesso de deploy.
- Usar OIDC com condições de repositório e referência.
- Relacionar infraestrutura, promoção e inventário financeiro.

**Pré-requisitos:** Aulas 25, 30, 32 e 37; repositório do pipeline, WIF e ambiente de homologação preparados.

## Confiança começa antes da autenticação

Uma pipeline deve testar o código antes de disponibilizar a identidade de deploy. Contribuições externas e branches não confiáveis não devem receber acesso a dados ou publicação. Restrinja a federação pelo repositório, referência e ambiente de implantação, não apenas pela existência de um token OIDC.

O exemplo usa variáveis do repositório para o provider WIF, conta de deploy, projeto, região e Composer. Esses identificadores não são chaves. Configure o vínculo de confiança e o IAM com a identidade de administração antes de executar. Nenhum segredo JSON permanente é necessário.

{{arquivo:deploy_hml.yml}}

## Contrato do repositório de pipeline

O workflow presume `dags/` e `tests/`, com os testes das aulas 42 e 45. Ele pertence ao repositório de código do pipeline, não ao site estático da Academy. Pacotes de validação são instalados com constraints de core/Python. Em produção, fixe Actions por SHA revisado e promova um artefato identificado em vez de reconstruir dependências por ambiente.

O exemplo publica apenas em homologação e por disparo manual. Para produção, acrescente o processo de promoção aprovado e validação pós-deploy. Uma conta de deploy com escrita no bucket de DAGs pode introduzir código no runtime; ela não deve ser tratada como uma conta sem impacto.

## Infraestrutura e custo com proprietário

Terraform deve ter estado e identidade separados do runtime. Revise o plano, bloqueie alterações concorrentes no estado e registre o inventário dos recursos criados. Evite conceder IAM administrativo ao pipeline que só publica DAGs.

Controle custo por ambiente, labels, retenção de logs e arquivos, limites de concorrência e prazos de vida de recursos. Compare jobs e operações reais, não apenas o número de DAGs. Composer ocioso, clusters esquecidos e scans BigQuery sem filtro podem custar mais que os retries visíveis no Airflow. Não confunda alerta de orçamento com bloqueio automático.

## Laboratório guiado

1. Prepare o repositório de pipeline com DAGs e testes, em um ambiente sem dados reais.
2. Configure as variáveis e as condições WIF para esse repositório e branch autorizada.
3. Faça um teste unitário falhar: o passo de autenticação/publicação não deve executar.
4. Corrija e dispare o workflow em homologação, verificando commit e destino.
5. Faça uma tentativa de uma referência não autorizada no ambiente de teste e confirme a negação da federação.
6. Entregue matriz de identidades, plano de promoção e inventário de custos e encerramento.

## Exercícios e gabarito comentado

1. Por que autenticar depois dos testes?

<details><summary>Consultar gabarito do exercício 1</summary><p>Para reduzir a disponibilidade da identidade de deploy quando o código ainda nem passou nas verificações básicas.</p></details>

2. OIDC sem condições de referência é suficiente?

<details><summary>Consultar gabarito do exercício 2</summary><p>Não. Restrinja o vínculo à origem e contexto de implantação autorizados.</p></details>

3. A conta Terraform deve ser a conta runtime?

<details><summary>Consultar gabarito do exercício 3</summary><p>Não. Administrar infraestrutura e executar tarefas requerem permissões e controles diferentes.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. Qual dado substitui uma chave JSON permanente?</p>
<label><input type="radio" name="aula39-quiz-1" value="a">Token temporário via federação</label>
<label><input type="radio" name="aula39-quiz-1" value="b">Senha no YAML</label>
<label><input type="radio" name="aula39-quiz-1" value="c">Token no XCom</label>
<button type="button" data-quiz-name="aula39-quiz-1" data-answer="a" data-feedback="aula39-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula39-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>A federação permite credenciais temporárias sujeitas às condições de confiança.</p></details>

<div class="quiz"><p>2. Onde deve estar o estado Terraform?</p>
<label><input type="radio" name="aula39-quiz-2" value="a">Em qualquer bucket público</label>
<label><input type="radio" name="aula39-quiz-2" value="b">Em backend protegido e controlado</label>
<label><input type="radio" name="aula39-quiz-2" value="c">No log da task</label>
<button type="button" data-quiz-name="aula39-quiz-2" data-answer="b" data-feedback="aula39-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula39-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>O estado contém informação sensível e precisa de controle de acesso e concorrência.</p></details>

<div class="quiz"><p>3. Um alerta de orçamento é o quê?</p>
<label><input type="radio" name="aula39-quiz-3" value="a">Garantia de custo zero</label>
<label><input type="radio" name="aula39-quiz-3" value="b">Backup</label>
<label><input type="radio" name="aula39-quiz-3" value="c">Sinal de consumo para uma política operacional</label>
<button type="button" data-quiz-name="aula39-quiz-3" data-answer="c" data-feedback="aula39-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula39-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>Interrupção e limites precisam de mecanismos próprios.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [WIF para pipelines](https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines)
- [Custos Composer](https://cloud.google.com/composer/pricing)
- [Boas práticas](https://airflow.apache.org/docs/apache-airflow/3.4.1/best-practices.html)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
