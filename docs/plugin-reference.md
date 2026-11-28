# DataX 原生 JSON 逐项校对记录

源码版本：`5993b26cda90f3e6a4a2fd2e42843efeb770ab3d`；模板 68 个，已注册读写端 69 个。

校对覆盖插件标识、JSON 层级、参数名称、凭据映射和已知的模板错误。
`native-parameters` Hook 保留插件原生结构并检查基本必填字段；复杂条件和运行时行为由插件校验。
该记录反映参数和源码校对范围，不代表已对每种外部数据源完成端到端联调。

| 插件 | Hook | 校验类型 | 校对结果 |
|---|---|---|---|
| [adbmysqlwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/adbmysqlwriter/src/main/resources/plugin_job_template.json) | `AdbMySQLDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [adbpgwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/adbpgwriter/src/main/resources/plugin_job_template.json) | `AdbPostgresDataXHook` | native-parameters | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [adswriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/adswriter/src/main/resources/plugin_job_template.json) | `AdsDataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [cassandrareader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/cassandrareader/src/main/resources/plugin_job_template.json) | `CassandraDataXHook` | native-parameters | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [cassandrawriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/cassandrawriter/src/main/resources/plugin_job_template.json) | `CassandraDataXHook` | native-parameters | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [clickhousereader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/clickhousereader/src/main/resources/plugin_job_template.json) | `ClickHouseDataXHook` | jdbc-adapter | 模板 jdbcUrl 为字符串；按 CommonRdbmsReader 规范输出数组。 |
| [clickhousewriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/clickhousewriter/src/main/resources/plugin_job_template.json) | `ClickHouseDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [databendwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/databendwriter/src/main/resources/plugin_job_template.json) | `DatabendDataXHook` | jdbc-adapter | 模板 table 为字符串；按 CommonRdbmsWriter 规范输出数组。 |
| [dorisreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/dorisreader/src/main/resources/plugin_job_template.json) | `DorisDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [doriswriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/doriswriter/src/main/resources/plugin_job_template.json) | `DorisDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [drdsreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/drdsreader/src/main/resources/plugin_job_template.json) | `DrdsDataXHook` | jdbc-adapter | 模板为平铺结构；Java CommonRdbmsReader 使用 connection[].jdbcUrl/table。 |
| [drdswriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/drdswriter/src/main/resources/plugin_job_template.json) | `DrdsDataXHook` | jdbc-adapter | 模板为平铺结构；Java 使用 connection[]，仅支持 replace / insert ignore。 |
| [ftpreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/ftpreader/src/main/resources/plugin_job_template.json) | `FtpDataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [ftpwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/ftpwriter/src/main/resources/plugin_job_template.json) | `FtpDataXHook` | plugin-adapter | 模板 parameter 内重复 name/parameter；Hook 输出单层 parameter。 |
| [gaussdbreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/gaussdbreader/src/main/resources/plugin_job_template.json) | `GaussDBDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [gaussdbwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/gaussdbwriter/src/main/resources/plugin_job_template.json) | `GaussDBDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [gdbreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/gdbreader/src/main/resources/plugin_job_template.json) | `GdbDataXHook` | native-parameters | 模板是完整 Job；Hook 只生成其中的 Reader 配置。 |
| [gdbwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/gdbwriter/src/main/resources/plugin_job_template.json) | `GdbDataXHook` | native-parameters | 模板是完整 Job；Hook 只生成其中的 Writer 配置。 |
| [hbase094xreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/hbase094xreader/src/main/resources/plugin_job_template.json) | `HBase094DataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [hbase094xwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/hbase094xwriter/src/main/resources/plugin_job_template.json) | `HBase094DataXHook` | plugin-adapter | 按 Java validateMode 校验 normal；源码虽然声明 MultiVersion 枚举，但实际校验不支持。 |
| [hbase11xreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/hbase11xreader/src/main/resources/plugin_job_template.json) | `HBase11DataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [hbase11xsqlreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/hbase11xsqlreader/src/main/resources/plugin_job_template.json) | `HBase11SqlDataXHook` | native-parameters | 模板 name 拼错；使用 plugin.json 的 hbase11xsqlreader。 |
| [hbase11xwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/hbase11xwriter/src/main/resources/plugin_job_template.json) | `HBase11DataXHook` | plugin-adapter | 按 Java validateMode 校验 normal；源码虽然声明 MultiVersion 枚举，但实际校验不支持。 |
| [hbase20xsqlreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/hbase20xsqlreader/src/main/resources/plugin_job_template.json) | `HBase20SqlDataXHook` | native-parameters | 模板 queryserverAddress/splitPoint 拼写不一致；使用 queryServerAddress/splitPoints。 |
| [hbase20xsqlwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/hbase20xsqlwriter/src/main/resources/plugin_job_template.json) | `HBase20SqlDataXHook` | native-parameters | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [hdfsreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/hdfsreader/src/main/resources/plugin_job_template.json) | `HdfsDataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [hdfswriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/hdfswriter/src/main/resources/plugin_job_template.json) | `HdfsDataXHook` | plugin-adapter | 覆盖写入要求部署采用 PR #1252 逻辑的 DataX 包：prepare 不删除旧文件，post 删除后再 rename。 |
| [hologresjdbcwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/hologresjdbcwriter/src/main/resources/plugin_job_template.json) | `HologresDataXHook` | jdbc-adapter | 模板平铺 url/database 已过时；BaseWriter 使用 connection[].jdbcUrl/table 和 column。 |
| [kingbaseesreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/kingbaseesreader/src/main/resources/plugin_job_template.json) | `KingbaseESDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [kingbaseeswriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/kingbaseeswriter/src/main/resources/plugin_job_template.json) | `KingbaseESDataXHook` | jdbc-adapter | 模板重复 preSql 键；输出配置只有一个键。 |
| [kuduwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/kuduwriter/src/main/resources/plugin_job_template.json) | `KuduDataXHook` | native-parameters | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [loghubreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/loghubreader/src/main/resources/plugin_job_template.json) | `LogHubDataXHook` | native-parameters | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [loghubwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/loghubwriter/src/main/resources/plugin_job_template.json) | `LogHubDataXHook` | native-parameters | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [milvuswriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/milvuswriter/src/main/resources/plugin_job_template.json) | `MilvusDataXHook` | native-parameters | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [mongodbreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/mongodbreader/src/main/resources/plugin_job_template.json) | `MongoDBDataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [mongodbwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/mongodbwriter/src/main/resources/plugin_job_template.json) | `MongoDBDataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [mysqlreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/mysqlreader/src/main/resources/plugin_job_template.json) | `MySQLDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [mysqlwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/mysqlwriter/src/main/resources/plugin_job_template.json) | `MySQLDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [neo4jWriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/neo4jwriter/src/main/resources/plugin_job_template.json) | `Neo4jDataXHook` | native-parameters | 模板含 // 注释且仅包含参数；按 plugin.json 使用大小写敏感的 neo4jWriter，生成 name/parameter 外层。 |
| [obhbasereader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/obhbasereader/src/main/resources/plugin_job_template.json) | `ObHBaseDataXHook` | native-parameters | 模板为旧 HBase 参数；按 Java 和文档使用 OceanBase connection[]，保留原生参数。 |
| [ocswriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/ocswriter/src/main/resources/plugin_job_template.json) | `OcsDataXHook` | plugin-adapter | 模板 userName 与 Key.java 不一致；使用 username。 |
| [odpsreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/odpsreader/src/main/resources/plugin_job_template.json) | `OdpsDataXHook` | plugin-adapter | 模板缺少文档列出的 tunnelServer；Hook 支持并校验显式配置。 |
| [odpswriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/odpswriter/src/main/resources/plugin_job_template.json) | `OdpsDataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [opentsdbreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/opentsdbreader/src/main/resources/plugin_job_template.json) | `OpenTSDBDataXHook` | native-parameters | 模板 startTime/endTime 与 Key.java 不同；使用 beginDateTime/endDateTime。 |
| [oraclereader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/oraclereader/src/main/resources/plugin_job_template.json) | `OracleDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [oraclewriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/oraclewriter/src/main/resources/plugin_job_template.json) | `OracleDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [oscarwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/oscarwriter/src/main/resources/plugin_job_template.json) | `OscarDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [ossreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/ossreader/src/main/resources/plugin_job_template.json) | `OssDataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [osswriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/osswriter/src/main/resources/plugin_job_template.json) | `OssDataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [otsreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/otsreader/src/main/resources/plugin_job_template.json) | `OtsDataXHook` | plugin-adapter | 模板缺少必需的 table；Hook 明确要求。 |
| [otswriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/otswriter/src/main/resources/plugin_job_template.json) | `OtsDataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [postgresqlreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/postgresqlreader/src/main/resources/plugin_job_template.json) | `PostgresDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [postgresqlwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/postgresqlwriter/src/main/resources/plugin_job_template.json) | `PostgresDataXHook` | jdbc-adapter | 模板重复 preSql 键；输出配置只有一个键。 |
| [rdbmsreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/rdbmsreader/src/main/resources/plugin_job_template.json) | `RdbmsDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [rdbmswriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/rdbmswriter/src/main/resources/plugin_job_template.json) | `RdbmsDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [selectdbwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/selectdbwriter/src/main/resources/plugin_job_template.json) | `SelectDBDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [sqlserverreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/sqlserverreader/src/main/resources/plugin_job_template.json) | `SQLServerDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [sqlserverwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/sqlserverwriter/src/main/resources/plugin_job_template.json) | `SQLServerDataXHook` | jdbc-adapter | 模板重复 preSql 键；输出配置只有一个键。 |
| [starrockswriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/starrockswriter/src/main/resources/plugin_job_template.json) | `StarRocksDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [streamreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/streamreader/src/main/resources/plugin_job_template.json) | `StreamDataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [streamwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/streamwriter/src/main/resources/plugin_job_template.json) | `StreamDataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [sybasereader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/sybasereader/src/main/resources/plugin_job_template.json) | `SybaseDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [tdenginereader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/tdenginereader/src/main/resources/plugin_job_template.json) | `TDengineDataXHook` | jdbc-adapter | 模板 user 与 Java Key.USERNAME 不同；使用 username。 |
| [tdenginewriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/tdenginewriter/src/main/resources/plugin_job_template.json) | `TDengineDataXHook` | jdbc-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [tsdbreader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/tsdbreader/src/main/resources/plugin_job_template.json) | `TSDBDataXHook` | native-parameters | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [tsdbwriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/tsdbwriter/src/main/resources/plugin_job_template.json) | `TSDBDataXHook` | native-parameters | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [txtfilereader](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/txtfilereader/src/main/resources/plugin_job_template.json) | `TxtFileDataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |
| [txtfilewriter](https://github.com/alibaba/DataX/blob/5993b26cda90f3e6a4a2fd2e42843efeb770ab3d/txtfilewriter/src/main/resources/plugin_job_template.json) | `TxtFileDataXHook` | plugin-adapter | 按原生字段保留参数；空模板值不作为有效默认值。 |

Elasticsearch Writer 没有同路径的配置模板，通过官方文档接入。
OCS Reader 在该源码版本中不存在；介绍页无可用文档的达梦/OceanBase 类型可按实际插件使用 RDBMS 或通用插件 Hook。

升级 DataX 时，按新版本的模板、文档和 Java 参数定义重新逐项校对，并更新本记录。
HDFS 覆盖逻辑的部署要求见 [README](../README.md#datax-运行环境与源码参考)。
