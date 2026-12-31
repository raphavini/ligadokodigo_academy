# Liga do Kódigo Academy

Plataforma de cursos de tecnologia em português. **O site pronto está neste repositório, página por página.**
Ao clonar, você recebe os arquivos HTML, CSS e JavaScript. Não é necessário gerar ou compilar o site.

## Abrir o site

1. Clone este repositório.
2. Abra o arquivo `index.html` da raiz no navegador.
3. Escolha o curso no catálogo e navegue pelas aulas.

Os cursos estão dentro de `cursos/`, com uma página independente por aula e por seção do menu.

Os blocos de código têm um **ícone de cópia no canto superior direito da própria caixa**, tanto nas páginas quanto no HTML único. Ao copiar, o ícone mostra uma confirmação. A cópia preserva comandos e quebras de linha originais; se o navegador bloquear as APIs de cópia, o código pode ser selecionado para cópia manual.

As aulas 01 a 08 do Airflow também oferecem narração por IA com a voz Dora, acompanhamento do texto e retomada da posição por aula. Uma barra flutuante permite pausar e retomar a narração durante a leitura. Os MP3 são hospedados separadamente, como os podcasts. [Geração local e publicação da narração](desenvolvimento/airflow-academy/NARRACAO.md).

## Cursos

| Curso | Situação |
| --- | --- |
| [Airflow Academy](cursos/airflow-academy/index.html) | 51 aulas disponíveis em 8 módulos |
| Python Academy | Planejado, ainda sem aulas |
| SQL Academy | Planejado, ainda sem aulas |
| GCP Academy | Planejado, ainda sem aulas |
| Data Engineering Academy | Planejado, ainda sem aulas |
| [Databricks Academy](cursos/databricks-academy/index.html) | Em desenvolvimento · 20 módulos planejados |

## Estrutura do site

```text
ligadokodigo_academy/
├── index.html
├── assets/
├── cursos/
│   ├── airflow-academy/
│   │   ├── index.html
│   │   ├── aulas/
│   │   │   ├── aula01.html
│   │   │   └── ...
│   │   ├── modulos/
│   │   ├── assets/
│   │   ├── laboratorios/          # Exemplos para download nas aulas
│   │   └── downloads/
│   ├── python-academy/
│   ├── sql-academy/
│   ├── gcp-academy/
│   └── data-engineering-academy/
├── desenvolvimento/              # Fontes e ferramentas opcionais dos autores
└── .github/workflows/deploy.yml
```

## Hospedar

Copie `index.html`, `.nojekyll`, `assets/` e `cursos/` para uma hospedagem estática, mantendo a estrutura.
São os próprios arquivos finais versionados. Não existe etapa de geração obrigatória para publicar ou estudar.

A publicação automática na HostGator ocorre após a validação das atualizações da
branch `main`, incluindo merges de PRs. Cadastre os secrets deste repositório
conforme o [guia de configuração da HostGator](desenvolvimento/PUBLICACAO_HOSTGATOR.md).
O envio preserva os áudios hospedados separadamente e os demais arquivos remotos
que não fazem parte do artefato.

O podcast da aula 01 é carregado da hospedagem por URL e requer conexão, inclusive em cópias locais do site.
O M4A é mantido separadamente dos arquivos versionados. Ao atualizar a hospedagem, preserve o arquivo existente
em `cursos/airflow-academy/assets/podcasts/aula01-a-verdadeira-funcao-do-apache-airflow.m4a`; ele não acompanha os novos ZIPs.

