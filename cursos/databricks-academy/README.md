# Databricks Academy

Formação multicloud em Engenharia de Dados com Databricks, Apache Spark e arquitetura Lakehouse, publicada como parte da Liga do Kódigo Academy.

## Abrangência

- AWS (Amazon Web Services)
- Microsoft Azure
- Google Cloud Platform (GCP)

O curso não é centrado em um único provedor. Os fundamentos da plataforma e do processamento de dados serão apresentados como core comum; depois, as integrações e decisões de infraestrutura serão comparadas nos três ecossistemas.

## Acessar o curso

A experiência de aprendizagem para os alunos começa em [Visão geral do curso](index.html). A página reúne a apresentação e os atalhos para módulos e aulas.

## Diretrizes

- Conteúdo em português.
- Formação do básico ao avançado.
- Apache Spark aprofundado.
- Databricks e Lakehouse em AWS, Azure e GCP.
- Aulas práticas, laboratórios, exercícios e projeto integrador.
- Comparação de armazenamento, identidade, rede, ingestão, governança e custos.
- Preparação para as certificações Data Engineer Associate e Professional.

## Estrutura

- `index.html`: página inicial do curso.
- `modulos.html`: catálogo curricular.
- `modulos/`: páginas de apresentação dos módulos.
- `aulas/`: aulas publicadas em HTML.
- `assets/`: estilos, imagens e recursos do curso.
- `docs/`: documentação de autoria e ementa.
- `laboratorios/`: materiais executáveis e instruções práticas.
- `projetos/`: projetos progressivos e projeto final.
- `avaliacoes/`: quizzes, exercícios e simulados.

## Padrão de publicação

As páginas HTML são os arquivos finais consumidos diretamente pelo site estático da Academy. A documentação Markdown complementa o conteúdo para autoria, revisão e manutenção. Não criar uma segunda árvore de aulas em Markdown que concorra com as páginas publicadas.

## Cuidados com cloud

Cada laboratório deve identificar provedor, região, permissões, recursos que podem gerar custos, procedimento de limpeza e limitações da edição/workspace. Não é obrigatório manter contas pagas nos três provedores. Nunca versionar credenciais, tokens ou secrets.

## Atualização

Registrar nas aulas as versões, recursos e datas de validação relevantes. A disponibilidade depende da edição, provedor, região, configuração do workspace e evolução dos serviços Databricks e cloud.
