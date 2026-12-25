# Ambiente de estudos — Multicloud

## Estratégia

A formação é multicloud e contempla AWS, Microsoft Azure e Google Cloud Platform. Os fundamentos Databricks, Apache Spark, PySpark, SQL, Delta Lake, Lakeflow e Unity Catalog serão trabalhados como core comum. Os laboratórios de integração demonstrarão como conectar a plataforma aos serviços de cada provedor.

A Databricks Free Edition será utilizada nos exercícios compatíveis. Ela não substitui um workspace corporativo e pode não oferecer recursos de rede, identidade, compute, governança ou integração exigidos por determinados laboratórios.

## Ambientes por provedor

### AWS

Laboratórios específicos podem exigir conta AWS, permissões IAM, bucket S3 e recursos adicionais. Quando aplicável, a aula indicará região, políticas mínimas, configuração de rede e estimativa de custos.

### Microsoft Azure

Laboratórios específicos podem exigir assinatura Azure, Azure Databricks workspace, Microsoft Entra ID, permissões adequadas e conta de armazenamento com ADLS Gen2. Quando aplicável, a aula indicará região, identidade, rede e estimativa de custos.

### Google Cloud Platform

Laboratórios específicos podem exigir projeto GCP, workspace Databricks compatível, Google Cloud IAM, service accounts e bucket GCS. Quando aplicável, a aula indicará região, permissões, rede e estimativa de custos.

## Pré-requisitos técnicos

- Navegador atualizado.
- Conta GitHub.
- Conhecimentos básicos de lógica de programação.
- Noções iniciais de Python e SQL (serão revisadas quando necessário).
- Conta em um provedor cloud somente para os laboratórios que explicitamente a exigirem.
- Acesso a projeto, assinatura ou conta com faturamento habilitado apenas quando o exercício exigir serviços pagos.

Não é necessário manter contas pagas nos três provedores para acompanhar a trilha principal.

## Segurança

- Nunca colocar chaves JSON, tokens, senhas, client secrets ou outros secrets no repositório.
- Utilizar privilégio mínimo em IAM, Microsoft Entra ID e Google Cloud IAM.
- Preferir identidades gerenciadas, roles e credenciais temporárias suportadas pela plataforma.
- Não utilizar dados pessoais reais nos datasets de estudo.
- Não conceder permissões amplas apenas para fazer um laboratório funcionar.

## Controle de custos

Antes de cada laboratório com serviços pagos, a aula deverá informar os recursos necessários, possíveis fatores de cobrança e passos de limpeza. Ao terminar, remover compute, buckets temporários, tópicos, namespaces, grupos de recursos, datasets e demais recursos que não precisem permanecer.

## Compatibilidade

A disponibilidade de recursos varia conforme provedor, região, edição, versão, tipo de workspace e configuração de conta. Cada laboratório deverá declarar o ambiente em que foi validado e indicar alternativas quando o recurso não estiver disponível.
