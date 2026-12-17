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
