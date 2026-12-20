# Validação da edição completa

Data: 17/12/2026.

## Escopo entregue

O curso contém 51 aulas em oito módulos: 26 aulas históricas e 25 novas aulas. O módulo 4 usa os rótulos 4.1–4.6 para preservar os números e URLs históricos das demais aulas. Cada aula permanece em sua própria página HTML; a edição em HTML único também foi atualizada.

As novas aulas incluem objetivos, pré-requisitos, conceitos, laboratório guiado, exercícios com gabarito, três quizzes com explicações, critérios de conclusão e referências oficiais. Os exemplos estão disponíveis individualmente para download. O projeto final inclui DAG, biblioteca de normalização, SQL e testes.

A estimativa editorial soma 95h40–100h50, incluindo 20 horas de projeto final. Essa duração ainda precisa ser calibrada com uma turma piloto.

## Verificações automatizadas

Comandos executados na raiz do repositório:

```sh
python desenvolvimento/ferramentas/construir.py
python desenvolvimento/ferramentas/verificar.py
git diff --check
```

- 69 páginas HTML públicas, incluindo a página inicial da plataforma e o livro único.
- Links, arquivos de download, âncoras e IDs das páginas conferidos.
- Texto e 172 blocos de código das 26 aulas históricas comparados ao HTML v27 original.
- Atualizações visuais autorizadas na aula 01: diagrama textual do item 6 substituído por ilustração e infográfico de revisão acrescentado ao item 11, após o resumo e antes das referências. Ambos têm descrição acessível. O verificador aceita somente essas mudanças e mantém a comparação do restante da aula e dos 172 blocos. As duas imagens são incorporadas ao HTML único para leitura offline; o snapshot v27 permanece intacto.
- Aula 02: infográfico de dependências acrescentado ao item 5 e mapa conceitual revisado ao item 14. As duas figuras têm descrição, ampliação, download e incorporação offline no livro. O texto e os exemplos anteriores são preservados e comparados ao v27. Podcast e vídeo são referenciados por hospedagem externa e YouTube, sem incluir os binários MP4/M4A no Git.
- Aula 02, item 3: representação textual substituída por um SVG; a versão em texto fica recolhida em Descrição textual do fluxo. Imagem e descrição seguem o parágrafo da aula: três extrações independentes convergem na consolidação, seguida da publicação. O verificador aceita essa substituição pontual, confere as cinco tarefas e as quatro arestas e mantém a comparação do restante da aula com o v27.
- Aula 03: infográfico original acrescentado após o resumo do item 11, com descrição, ampliação, download e notas sobre as simplificações de bundles, parsing 2.x e elegibilidade downstream. A comparação com o v27 permite somente esse acréscimo na seção histórica. Podcast hospedado externamente e vídeo público no YouTube foram acrescentados como complementos, sem binários MP4/M4A no Git; o HTML único incorpora a figura e oferece somente links de mídia.
- Aula 03, item 4: imagem do fluxo de componentes acrescentada no lugar da apresentação principal em ASCII. O bloco original continua intacto, dentro de descrição textual recolhida; o verificador restaura esse bloco ao comparar com o v27 e confere os 172 blocos originais. Introdução e parágrafo final mantidos; imagem JPEG incorporada ao livro e copiada sem alteração para o site.
- Aula 04: infográfico original acrescentado após o resumo do item 12, com descrição textual, ampliação, download, incorporação offline e legenda que esclarece as simplificações. Texto histórico e blocos preservados, com exceção restrita à figura. Podcast externo configurado e empacotado separadamente; vídeo publicado em https://youtu.be/TYgSKXNkoow, com capa aplicada e quarta posição na playlist pública. Player conferido no site gerado; livro mantém somente o link, sem iframe.
- Conteúdo das 25 novas aulas comparado entre fontes, páginas e edição única.
- Sintaxe de 29 arquivos Python dos laboratórios verificada por AST, sem executar suas dependências.
- Arquivos JSON dos exemplos decodificados; cópias públicas dos laboratórios comparadas byte a byte às fontes.
- Cinco testes Node do progresso local.
- Oito testes unitários da normalização de vendas, janelas e política de atualização.
- Quatro testes unitários da paginação HTTP com respostas simuladas.

O verificador pode ser executado sem instalar Airflow. Os 17 testes acima exercitam progresso e regras isoladas; não são testes de integração cloud.

## Limites da validação

