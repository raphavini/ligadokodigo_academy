## Objetivos de aprendizagem

- Distinguir serviço gerenciado de responsabilidade do produto de dados.
- Planejar imagem e providers compatíveis.
- Definir limites, rede e identidades antes de criar o ambiente.

**Pré-requisitos:** Arquitetura do Airflow e matriz de ambientes da aula 32.

## Gerenciado não significa sem operação

Composer gerencia parte da infraestrutura do Airflow. O time continua responsável por DAGs, dependências adicionais, acesso aos dados, qualidade, reprocessamento e custos. Uma tarefa que consegue executar código usa a identidade disponível ao workload; publicar DAGs é uma capacidade sensível.

Esta aula usa o nome Composer, também apresentado na documentação atual como Managed Service for Apache Airflow. Os comandos gcloud e nomes de provider continuam precisando ser conferidos na versão do serviço escolhida.

## Geração e imagem são decisões diferentes

Composer 2 e 3 possuem arquiteturas e superfícies operacionais diferentes. Não aplique um procedimento administrativo de cluster de uma geração em outra sem conferir a documentação. Em qualquer geração, registre imagem exata, versão Airflow, Python, providers pré-instalados, localização e conectividade.

Airflow 3.4.1 é a referência local desta edição, não uma promessa de que a mesma versão está disponível na região do Composer. Consulte as imagens suportadas na criação e teste o conjunto de DAGs contra a imagem selecionada. Recursos novos do core podem não existir em uma imagem gerenciada anterior.

## Planejar antes de provisionar

{{arquivo:inventario_ambiente.json}}

Preencha o inventário com valores reais antes de seguir para a aula 36. O valor PREENCHER é deliberadamente inválido para não aparentar uma imagem testada. Documente acesso privado, dependências externas, DNS, egress e acesso dos usuários. A região precisa fazer sentido para os dados, requisitos de residência e serviços consumidos.

## Responsabilidade compartilhada

| Camada | Evidência exigida da equipe |
| --- | --- |
| Código | Revisão, parsing e testes da versão promovida |
| Identidade | Matriz de acesso permitido e negado |
| Dados | Contratos e política de reprocessamento |
| Operação | SLO, alertas, runbook e responsáveis |
| Custos | Inventário, orçamento e encerramento do laboratório |

Alta disponibilidade do serviço não transforma uma função não idempotente em função segura. Uma atualização gerenciada também merece validação de dependências e comportamento. Planeje uma janela para atualizar, testar e reverter dados/configuração quando necessário.

## Laboratório guiado

1. Consulte a lista de imagens suportadas para a região planejada, sem criar recursos.
2. Preencha o inventário com a imagem escolhida e registre os pacotes relevantes.
3. Compare os imports das aulas 4.5 e 38 com a documentação dos providers presentes nessa imagem.
4. Desenhe quem administra o ambiente, publica DAGs e executa jobs.
5. Identifique os acessos de rede indispensáveis e os destinos que devem permanecer negados.
6. Entregue uma decisão de arquitetura com limitações, custo esperado e critérios de saída do teste.

## Exercícios e gabarito comentado

1. Composer garante idempotência do código?

<details><summary>Consultar gabarito do exercício 1</summary><p>Não. Essa propriedade depende da implementação e do contrato de escrita.</p></details>

2. A versão local define a imagem gerenciada disponível?

<details><summary>Consultar gabarito do exercício 2</summary><p>Não. O serviço possui disponibilidade e ciclos de atualização próprios.</p></details>

3. Publicar uma DAG é apenas alterar documentação?

<details><summary>Consultar gabarito do exercício 3</summary><p>Não. DAGs são código executável com as capacidades da identidade runtime.</p></details>

## Quiz de consolidação

<div class="quiz"><p>1. Qual informação precisa ser exata?</p>
<label><input type="radio" name="aula35-quiz-1" value="a">Só o título do curso</label>
<label><input type="radio" name="aula35-quiz-1" value="b">Imagem e conjunto de pacotes</label>
<label><input type="radio" name="aula35-quiz-1" value="c">A cor do dashboard</label>
<button type="button" data-quiz-name="aula35-quiz-1" data-answer="b" data-feedback="aula35-quiz-1-resultado">Verificar resposta</button><p class="feedback" id="aula35-quiz-1-resultado"></p></div>

<details><summary>Entender a resposta da questão 1</summary><p>Compatibilidade depende da versão realmente instalada.</p></details>

<div class="quiz"><p>2. Quem define qualidade de negócio?</p>
<label><input type="radio" name="aula35-quiz-2" value="a">O time responsável pelos dados</label>
<label><input type="radio" name="aula35-quiz-2" value="b">O nome Composer</label>
<label><input type="radio" name="aula35-quiz-2" value="c">O navegador</label>
<button type="button" data-quiz-name="aula35-quiz-2" data-answer="a" data-feedback="aula35-quiz-2-resultado">Verificar resposta</button><p class="feedback" id="aula35-quiz-2-resultado"></p></div>

<details><summary>Entender a resposta da questão 2</summary><p>O serviço gerenciado não conhece o contrato dos consumidores.</p></details>

<div class="quiz"><p>3. O inventário com PREENCHER pode ser aplicado?</p>
<label><input type="radio" name="aula35-quiz-3" value="a">Sim</label>
<label><input type="radio" name="aula35-quiz-3" value="b">Se a conta for admin</label>
<label><input type="radio" name="aula35-quiz-3" value="c">Não</label>
<button type="button" data-quiz-name="aula35-quiz-3" data-answer="c" data-feedback="aula35-quiz-3-resultado">Verificar resposta</button><p class="feedback" id="aula35-quiz-3-resultado"></p></div>

<details><summary>Entender a resposta da questão 3</summary><p>Ele é um modelo de planejamento, não um ambiente validado.</p></details>

## Critérios de conclusão

- Explique as decisões do exemplo sem consultar o código.
- Execute o roteiro e registre o resultado esperado e a falha provocada.
- Resolva os exercícios antes de abrir os gabaritos.

## Referências oficiais

- [Arquitetura Composer 3](https://docs.cloud.google.com/composer/docs/composer-3/environment-architecture)
- [Lista de versões](https://docs.cloud.google.com/composer/docs/composer-versions)

**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.