O vídeo complementar da aula 01 é reproduzido pelo [YouTube](https://youtu.be/Kfq5bwuS3H4) e também exige conexão.
Seu MP4 não acompanha mais o repositório nem os ZIPs. O HTML único inclui o link para assistir on-line.

A aula 02 segue o mesmo padrão: [vídeo no YouTube](https://youtu.be/YT_U6nXN-iE) e podcast em
`cursos/airflow-academy/assets/podcasts/aula02-os-pilares-fundamentais-do-apache-airflow.m4a` na hospedagem.
Para a primeira publicação do podcast da aula 02, envie o pacote de mídia separado para a raiz do site,
mantendo essa estrutura. Nas atualizações seguintes, preserve os podcasts existentes na hospedagem.
As imagens das aulas 01 e 02 acompanham o repositório e ficam incorporadas ao HTML único para consulta offline.

A aula 03 também inclui infográfico, [vídeo público no YouTube](https://youtu.be/fw01ry_StqM) e podcast externo em
`cursos/airflow-academy/assets/podcasts/aula03-arquitetura-interna-do-apache-airflow-3.m4a`.
Envie o pacote separado desse podcast para a primeira publicação. Nas seguintes, preserve os três áudios já hospedados.
O infográfico acompanha as páginas e é incorporado à versão HTML única; vídeo e podcast exigem conexão.

A aula 04 inclui infográfico de revisão e podcast externo em
`cursos/airflow-academy/assets/podcasts/aula04-a-nova-arquitetura-do-airflow-3.m4a`, enviado no pacote separado de áudio.
O [vídeo complementar da aula 04](https://youtu.be/TYgSKXNkoow) está público no YouTube e incorporado à página da aula.
Preserve os podcasts existentes ao atualizar os arquivos do site.

As aulas 05 a 08 também incluem podcasts hospedados externamente. Os nomes esperados em
`cursos/airflow-academy/assets/podcasts/` são:

- `aula05-airflow-3-no-docker-compose-do-zero.m4a` — 16min13s.
- `aula06-como-criar-dags-resilientes-no-airflow-3.m4a` — 14min44s.
- `aula07-como-nao-derrubar-seu-cluster-no-airflow.m4a` — 21min58s.
- `aula08-a-nova-taskflow-api-no-airflow-3.m4a` — 22min31s.

Envie o pacote separado desses quatro áudios na primeira publicação. Eles não integram o Git nem o ZIP regular do site.
As aulas com complementos oferecem ícones e links após a apresentação, antes do conteúdo, além de atalhos no menu
lateral direito. Os atalhos incluem as durações dos vídeos e podcasts e levam diretamente ao material na mesma página.
No fim dos complementos, um link permite voltar aos atalhos. O HTML único mantém essa navegação e oferece os áudios como links.

Para usar GitHub Pages, é possível selecionar a branch `main` e a pasta `/ (root)` em **Settings → Pages**.
Também existe um workflow opcional: selecione **GitHub Actions** como origem e execute **Validar e publicar Academy**
com a opção `publicar`. O workflow verifica e publica as páginas existentes.

## Progresso

As marcações ficam no navegador. Para compartilhar o progresso entre páginas de forma consistente,
use o site hospedado ou um servidor local. Ao abrir arquivos diretamente, o armazenamento depende do navegador.
Exporte seu progresso antes de trocar de navegador, dispositivo ou endereço.

## Google Analytics

As páginas on-line incluem GA4 com o ID `G-J98Q2GDFSX`, reutilizando o fluxo do site principal.
A tag só é ativada em `https://academy.ligadokodigo.com.br`. Ambientes locais, cópias em outros domínios
e o HTML único para download não coletam dados por esta integração.
Para analisar apenas o Academy, filtre a dimensão **Nome do host** por `academy.ligadokodigo.com.br`.
Consulte o [roteiro de validação e ativação](desenvolvimento/ga4.md), incluindo a confirmação após o upload na hospedagem.

## Manutenção

As aulas 05 a 08 incluem vídeos complementares públicos, com player na página e link no HTML único:
[Docker Compose](https://youtu.be/neKfcQ4IVyc), [primeira DAG](https://youtu.be/Fxm20F1qx6Q),
[estrutura de projetos](https://youtu.be/kpnHIOUES_Y) e [TaskFlow API](https://youtu.be/CFNhkOgxdCk).
Os oito vídeos estão na [playlist Airflow Academy](https://www.youtube.com/playlist?list=PLRxNwsewqFaY), em ordem de aula.
As aulas 05 a 08 também oferecem infográficos de revisão com ampliação, download, descrição textual
e notas técnicas. As imagens são incorporadas ao HTML único para consulta offline.

Quem deseja apenas estudar ou hospedar pode usar diretamente as páginas prontas.
As fontes e as ferramentas opcionais para atualizar o conteúdo estão em [desenvolvimento/](desenvolvimento/README.md).

Os testes puros e as verificações estáticas estão registrados no [relatório da edição](desenvolvimento/airflow-academy/planejamento/validacao-edicao-completa.md). Integrações Airflow/Composer/GCP precisam ser executadas no ambiente de laboratório indicado. A licença ainda será definida pelo responsável.
