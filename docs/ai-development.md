# AI 生成和维护 DataX DAG 的约定

用户只需描述源、目标、业务窗口、字段映射和写入规则；AI 生成完整 Python DAG。
业务参数放在 Python 中，凭据通过 Airflow Connection ID 引用。
统一运行路径由平台的 `datax_home` 和 `datax_java_bin` Airflow Variables 提供，DAG 默认省略这两个参数。

1. 使用 `datax.hooks.<数据源>` 中的 Hook，将 Reader 和 Writer 组合传给 `DataXOperator`。
2. 每种数据源一个文件，共用规则放到基础类；新增数据源时补充 Python 配置示例、导出项和校对说明。
3. 先查 [插件校对记录](plugin-reference.md)，沿对应链接查阅固定版本的 DataX 插件文档、原生 JSON 和 Java 参数校验。
   模板存在拼写、层级、类型和过时字段问题；以实际插件读取的配置为准并记录差异。
4. 使用 Hook 的快捷参数；复杂原生结构放到 `plugin_parameters`，凭据放到 `connection_bindings`。
   不引入用户维护的 Job JSON、YAML 或额外业务配置文件。
5. 关系型 table 模式可省略 `columns`，复用 DataX 的全字段模式。字段按物理顺序对应；
   源目标顺序不同、字段改名或筛选时显式配置 `columns`，明确日期、精度和空值规则。
6. JDBC `query_sql` 和 table/column/where 模式二选一；不同数据库的 SQL 方言分别处理。
7. 动态映射的配置由上游任务使用运行上下文计算最终业务窗口，不在映射值中残留 Jinja 表达式。
8. 并发 Job 数与 DataX channel 分别配置；给出 JVM 内存、任务时限、Pool 和重跑策略。
9. HDFS `truncate` 示例使用 [PR #1252](https://github.com/alibaba/DataX/pull/1252) 的逻辑：
   `post` 删除旧文件，再 rename。部署的 DataX 包需要包含相应 Java 改动。
10. DAG 解析阶段保持无外部访问；凭据解析和子进程操作留到执行阶段。只向 XCom 返回小型摘要。

新增 Hook 的最小形态：

```python
from datax.hooks.base import BaseDataXHook, register_hook


@register_hook
class ExampleDataXHook(BaseDataXHook):
    hook_name = "example"
    reader_plugin = "examplereader"  # 按 plugin.json.name 的精确大小写
    writer_plugin = "examplewriter"
    connection_fields = {"username": "login", "password": "password"}

    @classmethod
    def validate(cls, role, parameters):
        # 按具体 Reader/Writer 文档实现校验。
        pass
```

已有 JDBC 结构的插件可以继承 `JdbcDataXHook`；复杂原生配置可以继承 `NativeDataXHook`。
自定义注册模块需要在 DAG 解析和任务执行环境都可导入，并加入本包 `hooks/__init__.py` 导出。
尚无专用 Hook 时，可使用 `PluginDataXHook.reader/writer(plugin=..., plugin_parameters=...)`；
该入口只检查公共配置，不替代插件自己的校验。
