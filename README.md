# Liga do Kódigo Academy

Plataforma de cursos de tecnologia em português. **O site pronto está neste repositório, página por página.**
Ao clonar, você recebe os arquivos HTML, CSS e JavaScript. Não é necessário gerar ou compilar o site.

## Abrir o site

1. Clone este repositório.
2. Abra o arquivo `index.html` da raiz no navegador.
3. Escolha o curso no catálogo e navegue pelas aulas.

Os cursos estão dentro de `cursos/`, com uma página independente por aula e por seção do menu.

## Cursos

| Curso | Situação |
| --- | --- |
| [Airflow Academy](cursos/airflow-academy/index.html) | 51 aulas disponíveis em 8 módulos |
| Python Academy | Planejado, ainda sem aulas |
| SQL Academy | Planejado, ainda sem aulas |
| GCP Academy | Planejado, ainda sem aulas |
| Data Engineering Academy | Planejado, ainda sem aulas |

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

Para usar GitHub Pages, é possível selecionar a branch `main` e a pasta `/ (root)` em **Settings → Pages**.
Também existe um workflow opcional: selecione **GitHub Actions** como origem e execute **Validar e publicar Academy**
com a opção `publicar`. O workflow verifica e publica as páginas existentes.

## Progresso

As marcações ficam no navegador. Para compartilhar o progresso entre páginas de forma consistente,
use o site hospedado ou um servidor local. Ao abrir arquivos diretamente, o armazenamento depende do navegador.
Exporte seu progresso antes de trocar de navegador, dispositivo ou endereço.

## Manutenção

Quem deseja apenas estudar ou hospedar pode usar diretamente as páginas prontas.
As fontes e as ferramentas opcionais para atualizar o conteúdo estão em [desenvolvimento/](desenvolvimento/README.md).

Os testes puros e as verificações estáticas estão registrados no [relatório da edição](desenvolvimento/airflow-academy/planejamento/validacao-edicao-completa.md). Integrações Airflow/Composer/GCP precisam ser executadas no ambiente de laboratório indicado. A licença ainda será definida pelo responsável.
