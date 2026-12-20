# Manutenção opcional

As páginas finais estão versionadas em `index.html`, `assets/` e `cursos/`.
Clonar e abrir o site não exige as ferramentas deste diretório.

Este diretório guarda as fontes Markdown e as ferramentas dos autores, preservadas para manutenção.
O HTML v27 de referência está em `airflow-academy/`, sem alteração.

## Atualizar conteúdo

Na raiz do repositório, após editar as fontes em `desenvolvimento/airflow-academy/curso/`:

```sh
python -m pip install -r desenvolvimento/requirements.txt
python desenvolvimento/ferramentas/construir.py
python desenvolvimento/ferramentas/verificar.py
```

O comando de atualização escreve os arquivos finais diretamente em `cursos/airflow-academy/`.
Inclua as páginas atualizadas no commit, junto com as fontes. Quem clonar já receberá essas páginas.
O catálogo principal é editado no `index.html` da raiz.

O podcast complementar da aula 01 é hospedado separadamente e referenciado por URL absoluta na fonte da aula.
O player e o download utilizam `https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula01-a-verdadeira-funcao-do-apache-airflow.m4a`.
O M4A não integra mais a versão atual do repositório nem os novos ZIPs de hospedagem. O HTML único mantém o link de download.
Ao publicar por upload, preserve esse arquivo já hospedado: não apague a pasta remota nem utilize sincronização com exclusão automática de arquivos ausentes no ZIP.
Clones e cópias locais precisam de conexão para reproduzir ou baixar o podcast. As cópias dos commits antigos permanecem no histórico Git; esta alteração não reescreve o histórico.

O vídeo complementar da aula 01 utiliza o YouTube: `https://youtu.be/Kfq5bwuS3H4`.
A aula oferece player responsivo sem reprodução automática, carregamento adiado e link para assistir no YouTube.
O iframe usa `youtube-nocookie.com` e `referrerpolicy="strict-origin-when-cross-origin"` para enviar o referenciador necessário à reprodução em páginas web.
O HTML único oferece somente o link, preservando a leitura offline e evitando dependências ativas de vídeo.
Em arquivos abertos por `file://`, utilize o link do YouTube se o player for bloqueado por ausência de referenciador HTTP.
O MP4 não integra a versão atual do repositório nem os novos ZIPs. As cópias de commits antigos permanecem no histórico Git.

O item 6 da aula 01 utiliza a ilustração em `airflow-academy/portal/assets/ilustracoes/`, com rodapé corrigido,
descrição textual e link para ampliar. No HTML único, a imagem é incorporada para leitura offline;
o link de tamanho original aponta para a imagem hospedada e exige conexão.
O item 11 inclui o infográfico de revisão após o resumo textual e antes das referências, com descrição acessível,
ampliação e download. Foram corrigidos o conceito de DAG, os nomes das tarefas no grafo e os rótulos de código/banco.
O verificador permite somente essas duas mudanças visuais, preservando o restante da aula e o snapshot v27.

### Materiais da aula 02

- Item 3: diagrama SVG com três extrações independentes que convergem em consolidar_dados e seguem para publicar_gold.
  O desenho em texto fica apenas em Descrição textual do fluxo, recolhida por padrão. A imagem também é incorporada ao livro offline.
- Item 5: infográfico de dependências e paralelismo, acrescentado após a explicação de XCom e armazenamento externo.
- Item 14: mapa de revisão dos conceitos, após o resumo e antes das referências.
- Ambas as figuras têm descrição textual, ampliação e download e são incorporadas ao HTML único.
- O mapa foi corrigido para distinguir definições e execuções, não prometer ausência de loops dentro das tarefas,
  tratar paralelismo como possibilidade sujeita a limites e separar logical_date de data_interval.
- Podcast: `https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula02-os-pilares-fundamentais-do-apache-airflow.m4a`.
- Vídeo: `https://youtu.be/YT_U6nXN-iE`, na mesma playlist de complementos da aula 01.
- MP4 e M4A não são versionados. O pacote separado do podcast contém o M4A com o nome e o caminho esperados,
  para envio inicial à hospedagem; os ZIPs regulares do site contêm somente as referências de mídia.
- Os testes conferem a posição das figuras, os bytes das imagens e a incorporação offline, a configuração dos players,
  as URLs externas e a ausência de MP4/M4A nos assets. Não substituem a confirmação de reprodução na hospedagem.

