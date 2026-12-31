# Revisão prática da Aula 05 — Docker Compose / Airflow 3.4.1

Solicitação: incorporar os problemas relatados no laboratório e permitir copiar os exemplos. A fonte permanece em `curso/modulos/modulo-01/aula05.md`; o builder gera a página pronta e o livro. A DAG Python original foi mantida. Comandos de terminal foram separados em blocos de uma linha; o YAML, a árvore de pastas e o código Python mantêm sua formatação própria.

## Decisões técnicas

- Preparação em Bash para Linux/WSL: criação de diretórios/arquivos sem truncar os existentes; UID do usuário; geração de 32 bytes aleatórios em Base64 URL-safe somente quando faltar a chave. Não executar como root. O `.env` não deve ser publicado nem versionado.
- O Compose 3.4.1 consultado encaminha `${FERNET_KEY}` para `AIRFLOW__CORE__FERNET_KEY`. A chave protege campos sensíveis, não todo o banco; não substituí-la durante o boot.
- O tempo perto de dois minutos é uma observação do laboratório relatado, não um prazo fixo do Airflow. Docker e endpoint medem aspectos diferentes; HTTP 200 não equivale a todos os componentes saudáveis. O endpoint não confirma consumo de tarefas pelo Celery worker.
- `--no-deps` é uma recuperação pontual, condicionada ao init concluído com sucesso e dependências prontas. Não contorna falhas de inicialização.
- `root:root` sozinho não prova erro: leitura e travessia devem ser verificadas. Não orientar `chmod 777`.
- Queued e divergência de estado são sintomas; worker ausente é uma hipótese inicial importante nesta topologia, não causa universal. Verificar execução antiga antes de disparar outra para evitar duplicidade.
- Logs de tarefas pertencem ao run/tentativa. Auditoria e eventos não substituem a saída do código. O roteiro de navegação é textual; não há screenshot simulado apresentado como interface real.
- Narração da aula05 regenerada com Dora; os comandos dos boxes são anunciados e pulados. A mudança de hash invalida a posição anterior dessa aula, preservando o isolamento por revisão. Demais roteiros/áudios mantidos.
- Botão de cópia inserido por JavaScript fora do código. Usa Clipboard API, fallback compatível e seleção manual em caso de bloqueio. Não modifica os exemplos. Também disponível no HTML único; não inclui Analytics no livro. App JS/CSS recebem versão no URL para atualização de cache.

## Referências consultadas

- [Compose oficial 3.4.1](https://airflow.apache.org/docs/apache-airflow/3.4.1/docker-compose.yaml)
- [Fernet](https://airflow.apache.org/docs/apache-airflow/3.4.1/security/secrets/fernet.html)
- [Saúde dos componentes](https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/logging-monitoring/check-health.html)
- [Troubleshooting](https://airflow.apache.org/docs/apache-airflow/3.4.1/troubleshooting.html)
- [Interface e logs](https://airflow.apache.org/docs/apache-airflow/3.4.1/ui.html)
- [Audit Logs](https://airflow.apache.org/docs/apache-airflow/3.4.1/administration-and-deployment/security/audit_logs.html)

## Verificação

`verificacoes/test_aula05.py` valida uma linha por comando, sintaxe Bash e preparação em diretório temporário, incluindo preservação de arquivos/chave e correção de chave vazia. A verificação do site compara a aula revisada com sua fonte, o livro com a página e a DAG com o original histórico. Outras aulas continuam sob as comparações anteriores.

`verificacoes/copiar_codigo_browser.py` é o teste opcional com Playwright/Chrome para cópia real, teclado, fallback e seleção manual quando bloqueado, preservação literal dos exemplos, livro e impressão. `narracao_browser.py --aula aula05` verifica o áudio novo e controles; a regressão de outra aula verifica a compatibilidade do seletor compartilhado.

Essas verificações não equivalem a iniciar o laboratório Docker completo ou acessar a VM do aluno. A publicação exige upload dos arquivos prontos e do novo MP3, preservando mídias anteriores. O envio Git anteriormente recusado continua pendente.