Não foram executados nesta edição: parsing das DAGs com Airflow e providers instalados, tarefas em scheduler/worker/Triggerer, containers, SQL no BigQuery, Terraform, Composer, Dataproc, autenticação, IAM ou rede GCP. Os arquivos `test_dags.py` foram fornecidos para execução com pytest no ambiente Airflow e não integram a contagem dos testes executados aqui.

As referências usam Airflow 3.4.1 para o laboratório local. A imagem Composer deve ser escolhida entre as versões efetivamente disponíveis na região, com sua própria matriz de compatibilidade. Os identificadores de recursos e parâmetros de exemplo precisam ser ajustados ao laboratório do aluno.

Os resultados apresentados nos roteiros são expectativas a verificar durante a prática. A entrega do conteúdo não representa certificação de funcionamento em produção.

## Publicação

### Podcasts 05–08 e navegação dos complementos — 20/12/2026

- Quatro novos podcasts com URLs externas, controles nativos, carregamento sob demanda e links de download. Durações: 16:13, 14:44, 21:58 e 22:31. Pacote separado validado byte a byte contra os originais; nenhum M4A no Git ou no ZIP regular do site.
- Atalhos estáticos com ícones e duração após a apresentação e antes do conteúdo, e links no menu lateral direito, nas aulas01–08. Figuras existentes também são listadas. Retorno aos atalhos após os complementos, funcionamento sem JavaScript e no livro. Aulas sem materiais não recebem menus vazios.
- Construção e verificação completas passaram: links/âncoras, igualdade de conteúdo entre site/livro, comparação histórica, 12 ilustrações, oito podcasts e vídeos, downloads e 30 testes. A comparação histórica ignora somente os dois menus gerados, que são validados separadamente.
- A ferramenta de navegação não iniciou nesta sessão; não foi possível conferir visualmente o layout renderizado. Foram verificadas a estrutura HTML, regras responsivas e âncoras. Nenhum upload à hospedagem, teste de reprodução dos novos áudios em produção ou laboratório Docker/Airflow/GCP foi executado nesta alteração.

### Infográficos das aulas 05 a 08 — 20/12/2026

- Quatro PNGs originais de 2720 × 1530 adicionados sem edição, como revisão após o conteúdo histórico e antes dos vídeos. Texto alternativo, descrição recolhida, notas técnicas, ampliação e download em cada figura; incorporação offline no livro.
- Notas conferidas nas referências oficiais do Airflow e Docker: persistência e remoção de volumes, idempotência, distribuição de pacotes, fluxo de serialização e tamanho dos valores de XCom. Os links ficam nas legendas; a imagem da aula08 usa código ilustrativo e a nota indica os decorators corretos.
- Construção e verificação completas passaram: 69 HTMLs, 12 ilustrações com bytes conferidos entre fontes, publicação e livro, 26 aulas históricas e 172 blocos preservados, downloads, 29 scripts por AST e 30 testes. A checagem também exige a revisão fora da seção histórica e antes do vídeo.
- Não executados Docker/Airflow/GCP nem nova validação do site hospedado nesta alteração. É necessário subir o novo pacote para a hospedagem externa.

### Vídeos das aulas 05 a 08 — 20/12/2026

- Quatro complementos adicionados após o conteúdo histórico, com um player YouTube por página, sem autoplay, e links alternativos preservados no HTML único.
- IDs: aula05 `neKfcQ4IVyc`, aula06 `Fxm20F1qx6Q`, aula07 `kpnHIOUES_Y`, aula08 `CFNhkOgxdCk`. Studio confirmou as oito aulas públicas na playlist, em ordem 01–08.
- Construção e verificação completas passaram: 69 HTMLs, links e âncoras locais, 26 aulas históricas, 172 blocos de código, oito ilustrações, 29 scripts por AST, downloads e 30 testes automatizados. O verificador cobre os oito vídeos, incluindo ausência de players no livro.
- Nenhum laboratório Docker/Airflow/GCP nem revisão integral do conteúdo audiovisual foi executado nesta alteração. A conferência de publicação foi feita no Studio; a hospedagem externa requer upload do pacote atualizado.

As páginas finais estão versionadas em `cursos/airflow-academy/`. Quem clonar o repositório já recebe o site. As fontes e ferramentas em `desenvolvimento/` servem à manutenção do conteúdo; o visitante e a hospedagem estática não precisam executá-las.

O ZIP de hospedagem contém a página inicial, assets, cursos e exemplos para download. Atualizar o GitHub não altera automaticamente uma hospedagem externa mantida por upload manual.
