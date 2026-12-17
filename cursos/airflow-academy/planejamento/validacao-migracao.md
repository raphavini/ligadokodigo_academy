# Validação da migração — 17/12/2026

## Resultado

- 42 páginas: 26 aulas, 8 módulos, 6 seções originais e 2 páginas auxiliares (progresso e downloads).
- Uma edição completa adicional em HTML, com CSS e JavaScript incorporados.
- Texto das 26 aulas comparado ao v27, sem alteração de conteúdo.
- 172 blocos de código `pre` comparados ao v27, preservando seu conteúdo e espaços.
- SHA-256 do arquivo original conferido contra o inventário de importação.
- Verificados arquivos e âncoras locais, ausência de IDs duplicados, alternativas e alvos de feedback dos quizzes.
- JavaScript aprovado por `node --check`.
- Cinco testes de progresso aprovados: migração dos 75 tópicos antigos, IDs independentes da ordem,
  chaves desconhecidas, exportação/importação atual, entradas inválidas e contagem de aulas conhecidas.

## Navegador

Conferido no navegador integrado, usando o servidor local:

- Página inicial e navegação até uma aula individual.
- Quiz da aula 1 com alternativa correta e feedback correspondente.
- Marcação de aula estudada refletida na página de progresso.
- Marcação de tópico refletida após navegar para outra página.
- Desmarcação das marcações criadas durante os testes.
- Layout da aula e abertura do menu na largura de 390 pixels.
- Página de downloads e abertura da edição única, contendo as 26 aulas.
- Nenhum erro ou aviso de JavaScript nas páginas consultadas.

## Limites

As verificações não representam execução dos exemplos Python, do Airflow, Docker, Kubernetes ou serviços GCP.
Links externos não foram auditados nesta migração. Não houve publicação na internet.
A qualidade didática, versões dos laboratórios e lacunas curriculares continuam nas próximas etapas.

Para repetir as verificações automatizadas, consulte o README.
