# Publicação da Academy na HostGator

O workflow `Validar e publicar Academy` valida o site e publica o artefato dessa
mesma execução via SSH quando a branch `main` é atualizada. Um merge de PR para
`main` dispara esse evento; pushes diretos para `main` também publicam.
Em PRs, somente as validações são executadas e nenhum secret SSH é usado.
Uma falha nas validações impede a publicação.

## Configuração inicial

Em **Settings → Secrets and variables → Actions → New repository secret** do
repositório `raphavini/ligadokodigo_academy`, cadastre:

| Secret | Valor |
| --- | --- |
| `DEPLOY_PATH` | `/home2/raph7664/academy.ligadokodigo.com.br` — pasta confirmada no cPanel. |
| `SSH_HOST` | Servidor SSH da HostGator, como no Caminho de Santos quando a conta é a mesma. |
| `SSH_PORT` | Porta SSH da conta. A porta `2083` do cPanel não é a porta SSH. |
| `SSH_USER` | Usuário SSH/cPanel com acesso à pasta da Academy. |
| `SSH_PRIVATE_KEY` | Chave privada autorizada no cPanel para esse usuário. Preserve as quebras de linha. |
| `SSH_PASSPHRASE` | Senha da chave, se ela for protegida; caso contrário, deixe sem cadastrar. |
| `SSH_KNOWN_HOSTS` | Opcional: entrada de `known_hosts` conferida para o servidor e a porta SSH. Sem ela, usa `ssh-keyscan`, como no Caminho de Santos. |

Os secrets de um repositório pessoal não são compartilhados automaticamente com
outro. O GitHub não permite recuperar seus valores já cadastrados: reutilize os
valores originais que você possui, ou autorize uma chave dedicada à Academy.
Não cole chaves ou senhas em issues, PRs, arquivos do repositório ou conversas.
`APP_PRIVATE_PATH` e `DB_PASSWORD` do Caminho de Santos não são necessários para
este site estático.

## Conteúdo e preservação

`preparar_publicacao.py` reúne `index.html`, `.nojekyll`, `assets/` e `cursos/`
em `_publicacao/`. O job de publicação baixa esse artefato validado e executa
`publicar_hostgator.sh`. O script recusa destinos fora de uma subpasta do usuário
em `/home/` ou `/homeN/` e recusa arquivos extras na raiz do artefato.

O envio sobrescreve os arquivos presentes no artefato, sem excluir arquivos
remotos. Assim, MP3/M4A enviados separadamente, `.htaccess` e `.well-known`
permanecem na hospedagem. Arquivos removidos do Git continuam no servidor até
serem removidos manualmente. A extração atualiza os arquivos durante a cópia;
esta configuração não implementa troca atômica de versões ou rollback automático.

## Primeira publicação e acompanhamento

Depois de configurar os secrets e integrar o workflow à `main`, abra
**Actions → Validar e publicar Academy → Run workflow**, escolha `main` e
marque `publicar_hostgator`. Deixe `publicar` desmarcado: essa opção é exclusiva
do GitHub Pages, que permanece disponível como alternativa manual.

Em seguida, confira o job **Publicar na HostGator** e acesse
<https://academy.ligadokodigo.com.br/>. Os próximos merges para `main` publicarão
automaticamente depois de todas as verificações passarem.

Se faltar um secret, o job informa apenas o nome que falta. Erros de autenticação
indicam que é necessário conferir usuário, chave autorizada e senha da chave.
Erros de permissão na extração indicam falta de acesso à pasta de destino.
Para republicar uma revisão anterior, reverta o PR e deixe o workflow validar
e enviar novamente os arquivos. Exclusões continuam sendo manuais.
