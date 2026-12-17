# Liga do Kódigo Academy

Plataforma de cursos abertos de tecnologia, programação e engenharia de dados em português.
Um único repositório mantém a página principal e os cursos em pastas independentes.

## Cursos

| Curso | Situação |
| --- | --- |
| [Airflow Academy](cursos/airflow-academy/README.md) | Em desenvolvimento: 26 aulas detalhadas e 8 módulos planejados |
| [Python Academy](cursos/python-academy/README.md) | Planejado |
| [SQL Academy](cursos/sql-academy/README.md) | Planejado |
| [GCP Academy](cursos/gcp-academy/README.md) | Planejado |
| [Data Engineering Academy](cursos/data-engineering-academy/README.md) | Planejado |

## Estrutura

```text
ligadokodigo_academy/
├── index.html                    # Catálogo da plataforma
├── README.md
├── requirements.txt              # Dependências de geração
├── assets/                       # Identidade visual da plataforma
├── ferramentas/                  # Geração, validação e servidor local
├── cursos/
│   ├── airflow-academy/           # Fontes, ferramentas e verificações próprias
│   ├── python-academy/
│   ├── sql-academy/
│   ├── gcp-academy/
│   └── data-engineering-academy/
└── .github/workflows/deploy.yml
```

O Airflow preserva sua estrutura interna (`curso`, `portal`, `ferramentas`, `verificacoes` e `planejamento`).
As 26 aulas e os 172 blocos de código foram mantidos, assim como o HTML v27 original.
O curso funciona de forma independente e também é incorporado ao site da plataforma.

## Rodar localmente

Requisitos: Python 3.10 ou superior e Node.js para as verificações. A configuração de CI usa Python 3.12 e Node.js 22.

Na raiz deste repositório:

```sh
python -m pip install -r requirements.txt
python ferramentas/construir.py
python ferramentas/verificar.py
python ferramentas/servir.py
```

Abra **http://127.0.0.1:8766/**. Para outra porta, use `python ferramentas/servir.py --porta 8000`.
Os comandos funcionam em PowerShell e em terminais Linux/macOS.

O site completo é montado em `_site/`, uma pasta gerada e ignorada pelo Git:

```text
_site/
├── index.html
├── assets/
└── cursos/
    └── airflow-academy/
        ├── index.html
        ├── aulas/
        ├── modulos/
        ├── assets/
        └── downloads/airflow-academy-completo.html
```

Abra a plataforma a partir de `_site` ou do servidor local, para que os caminhos correspondam aos do site publicado.
O gerador substitui apenas sua pasta `_site` identificada pelo marcador de geração. Edite as fontes, nunca `_site`.
O artefato de publicação contém somente o site; fontes, verificações e o snapshot histórico ficam no repositório.

## Publicação no GitHub Pages

Cada push e pull request para `main` gera e verifica o site, sem publicá-lo automaticamente.
O workflow usa os mecanismos oficiais de [workflows personalizados do GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

Para publicar quando desejar:

1. Em **Settings → Pages**, selecione **GitHub Actions** como origem.
2. Em **Actions → Validar e publicar Academy → Run workflow**, selecione `main` e marque `publicar`.
3. Aguarde os jobs de geração, verificação e publicação concluírem.

A URL esperada depois da publicação é `https://raphavini.github.io/ligadokodigo_academy/`.
O curso ficará em `https://raphavini.github.io/ligadokodigo_academy/cursos/airflow-academy/`.
O workflow publica `_site/`, sem o nome `dist` na URL do curso.

## Manter os cursos independentes

- A plataforma usa apenas `assets/` para sua página inicial; cada curso mantém seus próprios estilos e scripts.
- O gerador do Airflow recebe o destino da publicação e um link de retorno para a Academy.
- A leitura não exige backend, conta, npm ou pacotes Python instalados no computador do aluno.
- Ao adicionar um curso, inclua seu gerador na montagem da plataforma e atualize o catálogo e as verificações.
- Os quatro diretórios planejados contêm apenas documentação; o catálogo não apresenta acesso a cursos inexistentes.

## Progresso, conteúdo e licença

O progresso do Airflow é salvo no navegador. Exporte o JSON antes de mudar do portal local para o site publicado.
A edição completa em HTML continua disponível na página de downloads do curso.
Os laboratórios não foram executados em Airflow ou GCP nesta integração.
A licença dos materiais e do código ainda deve ser definida pelo responsável antes de autorizar redistribuição sob uma licença específica.
