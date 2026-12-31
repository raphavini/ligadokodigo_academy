# Narração das aulas 01 a 08

As aulas 01 a 08 recebem narração pré-gerada. O navegador reproduz um MP3; não há síntese de voz, API paga ou geração durante a visita. A voz Dora, do Kokoro 82M, em português brasileiro, foi escolhida pelo Raphael após o piloto da aula 01. Os áudios aprovados das aulas anteriores são preservados; as novas aulas usam a mesma voz e velocidade de geração. Revisar pronúncias técnicas ao avaliar novos áudios.

## Recorte e funcionamento

- Aula 01: apresentação, seções explicativas 1 a 8 e resumo 11; duas figuras e duas tabelas.
- Aula 02: apresentação, seções explicativas 1 a 11 e resumo 14; três figuras, quatro tabelas e quatro exemplos em blocos de código. Exercício 12, quiz 13, referências 15 e complementos ficam fora.
- Aula 03: apresentação, seções explicativas 1 a 8 e resumo 11; duas figuras e duas tabelas. Exercício 9, avaliação 10, referências 12 e complementos ficam fora. Inclui os destaques explicativos e as legendas de leitura do fluxo e do infográfico; o desenho ASCII é anunciado e pulado.
- Aula 04: apresentação, seções explicativas 1 a 9 e resumo 12; uma figura, uma tabela e cinco blocos de código anunciados e pulados. Inclui os títulos das comparações, os destaques e a descrição/observações do infográfico. Laboratório 10, avaliação 11, referências e complementos ficam fora.
- Aula 05 (revisada para o laboratório 3.4.1): apresentação, explicações das seções 1 a 11, resumo 14 e descrição do infográfico. São 46 blocos de código/comandos anunciados e pulados, três tabelas anunciadas e uma figura. Inclui UID/Fernet, primeiro boot, healthchecks, worker, permissões e logs por instância. Exercício/checklist 12, avaliação 13 e lista de referências ficam fora. Os boxes misturam prosa e comandos: seus títulos e explicações são narrados separadamente, sem ler o código.
- Aula 06: apresentação, explicações das seções 1 a 14, resumo 17 e descrição do infográfico de revisão. São quinze blocos de código anunciados e pulados, nenhuma tabela e uma figura. Desafio 15, avaliação 16 e lista de referências sob o título 17 ficam fora. Inclui parsing, validação, dependências, retries, parâmetros, XCom e idempotência. Os valores monetários do exemplo são preparados por extenso apenas no texto falado.
- Aula 07 (módulo 02): apresentação, seções explicativas 1 a 8, explicações sobre teste unitário da seção 10, resumo 13 e descrição do infográfico. São sete blocos de código anunciados e pulados, duas tabelas anunciadas e uma figura. Laboratório 9, checklist 11, avaliação 12 e referências ficam fora. Inclui as observações sobre disponibilizar o pacote e consultar os metadados via Scheduler.

- Aula 08 (módulo 02): apresentação, seções explicativas 1 a 10, resumo 14 e descrição do infográfico. São seis blocos de código anunciados e pulados, duas tabelas anunciadas e uma figura. Laboratório 11, checklist 12, avaliação 13 e lista de referências ficam fora. Inclui os destaques sobre declaração versus execução, o contrato de XCom e a legenda corretiva do infográfico sobre @python(), tamanho dos retornos e múltiplas saídas.

As figuras usam suas descrições existentes; os diagramas ASCII recolhidos são anunciados sem ler os caracteres. As tabelas dessas aulas não têm descrição textual: o áudio anuncia a presença e orienta a consulta na página. Blocos de código são anunciados e pulados; termos técnicos no corpo do texto e a explicação do exemplo da seção 9 da aula 02 continuam na leitura. Exercícios, respostas e quizzes nunca entram no áudio.

`curso/narracoes/aulaNN-roteiro.json` guarda texto original, texto falado e alvos. `aulaNN.json` acrescenta os tempos medidos do áudio e seu hash. A marcação não altera o texto original. O gerador bloqueia a publicação se o conteúdo mudar sem atualizar a narração. O destaque corresponde a parágrafos, títulos, listas ou figuras, não a palavras individuais. O recorte editorial é explícito por aula; adicionar um manifesto de outra aula não a habilita automaticamente.

O player oferece controles nativos, velocidade, seleção de seção, trechos anterior/seguinte, parada e rolagem opcional. A posição é salva em `localStorage`, separada por aula e vinculada à versão do áudio, sem alterar o progresso do curso. Ao retornar, o aluno escolhe continuar ou recomeçar; não há reprodução automática. Podcast e narração pausam um ao outro. Abas da mesma origem e perfil do navegador compartilham a posição salva, mas a reprodução não é sincronizada entre elas; dispositivos diferentes não compartilham a posição. O HTML único contém somente links para os áudios on-line.

Nas aulas 05 a 08, o infográfico de revisão fica depois do conteúdo principal. Ele também integra o hash do roteiro; alterações nessa figura bloqueiam a publicação de uma narração antiga. Cada alvo da sincronização é conferido por posição, tag e hash, inclusive fora da seção principal.

