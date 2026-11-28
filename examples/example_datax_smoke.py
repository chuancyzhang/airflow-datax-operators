"""A source-free DataX smoke DAG: 100 records per channel, two channels."""

from datetime import timedelta

import pendulum
from airflow.sdk import DAG

from datax.hooks.stream import StreamDataXHook
from datax.operators.datax import DataXOperator

with DAG(
    dag_id="example_datax_stream_smoke",
    start_date=pendulum.datetime(2026, 1, 1, tz="Asia/Shanghai"),
    schedule=None,
    catchup=False,
    tags=["example", "datax", "smoke"],
) as dag:
    smoke = DataXOperator(
        task_id="stream_to_stream",
        reader=StreamDataXHook.reader(
            columns=[{"type": "long", "value": 1}, {"type": "string", "value": "datax-smoke"}],
            slice_record_count=100,
        ),
        writer=StreamDataXHook.writer(print_records=False),
        setting={"speed": {"channel": 2}, "errorLimit": {"record": 0}},
        jvm_options=["-Xms256m", "-Xmx512m"],
        execution_timeout=timedelta(minutes=5),
        retries=0,
    )
