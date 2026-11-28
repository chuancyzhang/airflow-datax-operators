"""Oracle -> MySQL. All non-secret job settings live in this Python file."""

from datetime import timedelta

import pendulum
from airflow.sdk import DAG

from datax.hooks.mysql import MySQLDataXHook
from datax.hooks.oracle import OracleDataXHook
from datax.operators.datax import DataXOperator

with DAG(
    dag_id="example_datax_oracle_to_mysql",
    start_date=pendulum.datetime(2026, 1, 1, tz="Asia/Shanghai"),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    render_template_as_native_obj=True,
    tags=["example", "datax"],
) as dag:
    sync_orders = DataXOperator(
        task_id="sync_orders",
        reader=OracleDataXHook.reader(
            conn_id="source_oracle",
            jdbc_url="jdbc:oracle:thin:@//source-oracle:1521/business",
            table="ORDERS",
            # Omitted columns select every source column in database order.
            where="BIZ_DATE = TO_DATE('{{ ds }}', 'YYYY-MM-DD')",
            fetch_size=1000,
        ),
        writer=MySQLDataXHook.writer(
            conn_id="target_mysql",
            jdbc_url="jdbc:mysql://target-mysql:3306/warehouse?useUnicode=true&characterEncoding=utf8",
            table="ods_orders",
            # This all-column example assumes the same column order at the target.
            write_mode="update",  # Requires the intended primary/unique key on the target table.
            batch_size=1000,
        ),
        setting={"speed": {"channel": 2}, "errorLimit": {"record": 0}},
        common={"column": {"timeZone": "GMT+8"}},
        transformer=[],
        jvm_options=["-Xms512m", "-Xmx2g"],
        pool="datax_sync",
        execution_timeout=timedelta(hours=1),
        retries=0,
    )
