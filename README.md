# Airflow 3.3.0 DataX 算子

所有同步作业由 Python 代码配置，AI 可以直接生成完整 DAG；用户无需维护 DataX Job JSON。
每种数据源的 Hook 放在单独文件中，Reader 和 Writer 可以自由组合。

Python 主包名为 `datax`，例如 `from datax.operators.datax import DataXOperator`。
pip 分发名为 `airflow-datax-operators`。

已经实现 43 种数据源 Hook 和一个通用插件 Hook，覆盖 69 个读写端。
对下载源码中的 68 个 `plugin_job_template.json` 建立逐项校对记录，另按官方文档接入 Elasticsearch Writer。
校对类型分为 JDBC 适配、专用插件适配、原生参数适配；后者保留复杂插件结构并检查基本必填项。
完整清单见 [插件校对记录](docs/plugin-reference.md)。

## 目录

```text
airflow-datax-operators/
├── src/datax/
│   ├── hooks/
│   │   ├── base.py                 # 配置协议、连接绑定、注册
│   │   ├── jdbc_base.py            # 共用 JDBC 规则
│   │   ├── mysql.py                # 一个数据源一个文件
│   │   ├── oracle.py
│   │   ├── hdfs.py
│   │   ├── oss.py
│   │   └── ...
│   ├── operators/datax.py
│   ├── job.py                     # 组装原生 DataX Job
│   └── runner.py                  # 启动 Java、日志、超时、取消
├── examples/                     # 全部配置写在 Python 中
├── docs/                         # 插件校对和 DAG 编写约定
├── pyproject.toml                # Python 包安装配置
└── README.md
```

## 安装和运行条件

目标为 Linux 上的 Airflow **3.3.0**，Python 最低 3.10。
发行包要求 `apache-airflow==3.3.0`；生产环境继续使用平台已有的 constraints 和依赖基线。

在仓库根目录，将本包安装到已有的 Airflow 3.3.0 环境：

```bash
python -m pip install --no-deps .
python -m pip check
```

也可先构建 wheel，再将 wheel 安装到 Airflow 各运行节点：

```bash
python -m pip wheel --no-deps . --wheel-dir dist
python -m pip install --no-deps ./dist/airflow_datax_operators-0.2.0-py3-none-any.whl
python -m pip check
```

本包依赖 Airflow 3.3.0；先使用平台的 constraints 建立 Airflow 环境，再安装本包。
本包需要同时出现在 DAG Processor 和实际执行任务的 Python 环境中。
也可将完整 `src/datax` 包放入既有平台的 `plugins/`，保持包内目录结构。

运行节点还需要：

