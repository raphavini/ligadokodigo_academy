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

## Materiais de apoio das aulas 01 e 02

As aulas incluem atalhos no início e no menu lateral para vídeo, podcast e
infográfico, além de navegação anterior/próxima no início e no fim da página.
Os players de podcast usam controles nativos, sem reprodução automática nem
download antecipado das mídias. No celular, os atalhos permanecem no início da aula.

| Aula | Vídeo | Podcast |
| --- | --- | --- |
| 01 | Dominando Databricks — 7 min 13 s | Do notebook à produção no Databricks — 20 min 12 s |
| 02 | Pré-requisitos técnicos — 8 min 06 s | Estabilizando Streaming e Clusters no Databricks — 12 min 44 s |

Os infográficos originais ficam em `assets/ilustracoes/`, com opção de ampliar,
baixar e consultar uma descrição textual. Os M4A ficam em `assets/podcasts/` e
acompanham o artefato de publicação do site: o merge do PR envia os áudios para
a HostGator pela automação existente. Seus arquivos originais foram preservados.

A playlist pública [Databricks Academy](https://www.youtube.com/playlist?list=PLN2ReAYDkPn4) foi criada no canal @ligadokodigo. O [vídeo da aula 02](https://www.youtube.com/watch?v=CCis_emRjdk) está público, processado e com incorporação permitida. O envio da aula 01 permanece pendente pelo limite do plano gratuito do Upload-Post (um vídeo no YouTube a cada 30 dias). Os MP4
originais ficam fora do Git. O manifesto `assets/midias.json` registra nomes
originais, durações, tamanhos e hashes SHA-256 dos seis materiais, além das URLs
dos podcasts e dos IDs do YouTube. Enquanto `youtube_id` estiver vazio, a seção
de vídeo mostra uma indicação de disponibilidade futura. O PR permanece em
rascunho até a publicação do vídeo restante e a inserção do embed da aula 01. A aula 02 já inclui o player do YouTube.

O podcast da aula 02 é um complemento opcional que antecipa streaming e clusters;
esses tópicos serão aprofundados nos módulos técnicos. Ele não substitui a
revisão de pré-requisitos apresentada no texto da aula.

## Cuidados com cloud

Cada laboratório deve identificar provedor, região, permissões, recursos que podem gerar custos, procedimento de limpeza e limitações da edição/workspace. Não é obrigatório manter contas pagas nos três provedores. Nunca versionar credenciais, tokens ou secrets.

## Atualização

Registrar nas aulas as versões, recursos e datas de validação relevantes. A disponibilidade depende da edição, provedor, região, configuração do workspace e evolução dos serviços Databricks e cloud.
