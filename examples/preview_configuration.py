"""Inspect native configuration without fetching Connections or launching DataX."""

from datax.config import ensure_json
from datax.hooks.mysql import MySQLDataXHook
from datax.hooks.oracle import OracleDataXHook
from datax.job import build_job
from datax.security import redact_configuration


def main() -> None:
    job = build_job(
        reader=OracleDataXHook.reader(
            conn_id="source_oracle",
            jdbc_url="jdbc:oracle:thin:@//host:1521/service",
            table="ORDERS",
            columns=["ID", "AMOUNT"],
        ),
        writer=MySQLDataXHook.writer(
            conn_id="target_mysql",
            jdbc_url="jdbc:mysql://host:3306/warehouse",
            table="ods_orders",
            columns=["id", "amount"],
            write_mode="update",
        ),
        resolve_connections=False,
    )
    print(ensure_json(redact_configuration(job)))


if __name__ == "__main__":
    main()