- 编译后的 DataX 发行包，包括 `conf/core.json`、`lib/*.jar`、所用读写插件的 `plugin.json` 和 JAR。
- 明确指定并验证过的 Java 可执行文件、JVM 内存，以及插件所需 JDBC/系统依赖。
- 示例使用的 `datax_sync` Pool 和对应 Airflow Connection。
- HDFS 覆盖写入使用采用 [PR #1252](https://github.com/alibaba/DataX/pull/1252) 逻辑的 DataX 构建版本。

`datax_home` 指向可运行的 DataX 发行包目录；源码目录不能直接用于执行。
Python Hook 只读取 Airflow Connection 并生成配置，实际数据源访问由 DataX Java 插件完成。

## 平台统一运行路径

DAG 不需要重复填写 `datax_home` 和 `java_bin`。算子只在任务执行阶段读取 Airflow Variables：

| Airflow Variable | 作用 | 未设置时 |
|---|---|---|
| `datax_home` | DataX 发行包目录 | `/opt/datax` |
| `datax_java_bin` | Java 可执行文件 | `$JAVA_HOME/bin/java`；无 JAVA_HOME 时使用 PATH 中的 `java` |

这与 Jinja 中的 `{{ var.value.datax_home }}` / `{{ var.value.datax_java_bin }}` 使用同一套变量。
管理员配置一次即可，代码内部使用 `airflow.sdk.Variable.get()` 读取；显式传入算子参数时优先使用参数。
解析 DAG、序列化和 `validate_only=True` 不读取这些变量。

```bash
airflow variables set datax_home /opt/datax
airflow variables set datax_java_bin /opt/datax-jdk/bin/java
```

## 代码配置示例

以下放在 DAG 定义中；完整可导入的版本见 `examples/example_datax_single.py`：

```python
from datax.hooks.oracle import OracleDataXHook
from datax.hooks.mysql import MySQLDataXHook
from datax.operators.datax import DataXOperator

sync = DataXOperator(
    task_id="orders_oracle_to_mysql",
    reader=OracleDataXHook.reader(
        conn_id="source_oracle",
        jdbc_url="jdbc:oracle:thin:@//source-oracle:1521/business",
        table="ORDERS",
        where="BIZ_DATE = TO_DATE('{{ ds }}', 'YYYY-MM-DD')",
    ),
    writer=MySQLDataXHook.writer(
        conn_id="target_mysql",
        jdbc_url="jdbc:mysql://target-mysql:3306/warehouse",
        table="ods_orders",
        write_mode="update",
    ),
    setting={"speed": {"channel": 2}, "errorLimit": {"record": 0}},
    transformer=[],
    jvm_options=["-Xms512m", "-Xmx2g"],
    pool="datax_sync",
    retries=0,
)
```

表、字段顺序、过滤 SQL、JDBC URL、转换和资源参数均写在代码中。
账号密码保存在 Connection 的 `login` / `password` 中，代码只保存 `conn_id`。
`MySQL write_mode='update'` 需要目标表存在适当主键或唯一键；字段按顺序传递，类型转换要显式配置。

上例省略了 `columns`，使用全字段模式，假设源表与目标表的物理字段顺序一致。
需要筛选、改名或重排字段时，仍可显式传入 `columns=[...]`。

导入方式也支持 `from datax.hooks import MySQLDataXHook, HdfsDataXHook`。
每个数据源只提供源码中实际存在的读写方向，例如 Elasticsearch 和 OCS 只有 Writer。

## Hook 参数规则

常用 Python 参数映射到 DataX 原生字段：

| Python 参数 | 原生字段 |
|---|---|
| `columns` | `column` |
| `table` / `tables` | `connection[].table`，支持单表字符串或表名列表 |
| `jdbc_url` | Reader `connection[].jdbcUrl` 数组 / Writer 字符串 |
| `query_sql` | Reader `connection[].querySql` 数组 |
| `split_pk` / `fetch_size` | `splitPk` / `fetchSize` |
| `write_mode` / `batch_size` | `writeMode` / `batchSize` |
| `pre_sql` / `post_sql` | `preSql` / `postSql` |
| `default_fs` / `file_type` / `file_name` | `defaultFS` / `fileType` / `fileName` |
| `field_delimiter` | `fieldDelimiter` |

原生字段也可直接传入；同一个字段同时用别名和原生名、或与 `plugin_parameters` 重复定义时会报错。
`plugin_parameters={...}` 提供精确的原生参数字典，适合复杂插件。原生 `connection` 与顶层
`table` / `jdbc_url` / `query_sql` 快捷参数互斥。

JDBC `query_sql` 模式不同时配置会被忽略的 `columns`、`where` 或 `split_pk`。
MySQL Reader 拒绝 `fetchSize`；Oracle/PostgreSQL 等 Writer 拒绝不支持的 `writeMode`。
其他插件差异和已修正的模板错误见校对记录。

### 省略 columns 时读取全字段

已支持的关系型 table 模式默认生成 `column: ["*"]`。DataX Reader 在执行阶段生成 `SELECT *`，
通用关系型 Writer 通过 `select * from <table> where 1=2` 读取目标表元数据并展开列名。
元数据访问复用现有 DataX JDBC 插件，无需额外安装 Python 数据库驱动。
相关源码为 `plugin-rdbms-util` 的 Reader/Writer `OriginalConfPretreatmentUtil.java` 与 `DBUtil.java`。

- 自动全字段以各表的实际列顺序为准，不自动按名称重排源表和目标表；异序、异名或子集映射要显式配置。
- 多张表合并在一个 Job 时应具有兼容的字段结构；不同结构分别生成任务。
- `query_sql` 模式仍由 SELECT 列表决定读取字段，不额外注入 `columns`。
- Hologres JDBC Writer 和 TDengine Writer 在固定源码中未验证原生 `*` 支持，仍要求显式 `columns`。
- 文件、HDFS 等需要字段类型或位置的数据源继续按其原生格式配置列。

## Connection 与自定义字段绑定

显式代码参数优先；Connection 补充未提供的连接字段。JDBC 可以显式写 `jdbc_url`，
也可使用 Connection Extra 的 `jdbc_url`；MySQL、PostgreSQL、SQL Server 在信息齐全时支持从
`host` / `port` / `schema` 生成 URL。Oracle 需要显式 URL，或 Extra 中明确的 `service_name` / `sid`。

| 插件 | Connection 字段映射 |
|---|---|
| JDBC | `login → username`、`password → password` |
| MongoDB | `login → userName`、`password → userPassword`、`schema → dbName` |
| FTP/SFTP | `host`、`port`、`login → username`、`password`，协议来自显式参数或连接配置 |
| OSS/OTS | `login → accessId`、`password → accessKey`，端点可由 `extra.endpoint` 补充 |
| ODPS | 访问密钥同上，`schema → project`，服务地址见 Hook 的映射定义 |

需要不同 Connection 或嵌套字段时使用 JSON Pointer 绑定，绑定目标相对于插件 `parameter`：

```python
writer = HdfsDataXHook.writer(
    default_fs="hdfs://namenode:8020",
    path="/warehouse/example",
    file_name="part",
    file_type="orc",
    columns=[{"name": "id", "type": "bigint"}],
    write_mode="truncate",
    field_delimiter="\t",
    hadoop_config={},
    connection_bindings={
        "/hadoopConfig/fs.s3a.secret.key": {"conn_id": "storage_auth", "field": "password"},
    },
)
```

支持 `host`、`port`、`schema`、`login`、`password` 和 `extra.<key>` 引用；JSON Pointer 的
`~0` / `~1` 转义按标准处理。绑定与显式参数冲突时会报错。

## 参数渲染、增量与动态映射

普通任务的 Reader/Writer 配置、Setting、Transformer、Core、Common 和执行环境支持 Airflow 模板。
涉及整数或布尔模板值时，DAG 使用 `render_template_as_native_obj=True`。

动态映射字段不自动二次渲染 Jinja：在上游任务中根据 `data_interval_start/end` 生成最终业务窗口，
返回只含普通字典、列表和标量的配置，随后 `.expand_kwargs(build_jobs())`。
日期应来自稳定的业务窗口，重试不要重新读取当前时间。示例显式使用 Asia/Shanghai。

| 示例 | 功能 |
|---|---|
| `example_datax_single.py` | Oracle → MySQL，普通模板 |
| `example_datax_mapping.py` | 多表 MySQL → HDFS，固定增量窗口和动态映射，采用 PR #1252 覆盖逻辑 |
| `example_datax_smoke.py` | Stream → Stream，无外部数据源 |
| `preview_configuration.py` | 静态生成并脱敏展示原生 Job，不取凭据、不启动 Java |

## 执行和结果

`DataXOperator` 执行一个 Job。Hook 工厂在 DAG 解析时只生成配置字典；只有执行阶段才实例化 Hook
并读取凭据。任务数据不经过 XCom，XCom 只返回退出码、耗时和能解析的记录数等摘要；缺失指标为 `None`。

`DataXRunner` 用参数列表直接启动 Java Engine，在每次执行的独立目录生成 JSON 和控制台 Logback 配置。
目录权限 `0700`，配置权限 `0600`；日志先脱敏后交给 Airflow。正常结束、异常、超时和可处理的取消均清理配置。
宿主机掉电或进程被 `SIGKILL` 时无法执行清理，需要按运维保留策略回收残留工作目录。

配置或环境错误抛出 `AirflowFailException`；DataX 非零退出和进程超时抛出可按 Airflow 策略重试的异常。
取消时终止整个进程组，超出宽限时间后发送 `SIGKILL`。

- `execution_timeout`：Airflow 任务总时限。
- `timeout_seconds`：额外的 DataX 进程时限，空闲无日志时也会生效。
- `work_dir`：可选的已存在临时工作目录；默认使用系统临时目录。
- `validate_only=True`：仅静态配置校验，凭据用标记代替，不检查 Java、插件二进制、网络或实际数据。
- `pool` / `max_active_tis_per_dag`：控制同时运行的 Job；`setting.speed.channel` 控制作业内并发。

按字节或记录限速时，应同时提供有效的每通道限速，例如：

```python
setting = {"speed": {"byte": 2 * 1024 * 1024}}
core = {"transport": {"channel": {"speed": {"byte": 1024 * 1024}}}}
```

重试会重跑整个 Job，需要目标端具有明确的幂等写入策略；算子不提供跨数据源事务或断点续传。
业务行数核对、暂存表发布、分区切换和水位推进放到有明确依赖的下游任务。

## DataX 运行环境与源码参考

本目录可独立安装。DataX 发行包单独部署在任务运行节点，运行时不依赖其他开发目录。
算子使用 Python 3，直接通过参数列表启动 Java Engine，不调用 DataX 的 `datax.py` 启动器。

插件适配基于 [DataX 固定源码版本](https://github.com/alibaba/DataX/tree/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d)，
各插件的原生模板链接见 [插件校对记录](docs/plugin-reference.md)。

HDFS `truncate` 示例约定采用 [PR #1252](https://github.com/alibaba/DataX/pull/1252) 的执行顺序：
`prepare()` 保留旧文件，`post()` 删除旧文件后重命名新文件。该行为需要部署包含相应改动的 DataX 构建产物；
Python Hook 负责生成参数，不能修改已安装 Java 插件的行为。

首次部署可先运行 [Stream 示例](examples/example_datax_smoke.py)，检查 DataX 发行包、Java 和 Stream 插件，
再运行使用真实 Connection 的同步任务。插件参数校对不代表已完成每种数据源的端到端联调。
给 AI 生成和维护 DAG 的约定见 [开发说明](docs/ai-development.md)。

## 许可证

本项目采用 [Apache License 2.0](LICENSE) 许可证。