O verificador permite a substituição do diagrama do item 3 e os dois acréscimos visuais na aula 02,
mantendo a comparação do restante do texto e dos exemplos originais. Também confere as cinco tarefas e as quatro arestas do SVG.

### Materiais da aula 03

- Item 4: `aula03-fluxo-componentes.jpg` substitui a apresentação principal do fluxo ASCII. O bloco original fica preservado, recolhido em “Descrição textual do fluxo”. Introdução e explicação final são mantidas. A legenda explicita a serialização no Metadata DB, a seleção pelo Scheduler e o encaminhamento ao Executor, além da sequência das tarefas do exemplo. A imagem acompanha o site e é incorporada ao HTML único.
- Infográfico `aula03-arquitetura-airflow3.png` após o resumo do item 11 e antes das referências do item 12, com descrição textual recolhida, ampliação e download. A imagem original foi preservada; a legenda esclarece versionamento de bundles, parsing no Airflow 2.x e reavaliação de tarefas downstream sujeita às regras e à capacidade. A figura é incorporada ao HTML único para consulta offline.
- Podcast: `https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula03-arquitetura-interna-do-apache-airflow-3.m4a`, duração aproximada de 16min44s. Enviar o pacote de podcast separado à hospedagem na primeira publicação; preservar os áudios existentes nas atualizações.
- Vídeo público: `https://youtu.be/fw01ry_StqM`, duração aproximada de 7min53s, título `Airflow Aula 03 | Arquitetura do Apache Airflow 3`, com miniatura padronizada e terceira posição na playlist pública Airflow Academy.
- MP4/M4A permanecem fora do Git. O HTML único oferece os links de mídia, sem players ativos. O verificador aceita somente as duas figuras na seção histórica da aula 03, restaurando o bloco ASCII do item 4 para comparação, e mantém a comparação do restante do conteúdo e dos blocos de código.
- Referências utilizadas para conferir as notas do infográfico: [arquitetura](https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/overview.html), [arquitetura 2.8](https://airflow.apache.org/docs/apache-airflow/2.8.0/core-concepts/overview.html) e [regras de execução](https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html).

### Materiais da aula 04

- Infográfico original `aula04-mudancas-airflow3.png` após o resumo do item 12 e antes das referências, com descrição textual recolhida, ampliação, download e incorporação offline no livro. A legenda esclarece que a comparação 2.x é resumida e distingue versionamento estrutural de reprodução do código; o roteiro de migração inclui providers, ensaio, backup e plano de retorno.
- Podcast: `https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/aula04-a-nova-arquitetura-do-airflow-3.m4a`, duração aproximada 20min08s. O pacote de áudio separado deve ser enviado à hospedagem na primeira publicação; não contém outros podcasts.
- Vídeo público: `https://youtu.be/TYgSKXNkoow`, título `Airflow Aula 04 | O que mudou no Apache Airflow 3`, duração aproximada de 8 minutos (7min59s na interface do YouTube). Miniatura padronizada aplicada e quarta posição confirmada na playlist pública. A aula inclui player responsivo sem autoplay e link alternativo; o livro oferece somente o link.
- A verificação preserva o texto e os blocos de código históricos, permitindo somente a nova figura na seção original. MP4/M4A não são versionados.
- Referências de conferência: [upgrade para Airflow 3](https://airflow.apache.org/docs/apache-airflow/stable/installation/upgrading_to_airflow3.html) e [configuração de catchup](https://airflow.apache.org/docs/apache-airflow/stable/configurations-ref.html).

### Vídeos das aulas 05 a 08

Publicados em 20/12/2026, com títulos numerados, descrição com link para a aula, miniaturas da Academy e posições 5 a 8 na playlist pública:

| Aula | Vídeo | Duração aproximada |
| --- | --- | --- |
| 05 — Ambiente local com Docker Compose | https://youtu.be/neKfcQ4IVyc | 7 min |
| 06 — Sua primeira DAG no Apache Airflow 3 | https://youtu.be/Fxm20F1qx6Q | 5 min 45 s |
| 07 — Estrutura de projetos e DAGs | https://youtu.be/kpnHIOUES_Y | 7 min 39 s |
| 08 — TaskFlow API em profundidade | https://youtu.be/CFNhkOgxdCk | 7 min 09 s |

Os complementos ficam após a seção histórica, preservando texto e código. O verificador confere um único iframe por página, ID correto, configuração sem autoplay e link alternativo também no livro. MP4s e miniaturas do YouTube ficam fora do site versionado.

### Podcasts e acesso aos materiais — aulas 01 a 08

As aulas05–08 receberam podcasts com duração lida dos metadados dos arquivos originais:

| Aula | Arquivo em `assets/podcasts/` na hospedagem | Duração |
| --- | --- | --- |
| 05 | `aula05-airflow-3-no-docker-compose-do-zero.m4a` | 16:13 |
| 06 | `aula06-como-criar-dags-resilientes-no-airflow-3.m4a` | 14:44 |
| 07 | `aula07-como-nao-derrubar-seu-cluster-no-airflow.m4a` | 21:58 |
| 08 | `aula08-a-nova-taskflow-api-no-airflow-3.m4a` | 22:31 |

Os players usam `preload=none`, controles nativos e nenhum autoplay. Os M4A não são versionados; publique o pacote separado na raiz da hospedagem sem apagar os áudios anteriores. O livro contém links de download, sem players ou áudios incorporados.

`material_navigation()` em `airflow-academy/ferramentas/construir.py` identifica automaticamente as seções de vídeo/podcast e figuras existentes em cada aula. Antes de montar o mapa de âncoras, injeta navegação com ícones SVG e duração após o hero, antes de `lesson-layout`, e links no início de `lesson-aside`. Após os complementos, acrescenta retorno para `#aulaNN-materiais`. Sem complementos, não gera menus vazios. A navegação funciona sem JavaScript e no livro; CSS inclui adaptação para telas estreitas e oculta os atalhos na impressão.

O verificador remove somente os dois blocos de navegação gerados ao comparar a prosa histórica. Verificações separadas exigem os atalhos iniciais e laterais, os destinos exatos e o retorno nas oito aulas, além da integridade dos podcasts, vídeos e imagens. O conteúdo histórico das fontes permanece inalterado.

### Infográficos das aulas 05 a 08

Os quatro PNGs fornecidos pelo autor em 20/12/2026 foram preservados byte a byte, todos com 2720 × 1530 pixels. As fontes ficam em `airflow-academy/portal/assets/ilustracoes/`, com cópias públicas em `../cursos/airflow-academy/assets/ilustracoes/`:

- `aula05-ambiente-docker-compose.png`: preparação, serviços e operação local.
- `aula06-primeira-dag-resiliente.png`: primeira DAG e pipeline de vendas.
- `aula07-arquitetura-projetos.png`: organização de código e parsing.
- `aula08-taskflow-api.png`: autoria, XComArg e uso de XCom.

As seções `aulaNN-infografico` ficam após o conteúdo histórico e antes do vídeo, com figuras `aulaNN-revisao-visual`, texto alternativo, descrição recolhida, ampliação e download. O livro incorpora as imagens em base64. A publicação precisa incluir as imagens e os HTMLs atualizados.

As legendas esclarecem as simplificações dos originais: remoção de volumes pelo Compose, idempotência versus logs, instalação dos pacotes de `src/`, serialização via Metadata DB e limites de XCom. O código `@python()` no desenho da aula08 é simbólico; a legenda orienta usar os decorators públicos de `airflow.sdk`. As fontes oficiais estão linkadas junto das figuras. Nenhum texto ou bloco de código anterior foi substituído.

O loader GA4 compartilhado é mantido em `assets/analytics.js` neste diretório e copiado pelo gerador
para os assets públicos da plataforma e do curso. Consulte [GA4: configuração e ativação](ga4.md).

## Validar sem gerar

```sh
python desenvolvimento/ferramentas/verificar.py
```

Requer Python 3.10+ e Node.js para as verificações; não precisa instalar Markdown nem gerar páginas.
Verifica links locais, quizzes e progresso; preserva as 26 aulas originais e seus 172 blocos de código, e confere as 25 novas aulas e seus exemplos. Os testes puros de dados e paginação também são executados.

## Servidor opcional

```sh
python desenvolvimento/ferramentas/servir.py --porta 8767
```

Abra http://127.0.0.1:8767/. O servidor apenas serve os arquivos prontos, sem compilação ou geração.

## GitHub Pages

O workflow valida os arquivos existentes e copia somente `index.html`, `.nojekyll`, `assets/` e `cursos/`
para o artefato interno de publicação. Essa cópia não gera nem converte páginas.
Nenhum ZIP de distribuição é adicionado ao repositório. O site final permanece versionado em arquivos individuais.
