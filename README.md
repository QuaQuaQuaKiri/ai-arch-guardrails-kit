# ai-arch-guardrails-kit

> B 站《AI写大项目就失忆乱改？3道架构硬墙，万行代码也不崩》配套 100% 开源可复现工具包（零第三方依赖，clone 10 秒跑通）。

## 10 秒复现现场

```bash
# 1. 扫描翻车多模块目录（物理拦下跨模块私自 import internal + 反向循环依赖 + 巨型 God 函数）
python guardrails/check_arch_boundaries.py modules_before_chaos

# 2. 扫描治理后的 4 模块目录（0 越界 PASSED）
python guardrails/check_arch_boundaries.py modules

# 3. 1 秒生成精简 REPO_MAP.md（只暴露 api.py 门面签名与依赖图，砍掉 75%+ 上下文废话）
python guardrails/gen_repo_map.py modules

# 4. 运行 6 条跨模块黑盒契约测试
python -m unittest discover -s tests -v

# 5. 一键挂载本地 pre-commit 硬门禁（0 Token 消耗）
git config core.hooksPath .githooks
```

## 包含资产
1. `guardrails/check_arch_boundaries.py`：零依赖 Python AST 跨模块依赖边界 + 函数/扇出双粒度门禁（支持任意模块目录，在 `arch_rules.json` 声明单向依赖即可）。
2. `guardrails/gen_repo_map.py`：自动扫描各模块 `api.py` 生成极简 `REPO_MAP.md`，专治大项目上下文塞爆、AI 失忆。
3. `guardrails/ast-grep-rules/`：**5 语言全覆盖**（Python / TypeScript / Go / Java / **Rust**）跨模块越界与防吞错规则。
4. `workflows/MODULE_SCOPED_TASK.md`：15 行单模块锁定 + 独立分支隔离工作流模板。
