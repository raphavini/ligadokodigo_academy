# Ambiente de estudos

## Estratégia

A formação utiliza a Databricks Free Edition nos exercícios compatíveis. Laboratórios que exigirem integrações externas ou recursos corporativos serão identificados separadamente e poderão requerer workspace Databricks no GCP e projeto Google Cloud com faturamento habilitado.

## Pré-requisitos técnicos

- Navegador atualizado.
- Conta GitHub.
- Conhecimentos básicos de lógica de programação.
- Noções iniciais de Python e SQL (serão revisadas quando necessário).
- Conta Google para os laboratórios de GCP.
- Acesso a um projeto GCP apenas nos laboratórios que explicitamente o exigirem.

## Segurança

- Nunca colocar chaves JSON, tokens, senhas ou secrets no repositório.
- Utilizar IAM com privilégio mínimo.
- Preferir credenciais temporárias e mecanismos de identidade suportados pelo ambiente.
- Não utilizar dados pessoais reais nos datasets de estudo.

## Controle de custos

Antes de cada laboratório com serviços pagos, a aula deverá informar os recursos necessários, possíveis fatores de cobrança e passos de limpeza. Ao terminar, remover compute, buckets temporários, tópicos, datasets e demais recursos que não precisem permanecer.

## Compatibilidade

A Free Edition não equivale a um workspace corporativo. Recursos de rede, integração, governança, compute e conectividade podem variar. Cada laboratório deverá indicar explicitamente o ambiente em que foi validado.
