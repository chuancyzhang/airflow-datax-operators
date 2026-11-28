"""Batch incremental MySQL -> HDFS. Requires the PR #1252 patched DataX build."""

from datetime import timedelta

import pendulum
from airflow.sdk import DAG, CronDataIntervalTimetable, get_current_context, task

from datax.hooks.hdfs import HdfsDataXHook
from datax.hooks.mysql import MySQLDataXHook
from datax.operators.datax import DataXOperator

TABLES = [
    {"source": "orders", "columns": ["id", "amount"], "types": ["bigint", "decimal"]},
    {"source": "customers", "columns": ["id", "name"], "types": ["bigint", "string"]},
]

with DAG(
    dag_id="example_datax_mysql_to_hdfs_mapping",
    start_date=pendulum.datetime(2026, 1, 1, tz="Asia/Shanghai"),
    schedule=CronDataIntervalTimetable("0 0 * * *", timezone="Asia/Shanghai"),
    catchup=False,
    max_active_runs=1,
    render_template_as_native_obj=True,
    tags=["example", "datax", "mapping"],
) as dag:

    @task
    def build_jobs() -> list[dict]:
        context = get_current_context()
        start = context["data_interval_start"].in_timezone("Asia/Shanghai")
        end = context["data_interval_end"].in_timezone("Asia/Shanghai")
        # Mapped fields are not automatically templated: resolve the interval here.
        where = (
            f"updated_at >= '{start.strftime('%Y-%m-%d %H:%M:%S')}' "
            f"AND updated_at < '{end.strftime('%Y-%m-%d %H:%M:%S')}'"
        )
        result = []
        for table in TABLES:
            result.append(
                {
                    "reader": MySQLDataXHook.reader(
                        conn_id="source_mysql",
                        jdbc_url="jdbc:mysql://source-mysql:3306/business",
                        table=table["source"],
                        columns=table["columns"],
                        where=where,
                        split_pk="id",
                    ),
                    "writer": HdfsDataXHook.writer(
                        default_fs="hdfs://namenode:8020",
                        path=f"/warehouse/ods/{table['source']}/dt={start.strftime('%Y-%m-%d')}",
                        file_name="datax_part",
                        file_type="orc",
                        field_delimiter="\t",
                        write_mode="truncate",  # Patched post(): delete old files, then rename new files.
                        columns=[
                            {"name": name, "type": data_type}
                            for name, data_type in zip(table["columns"], table["types"], strict=True)
                        ],
                    ),
                }
            )
        return result

    sync_tables = DataXOperator.partial(
        task_id="sync_tables",
        jvm_options=["-Xms512m", "-Xmx2g"],
        setting={"speed": {"channel": 2}, "errorLimit": {"record": 0}},
        pool="datax_sync",
        max_active_tis_per_dag=4,
        execution_timeout=timedelta(hours=2),
        retries=0,
    ).expand_kwargs(build_jobs())
