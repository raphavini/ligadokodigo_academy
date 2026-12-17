# GA4 do Liga do Kódigo Academy

## Configuração entregue

- ID de medição: `G-J98Q2GDFSX` (mesma propriedade e fluxo do site principal).
- Domínio permitido: `academy.ligadokodigo.com.br`, com HTTPS.
- Cobertura: página inicial da plataforma e 67 páginas on-line do Airflow.
- Exclusões: HTTP, localhost, arquivos locais, GitHub Pages com outro domínio e outras cópias. O HTML único para download não inclui o loader, mesmo quando servido pelo domínio de produção.
- Medição: `config` padrão, com `send_page_view: true`, sem envio manual de `page_view` e sem eventos personalizados de aprendizagem. Outros eventos automáticos dependem das configurações existentes do fluxo GA4.

O loader é idempotente: se carregado novamente no mesmo documento, não cria outro script externo nem repete a configuração. Não foram alteradas configurações da propriedade no Google Analytics.

A fonte compartilhada fica em `assets/analytics.js` dentro deste diretório de desenvolvimento. O gerador copia o arquivo para `assets/analytics.js` da plataforma e para os assets do curso. O template de páginas inclui o loader somente na edição on-line. As cópias finais estão versionadas; a hospedagem não precisa executar ferramentas de geração.

## Verificação automatizada

```sh
python desenvolvimento/ferramentas/verificar.py
```

A suíte inclui 13 testes específicos da integração: origem de produção, ID, uma configuração automática, ausência de evento manual, idempotência, preservação de fila existente, exclusão das outras origens, inclusão nas páginas e exclusão do livro. Os testes executam o loader em contextos JavaScript isolados, sem carregar a biblioteca Google nem enviar visitas artificiais.

Isso verifica a configuração e a fila de comandos; o recebimento de `page_view` pelo Google ainda exige a validação em produção abaixo. As verificações anteriores de conteúdo, links, downloads e progresso permanecem ativas.

## Validação após publicar

Estado desta entrega: código e testes locais concluídos; confirmação de recebimento no GA4 pendente do upload na hospedagem.

1. Envie o conteúdo do ZIP à hospedagem, preservando diretórios e incluindo os dois arquivos `analytics.js`. Se houver cache/CDN, invalide as páginas e scripts alterados.
2. Abra `https://academy.ligadokodigo.com.br/` no navegador. No DevTools, aba Network, filtre `gtag` e confirme uma solicitação a `gtag/js?id=G-J98Q2GDFSX`.
3. Filtre `collect` e confira o ID `tid=G-J98Q2GDFSX`, o evento `en=page_view` e o endereço do Academy em `dl`. Os parâmetros podem estar na URL ou no corpo da requisição. Conte eventos, não apenas requisições, pois o transporte pode agrupá-los.
4. Em um carregamento normal, confirme um único `page_view`. Depois abra uma aula: espere um novo `page_view` para essa página. Bloqueadores e filtros internos podem impedir a coleta ou sua aparição no relatório; considere-os ao diagnosticar.
5. Na propriedade existente, abra **Relatórios → Tempo real**. Confira a página/título acessado e, quando disponível na análise, o host `academy.ligadokodigo.com.br`. Para os relatórios separados do site principal, utilize a dimensão **Nome do host**.
6. Abra o HTML único, uma cópia local e uma página em outro domínio. Confirme a ausência de solicitações Analytics iniciadas por esta integração.
7. Registre data, URL, evento e resultado observado. Somente após o evento aparecer no GA4, marque a ativação em produção como confirmada.

Documentação: [medição padrão de visualizações de página](https://developers.google.com/analytics/devguides/collection/ga4/views?hl=pt-br).
