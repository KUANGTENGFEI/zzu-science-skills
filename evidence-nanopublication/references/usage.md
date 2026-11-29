# 输出带原句验证的断言

Python 3.8+，仅标准库。先根据实际材料建 source.json，其内容是以实际可回查的页或表格位置为键、以可用原文为值的对象。不适合复制原句的材料按任务约定保留定位和转述，省略脚本不支持的形式。

claims.json 为数组。每条指定 id、text、subject、relation、object、scope、confidence_basis，以及 evidence 数组。每条 evidence 含 locator、quote、source，source 是来源标识或完整出处说明。脚本用原句包含检查，将空白折叠以兼容 PDF 换行，原始内容与断言证据仍由人工或 Agent 复验。

执行 python scripts/export_nanopubs.py sources.json claims.json claims.trig。每条断言有 head、assertion、provenance、publicationInfo 四个命名图。使用本地临时 URN 标识，可保存作用范围与置信理由。主体、关系与客体原文字段放在可读标签中。正式任务指定具体本体或 RDF 谓词时，由原资料与本体核对后按指定词表编码，避免将自然语言标签当作规范资源标识。

虚构示例：source.json 的 “第4页表1低负载行” 原文为 “在低负载组，边缘处理平均减少延迟 12 ms。”。唯一 claim 为同一有条件的延迟主张，证据录入这一句与行位置。高负载推断缺少材料，保留待核。

结构参考 [Nanopublication Guidelines](https://nanopub.net/docs/guidelines/) 和 [W3C TriG](https://www.w3.org/TR/trig/)。
