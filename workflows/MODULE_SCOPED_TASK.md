# 单模块锁定 + 独立分支最小工作流（15 行直接复制用）

1. **开独立分支**：`git checkout -b fix/<module>-<task>`（AI 改歪直接 `git reset --hard`，零污染主干）。
2. **只喂两样东西**：把自动生成的 `REPO_MAP.md` + **本次只允许改的那 1 个模块目录**交给 AI，严禁喂全仓源码。
3. **写死修改边界**：在任务指令末尾固定附这一句：
   > 本次只允许修改 `modules/<target>/` 和 `tests/`；跨模块调用只能通过 `<other>/api.py`，严禁 import 任何 `internal/`；单个函数不超过 60 行。
4. **交差双门禁**：AI 改完必须跑绿这两条命令才算完成：
   - `python guardrails/check_arch_boundaries.py modules`
   - `python -m unittest discover -s tests`
5. **会话即用即弃**：功能合并后立刻关窗口开新会话，不把旧报错和废弃思路带进下一个模块。
