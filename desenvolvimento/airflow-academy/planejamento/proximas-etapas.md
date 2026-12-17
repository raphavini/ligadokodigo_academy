# Continuidade do plano

## Concluído: migração do portal

- [x] Preservar o v27 e registrar seu SHA-256.
- [x] Separar as 26 aulas em fontes e páginas independentes.
- [x] Separar os seis itens originais do menu e os oito módulos em páginas.
- [x] Adicionar páginas de progresso e downloads.
- [x] Corrigir o contêiner principal, a ordem de leitura e os estilos globais de `aside`.
- [x] Compartilhar o menu, estilos, quizzes e progresso entre páginas.
- [x] Gerar edição HTML única das mesmas fontes.
- [x] Verificar preservação textual e dos 172 blocos de código das aulas.
- [x] Preservar e importar o formato de progresso do v27.

## Próxima etapa: consolidar o currículo

1. Revisar a distribuição dos módulos 3 e 4, mantendo os IDs históricos.
2. Harmonizar o programa do módulo 6 com as aulas de segurança, preservando o programa original no histórico.
3. Definir pré-requisitos e trilhas essencial/produção com GCP.
4. Recalcular as 81 horas e as 12 semanas depois de validar duração de estudo e prática.
5. Classificar cada aula por revisão editorial, validação estática, execução local e execução cloud.

## Padronização didática

- Aplicar problema, objetivos observáveis, pré-requisitos, implementação, resultado esperado, falha provocada, desafio, gabarito e aceite.
- Classificar exemplos como fragmento, executável, desafio ou solução de referência.
- Melhorar quizzes com justificativas das alternativas incorretas.
- Adicionar exercícios de diagnóstico, previsão de execução e recuperação sem duplicidade.
- Consolidar o projeto de vendas evolutivo e um diário de estudo com evidências.

## Laboratórios reproduzíveis

1. Separar e executar os arquivos das aulas 5 e 6 em ambiente limpo.
2. Conferir nomes dos serviços do Compose e UID por sistema operacional.
3. Fixar versões compatíveis de Airflow, Python e providers e usar constraints.
4. Completar o laboratório da aula 26, incluindo API simulada e implementações das abstrações.
5. Auditar as dependências do projeto, além das ferramentas de CI.
6. Validar parsing, regras de negócio, retries, falhas permanentes e reexecução da mesma janela.
7. Adicionar GCP após a base local, com IAM por identidade, versões do Composer, custos e destruição dos recursos.

## Expansão e publicação

- Preencher aulas 15–19 e o módulo 4 antes de retomar as aulas 32 e 33.
- Desenvolver módulos 7 e 8 e concluir o projeto integrador com reconciliação de dados.
- Automatizar verificações na CI e manter histórico e matriz de versões testadas.
- Definir a licença e preparar atribuições antes da publicação pública.
- Publicar somente quando solicitado pelo responsável.

## Critérios de aceite da evolução

Cada laboratório precisa ser executável por uma segunda pessoa apenas com os arquivos e instruções disponíveis.
Não declarar runtime ou integração validados com base apenas em HTML, sintaxe ou documentação.
Manter distinção entre conteúdo disponível, conteúdo planejado e execução comprovada.
