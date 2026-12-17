ASSERT (SELECT COUNT(*) = COUNT(DISTINCT order_id)
 FROM `{{ params.project }}.{{ params.dataset }}.orders_gold`)
AS 'Gold duplicada';
ASSERT (SELECT COUNTIF(order_id IS NULL OR amount IS NULL OR amount < 0 OR updated_at IS NULL)
 FROM `{{ params.project }}.{{ params.dataset }}.orders_gold`) = 0
AS 'Contrato Gold invalido';
ASSERT (SELECT COUNT(*)
 FROM `{{ ti.xcom_pull(task_ids='preparar_silver', key='staging') }}` S
 LEFT JOIN `{{ params.project }}.{{ params.dataset }}.orders_gold` G USING (order_id)
 WHERE G.order_id IS NULL OR G.updated_at < S.updated_at) = 0
AS 'Lote nao reconciliado na Gold';
SELECT COUNT(*) AS pedidos, SUM(amount) AS valor_total,
       MAX(updated_at) AS ultima_atualizacao_origem,
       MAX(published_at) AS ultima_publicacao
FROM `{{ params.project }}.{{ params.dataset }}.orders_gold`;