## Controles flutuantes

Nas aulas 01 a 08, uma barra compacta aparece no rodapé após iniciar a narração, quando o controle de áudio principal sai da área visível. Ela mostra aula e tempo, permite pausar/retomar e oferece o botão **Player completo**, que retorna ao painel e posiciona o foco em seu controle de leitura.

A barra permanece disponível durante uma pausa. Ela se recolhe ao retornar ao player principal, parar ou concluir a narração, ocorrer um erro ou iniciar o podcast. No celular, respeita a área inferior da tela e sai da frente quando o menu de navegação é aberto. A impressão não inclui a barra. Não há reprodução automática ao abrir ou trocar de aula.

Os dois conjuntos de controles usam o mesmo elemento de áudio, com a mesma posição e velocidade. A implementação usa os MP3 existentes. A publicação exige atualizar as páginas e os arquivos `narracao.js` e `narracao.css`; as URLs de ambos recebem uma versão derivada dos arquivos para atualizar o cache.

As fontes de cada aula são resolvidas pelo catálogo `curso/curso.json`. Isso inclui as aulas 07 e 08 no módulo 02; o gerador continua aceitando apenas aulas com recorte editorial explicitamente habilitado.

## Geração local gratuita no Windows

Ambiente isolado fora do repositório, Python 3.12; geração por CPU. Executar a partir da pasta `Estudos`:

```powershell
python -m venv .venv-narracao
& .\.venv-narracao\Scripts\python.exe -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
& .\.venv-narracao\Scripts\python.exe -m pip install kokoro==0.9.4 'transformers==4.57.6' soundfile==0.14.0 imageio-ffmpeg==0.8.2 espeakng-loader==0.2.4 markdown==3.10.2
& .\.venv-narracao\Scripts\python.exe ligadokodigo_academy/desenvolvimento/airflow-academy/ferramentas/gerar_narracao.py prepare --aula aula08
& .\.venv-narracao\Scripts\python.exe ligadokodigo_academy/desenvolvimento/airflow-academy/ferramentas/gerar_narracao.py generate --aula aula08 --voice pf_dora
```

O primeiro uso baixa o modelo público e as vozes do Hugging Face. O texto é processado localmente. Modelo, caches, WAVs e MP3 ficam em `Estudos/materiais-narracao-airflow`, fora do Git. Não é necessário instalar eSpeak globalmente: a DLL fica no ambiente virtual. Os trechos têm limite explícito e verificação de cobertura/fonemas para evitar truncamento. O glossário só altera o roteiro falado. Revisar as pronúncias ao mudar a voz.

Após gerar, na raiz do repositório:

```powershell
python desenvolvimento/ferramentas/construir.py
python desenvolvimento/ferramentas/verificar.py
python desenvolvimento/ferramentas/servir_narracao.py --aula aula08
```

Abrir `http://127.0.0.1:8765/cursos/airflow-academy/aulas/aula08.html`. Esse servidor troca a URL do MP3 apenas na resposta de preview, suporta requisições parciais e não muda os arquivos públicos. Analytics permanece inativo em localhost. Para outra aula habilitada, altere o valor de `--aula`. O teste opcional `verificacoes/narracao_browser.py --aula aula08` requer Playwright e Chrome; os testes do CI não precisam deles nem do modelo de voz.

## Hospedagem

O ZIP do site contém páginas e recursos estáticos. O ZIP de narração contém o MP3 no caminho `cursos/airflow-academy/assets/narracoes/`. Extrair ambos na raiz da hospedagem, preservando as pastas existentes de podcasts. A ordem entre os dois pacotes não importa; é preciso enviar ambos. O nome do áudio contém hash; não renomear. O servidor deve servir `audio/mpeg` e aceitar requisições `Range` para navegação pelo áudio.

Após o upload, testar reprodução, avanço, pausa/retomada após recarregar, velocidade e podcast. Validar também em um celular real; a simulação de tela móvel não substitui Safari/iOS ou Android físico. O áudio não fica no Git, seguindo o padrão adotado para os podcasts.

## Créditos e licenças

- Modelo e vozes: [hexgrad/Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), Apache 2.0. Voz `pf_dora`; alternativas de amostra `pm_alex` e `pm_santa`.
- Motor: [hexgrad/kokoro](https://github.com/hexgrad/kokoro), versão 0.9.4, Apache 2.0.
- Fonemização: eSpeak NG, via espeakng-loader 0.2.4 e phonemizer-fork 3.3.2, somente na ferramenta local. Consultar os avisos das dependências no ambiente instalado; não são distribuídas com o site.
- Codificação: FFmpeg/libmp3lame incluído no imageio-ffmpeg, usado somente localmente.

As licenças do modelo e o registro do ambiente ficam junto aos arquivos de geração locais. Não atribuir autoria humana à voz sintética. Não expandir para outras aulas sem nova solicitação.
