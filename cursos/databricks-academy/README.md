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

A playlist pública [Databricks Academy](https://www.youtube.com/playlist?list=PLN2ReAYDkPn4), no canal @ligadokodigo, reúne os vídeos públicos da [aula 01](https://www.youtube.com/watch?v=6w2pRIm6lkM) e da [aula 02](https://www.youtube.com/watch?v=CCis_emRjdk), ambos com miniaturas personalizadas. As duas páginas incluem o player do YouTube e links para assistir diretamente e acessar a playlist.

Os MP4 originais ficam fora do Git. O manifesto `assets/midias.json` registra nomes
originais, durações, tamanhos e hashes SHA-256 dos seis materiais, além das URLs
dos podcasts, dos IDs do YouTube e dos metadados das miniaturas.

O podcast da aula 02 é um complemento opcional que antecipa streaming e clusters;
esses tópicos serão aprofundados nos módulos técnicos. Ele não substitui a
revisão de pré-requisitos apresentada no texto da aula.

## Materiais de apoio da aula 03

A aula 03 inclui o vídeo [Tour pelo Databricks](https://www.youtube.com/watch?v=qLhwSapnufU), o podcast **Arquitetura do ambiente de desenvolvimento no Databricks** (25 min 34 s) e o infográfico **Guia prático do ambiente Databricks**. Os materiais seguem o padrão de atalhos, menu lateral, players e downloads das outras aulas. O podcast e o infográfico originais acompanham o artefato publicado na HostGator; o vídeo fica no YouTube. Os exercícios com respostas recolhidas foram preservados e a navegação conecta as aulas 02, 03 e 04.

## Materiais de apoio da aula 04

A aula 04 segue o mesmo padrão de atalhos, menu lateral e players das aulas 01 e 02. O vídeo [GitHub e laboratórios](https://www.youtube.com/watch?v=y2RkcS89gp8) fica na playlist Databricks Academy. O podcast original **Erros no Git que custam milhões** (30 min 31 s) e o infográfico **Organização do GitHub e padrão dos laboratórios** acompanham o artefato publicado após o merge. Os arquivos são preservados e registrados em `assets/midias.json`. A navegação liga as aulas 03, 04 e 05, mantendo o acesso ao Laboratório 00.

## Materiais de apoio da aula 05

A aula 05 inclui o [vídeo completo sobre ecossistema e Lakehouse](https://www.youtube.com/watch?v=0ZaW_mVSu3w) (7 min 01 s) e o [Short O que é Lakehouse?](https://www.youtube.com/shorts/SDiAFsoSNPs) (1 min 01 s). O Short foi reconhecido pelo YouTube como vídeo vertical e tem a aula completa como vídeo relacionado. Na página, ele recebe uma seção própria e um player 9:16 de até 360 px, com atalho no início e no menu lateral.

O podcast original **Arquitetura Databricks e o paradigma Lakehouse** (16 min 15 s) e o infográfico **O ecossistema Databricks e o paradigma Lakehouse** acompanham o artefato de publicação. Os quatro materiais estão registrados em `assets/midias.json`, com nomes, durações, tamanhos e hashes dos originais. A navegação conecta as aulas 04, 05 e 06; conteúdo e exercícios existentes foram preservados. Os dois MP4 ficam no YouTube e fora do Git.

## Exercícios com respostas

Todas as 154 aulas incluem perguntas de fixação com respostas sugeridas. A aula 01 mantém suas seis perguntas originais; as demais oferecem cinco perguntas sobre seus respectivos temas. Cada resposta começa recolhida e pode ser aberta pelo controle **VER RESPOSTA**, por clique, toque ou teclado, e fechada por **OCULTAR RESPOSTA**. A interação usa os elementos nativos `details` e `summary`, sem JavaScript.

Os exercícios são mantidos diretamente nas páginas HTML publicadas. Ao editar uma aula, preserve a seção `lesson-exercises`, os IDs das perguntas e a associação de cada controle à sua pergunta. O verificador do curso confere cobertura, quantidade, respostas preenchidas, atalhos e estado inicial recolhido. Os desafios e as atividades práticas continuam separados das respostas de fixação.

## Cuidados com cloud

Cada laboratório deve identificar provedor, região, permissões, recursos que podem gerar custos, procedimento de limpeza e limitações da edição/workspace. Não é obrigatório manter contas pagas nos três provedores. Nunca versionar credenciais, tokens ou secrets.

## Atualização

Registrar nas aulas as versões, recursos e datas de validação relevantes. A disponibilidade depende da edição, provedor, região, configuração do workspace e evolução dos serviços Databricks e cloud.

## Menu de módulos e aulas

As páginas do curso incluem navegação lateral com os 20 módulos, 154 aulas e
20 laboratórios. O módulo atual fica aberto e a página atual é identificada por
`aria-current="page"`. Em telas pequenas, o menu pode ser expandido no início
da página. A aula 04 também destaca o acesso ao Laboratório 00 antes dos materiais.

O menu acompanha o HTML pronto e funciona sem compilação. Ao alterar os planos
dos módulos, atualize suas cópias estáticas com:

```powershell
python cursos/databricks-academy/scripts/update_navigation.py
```

Os estilos do menu ficam em `assets/navigation.css`, com versão pelo conteúdo
no endereço usado pelo HTML. Isso evita que o CSS principal antigo, mantido
em cache, deixe o menu sem formatação. Ao alterar esse CSS, execute também
o atualizador para renovar a versão nas páginas.

Verifique os links com `scripts/verify_course.py`. O teste opcional
`scripts/verify_navigation_browser.py` usa Playwright e Chrome para conferir o
menu nas larguras 1440, 1024, 768 e 390 px.
