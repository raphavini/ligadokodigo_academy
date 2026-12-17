# Airflow Academy

Curso em português, organizado em páginas independentes e gerado de fontes Markdown.
Este diretório é independente e também é integrado à plataforma Liga do Kódigo Academy.
Para estudar pela plataforma completa, siga o [README principal](../../README.md).
Esta edição contém **51 aulas em 8 módulos**, com páginas independentes, exemplos para download, exercícios, gabaritos e projeto integrador. As 26 aulas do v27 original foram preservadas.
O arquivo `airflow_academy_modulo6_aula31_v27.html` continua intacto.

## Abrir para estudar

O site pode ser gerado em `dist/index.html`. A pasta `dist` é local e não é versionada.
Para que o navegador compartilhe o progresso de forma consistente entre todas as páginas, prefira o servidor local:

```powershell
cd desenvolvimento/airflow-academy
python ferramentas/construir.py
python ferramentas/servir.py
```

Abra **http://127.0.0.1:8765/**. Use sempre o mesmo endereço e porta para manter o mesmo armazenamento.
Encerre com `Ctrl+C`. O servidor usa apenas a interface local e serve somente a pasta `dist`.
Se a porta estiver ocupada, use `python ferramentas/servir.py --porta 8766`.

Na página **Downloads**, baixe ou abra [a edição completa em HTML](dist/downloads/airflow-academy-completo.html).
Esse arquivo incorpora estilos e scripts e permite ler todo o curso sem conexão; referências externas precisam de internet.

## Organização

- `curso/curso.json`: catálogo de módulos, aulas, tópicos e referências de progresso.
- `curso/modulos/modulo-XX/aulaXX.md`: uma fonte por aula.
- `curso/paginas/`: fontes das seções originais do menu.
- `portal/templates/`: estrutura compartilhada das páginas.
- `portal/assets/`: estilos e comportamento compartilhados.
- `ferramentas/`: migração inicial, geração e servidor local.
- `verificacoes/`: preservação de conteúdo, links, quizzes e compatibilidade de progresso.
- `planejamento/`: inventário e continuidade do plano.
- `dist/`: site pronto para uso e publicação; não editar manualmente.

As fontes `.md` das aulas mantêm os blocos HTML originais, um recurso válido do Markdown. Isso evita perda de tabelas,
códigos, diagramas, quizzes e gabaritos na migração. É possível adicionar Markdown comum fora dos blocos HTML.
Uma futura conversão editorial para Markdown puro deverá ser revisada separadamente.

## Editar e gerar novamente

Requer Python 3.10 ou superior. A geração foi executada com Python 3.12 e Markdown 3.10.2.

```powershell
python -m pip install -r requirements-portal.txt
python ferramentas/construir.py
```

Edite a fonte da aula, execute a geração e recarregue o navegador. Site e edição única são gerados juntos.
Novas aulas devem ser cadastradas em `curso/curso.json`, com ID único, módulo, fonte e URL.
Mantenha os IDs de tópicos e aulas ao reorganizar a ordem. A geração não usa a rede nem executa os exemplos do curso.
O script `migrar.py` é apenas para a importação inicial: ele recusa sobrescrever as fontes já extraídas.

## Verificar

Requer também Node.js, sem pacotes npm adicionais:

```powershell
python verificacoes/verificar_site.py
node --test verificacoes/progresso.test.cjs
```

A verificação compara o texto e os 172 blocos `pre` das 26 aulas com o v27, tanto no site quanto na edição única.
Também verifica arquivos e âncoras locais, IDs, alvos dos quizzes e sintaxe JavaScript.
Depois de uma revisão editorial intencional das aulas, os testes de preservação deverão ser atualizados para essa nova base.

## Progresso e compatibilidade

O progresso é local, sem conta ou backend. Use **Seu progresso** para exportar/importar um backup JSON.
Backups do v27 (`schemaVersion: 1`) são aceitos e convertidos para IDs estáveis. Exportações desta edição usam `schemaVersion: 2`.
Se o armazenamento antigo estiver disponível no mesmo endereço, ele é migrado automaticamente.
Trocar de navegador, domínio, porta ou abrir via `file://` pode exigir exportação/importação.
Conclusão de aula e marcação de tópico são autoavaliações, não comprovação de execução.

Links antigos no formato `index.html#aula20` são encaminhados para a página da aula.
A edição única mantém as âncoras históricas para as aulas e planos existentes.

## Publicar quando desejar

Publique **o conteúdo inteiro de `dist/`**, mantendo os subdiretórios. O site usa caminhos relativos e não exige backend.
Isso permite hospedagem estática, inclusive em um subdiretório do GitHub Pages. Nenhuma publicação foi feita nesta entrega.
A escolha da licença permanece pendente; o texto original sobre licenciamento foi preservado.

## Limites desta entrega

As aulas 15–19 e 32–33 e os módulos 4, 7 e 8 foram completados. A numeração 4.1–4.6 preserva os identificadores históricos.
A carga estimada atual é 95h40–100h50, incluindo 20h de projeto. O cronograma sugerido é de 16 semanas; as durações ainda precisam de medição com alunos.
Não houve execução de Airflow, Docker, Kubernetes ou GCP. Os próximos trabalhos estão em [planejamento/proximas-etapas.md](planejamento/proximas-etapas.md).
