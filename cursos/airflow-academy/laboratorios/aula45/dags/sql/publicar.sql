CREATE TABLE IF NOT EXISTS `{{ params.project }}.{{ params.dataset }}.orders_silver`
(order_id STRING, amount NUMERIC, updated_at TIMESTAMP, status STRING, published_at TIMESTAMP);
CREATE TABLE IF NOT EXISTS `{{ params.project }}.{{ params.dataset }}.orders_gold`
(order_id STRING, amount NUMERIC, updated_at TIMESTAMP, status STRING, published_at TIMESTAMP);

ASSERT (SELECT COUNT(*) > 0 FROM `{{ ti.xcom_pull(task_ids='preparar_silver', key='staging') }}`)
AS 'Lote vazio';
ASSERT (SELECT COUNT(*) = COUNT(DISTINCT order_id)
 FROM `{{ ti.xcom_pull(task_ids='preparar_silver', key='staging') }}`)
AS 'Chaves duplicadas';
ASSERT (SELECT COUNTIF(SAFE_CAST(amount AS NUMERIC) IS NULL OR SAFE_CAST(amount AS NUMERIC) < 0)
 FROM `{{ ti.xcom_pull(task_ids='preparar_silver', key='staging') }}`) = 0
AS 'Valores invalidos';
ASSERT (SELECT COUNT(*)
 FROM `{{ ti.xcom_pull(task_ids='preparar_silver', key='staging') }}` S
 JOIN `{{ params.project }}.{{ params.dataset }}.orders_silver` T USING (order_id)
 WHERE S.updated_at = T.updated_at
   AND (CAST(S.amount AS NUMERIC) IS DISTINCT FROM T.amount OR S.status IS DISTINCT FROM T.status)) = 0
AS 'Atualizacao conflitante com a Silver';

BEGIN TRANSACTION;
MERGE `{{ params.project }}.{{ params.dataset }}.orders_silver` T
USING (SELECT order_id, CAST(amount AS NUMERIC) amount, updated_at, status
 FROM `{{ ti.xcom_pull(task_ids='preparar_silver', key='staging') }}`) S
ON T.order_id = S.order_id
WHEN MATCHED AND S.updated_at > T.updated_at THEN
 UPDATE SET amount=S.amount, updated_at=S.updated_at, status=S.status, published_at=CURRENT_TIMESTAMP()
WHEN NOT MATCHED THEN
 INSERT (order_id,amount,updated_at,status,published_at)
 VALUES (S.order_id,S.amount,S.updated_at,S.status,CURRENT_TIMESTAMP());

MERGE `{{ params.project }}.{{ params.dataset }}.orders_gold` T
USING `{{ params.project }}.{{ params.dataset }}.orders_silver` S
ON T.order_id = S.order_id
WHEN MATCHED AND S.updated_at > T.updated_at THEN
 UPDATE SET amount=S.amount, updated_at=S.updated_at, status=S.status, published_at=S.published_at
WHEN NOT MATCHED THEN
 INSERT (order_id,amount,updated_at,status,published_at)
 VALUES (S.order_id,S.amount,S.updated_at,S.status,S.published_at);
COMMIT TRANSACTION;

CREATE OR REPLACE VIEW `{{ params.project }}.{{ params.dataset }}.sales_daily` AS
SELECT DATE(updated_at) AS data_atualizacao, COUNT(*) AS pedidos,
       SUM(IF(status='paid',amount,0)) AS valor_pago
FROM `{{ params.project }}.{{ params.dataset }}.orders_gold`
GROUP BY data_atualizacao;
