# Narração da aula 01 — versão para validação

Somente a aula 01 recebe narração pré-gerada. O navegador reproduz um MP3; não há síntese de voz, API paga ou geração durante a visita. A voz inicial é Dora, do Kokoro 82M, em português brasileiro. A qualidade da voz e a pronúncia dos termos técnicos aguardam validação editorial do Raphael.

## Recorte e funcionamento

O roteiro inclui apresentação, seções explicativas 1 a 8 e resumo da seção 11. Exclui exercício, quiz, respostas, referências e materiais complementares. Lê descrições existentes das duas figuras. Como as duas tabelas não têm descrição textual, anuncia a presença e orienta a consulta na página. Blocos de código são anunciados e pulados; termos técnicos no corpo do texto continuam na leitura.

`curso/narracoes/aula01-roteiro.json` guarda texto original, texto falado e alvos. `aula01.json` acrescenta os tempos medidos do áudio e seu hash. A marcação não altera o texto original. O gerador bloqueia a publicação se o conteúdo mudar sem atualizar a narração. O destaque corresponde a parágrafos, títulos, listas ou figuras, não a palavras individuais.

O player oferece controles nativos, velocidade, seleção de seção, trechos anterior/seguinte, parada e rolagem opcional. A posição é salva em `localStorage`, separada do progresso do curso e vinculada à versão do áudio. Ao retornar, o aluno escolhe continuar ou recomeçar; não há reprodução automática. Podcast e narração pausam um ao outro. A retomada depende do armazenamento do navegador; abas ou dispositivos diferentes não compartilham a posição. O HTML único contém somente um link para o áudio on-line.

## Geração local gratuita no Windows

Ambiente isolado fora do repositório, Python 3.12; geração por CPU. Executar a partir da pasta `Estudos`:

```powershell
python -m venv .venv-narracao
& .\.venv-narracao\Scripts\python.exe -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
& .\.venv-narracao\Scripts\python.exe -m pip install kokoro==0.9.4 'transformers==4.57.6' soundfile==0.14.0 imageio-ffmpeg==0.8.2 espeakng-loader==0.2.4 markdown==3.10.2
& .\.venv-narracao\Scripts\python.exe ligadokodigo_academy/desenvolvimento/airflow-academy/ferramentas/gerar_narracao.py prepare
& .\.venv-narracao\Scripts\python.exe ligadokodigo_academy/desenvolvimento/airflow-academy/ferramentas/gerar_narracao.py samples
& .\.venv-narracao\Scripts\python.exe ligadokodigo_academy/desenvolvimento/airflow-academy/ferramentas/gerar_narracao.py generate --voice pf_dora
```

O primeiro uso baixa o modelo público e as vozes do Hugging Face. O texto é processado localmente. Modelo, caches, WAVs e MP3 ficam em `Estudos/materiais-narracao-airflow`, fora do Git. Não é necessário instalar eSpeak globalmente: a DLL fica no ambiente virtual. Os trechos têm limite explícito e verificação de cobertura/fonemas para evitar truncamento. O glossário só altera o roteiro falado. Revisar as pronúncias ao mudar a voz.

Após gerar, na raiz do repositório:

```powershell
python desenvolvimento/ferramentas/construir.py
python desenvolvimento/ferramentas/verificar.py
python desenvolvimento/ferramentas/servir_narracao.py
```

Abrir `http://127.0.0.1:8765/cursos/airflow-academy/aulas/aula01.html`. Esse servidor troca a URL do MP3 apenas na resposta de preview, suporta requisições parciais e não muda os arquivos públicos. Analytics permanece inativo em localhost.

## Hospedagem

O ZIP do site contém páginas e recursos estáticos. O ZIP de narração contém o MP3 no caminho `cursos/airflow-academy/assets/narracoes/`. Extrair ambos na raiz da hospedagem, preservando as pastas existentes de podcasts. A ordem entre os dois pacotes não importa; é preciso enviar ambos. O nome do áudio contém hash; não renomear. O servidor deve servir `audio/mpeg` e aceitar requisições `Range` para navegação pelo áudio.

Após o upload, testar reprodução, avanço, pausa/retomada após recarregar, velocidade e podcast. Validar também em um celular real; a simulação de tela móvel não substitui Safari/iOS ou Android físico. O áudio não fica no Git, seguindo o padrão adotado para os podcasts.

## Créditos e licenças

- Modelo e vozes: [hexgrad/Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), Apache 2.0. Voz `pf_dora`; alternativas de amostra `pm_alex` e `pm_santa`.
- Motor: [hexgrad/kokoro](https://github.com/hexgrad/kokoro), versão 0.9.4, Apache 2.0.
- Fonemização: eSpeak NG, via espeakng-loader 0.2.4 e phonemizer-fork 3.3.2, somente na ferramenta local. Consultar os avisos das dependências no ambiente instalado; não são distribuídas com o site.
- Codificação: FFmpeg/libmp3lame incluído no imageio-ffmpeg, usado somente localmente.

As licenças do modelo e o registro do ambiente ficam junto aos arquivos de geração locais. Não atribuir autoria humana à voz sintética. Não expandir o piloto sem nova solicitação.
