# MalodyV Skin Engineering

给 Codex 等编码助手使用的 MalodyV 皮肤开发技能。它可以从皮肤元数据指定的 Lua 入口追踪依赖，检查 Composer 配置，排查判定、动画和暂停恢复问题。仓库还提供五个可独立运行的只读工具。

[安装](#安装) · [调用示例](#调用示例) · [资料来源](#资料来源与适用范围) · [只读工具](#只读工具) · [回归测试](#回归测试) · [参考文档](#参考文档导航) · [GPL-3.0-only](#许可)

## 安装

将仓库安装到编码助手的技能目录。无需复制到 MalodyV 的皮肤目录。以下命令使用 [Codex 用户级技能目录](https://developers.openai.com/codex/skills/)，文件夹名与 [SKILL.md](SKILL.md) 中的技能名称一致。

**Windows · PowerShell**

```powershell
$skill = Join-Path $HOME ".agents/skills/malodyv-skin-engineering"
git clone https://github.com/Cjxlzjr/MalodyV_Skin_Engineering.git $skill
```

**macOS、Linux 或 WSL**

```bash
skill="$HOME/.agents/skills/malodyv-skin-engineering"
git clone https://github.com/Cjxlzjr/MalodyV_Skin_Engineering.git "$skill"
```

仅供某个项目使用时，可安装到项目根目录下的 `.agents/skills/malodyv-skin-engineering/`。已有安装请在原目录执行 `git pull --ff-only`，避免重复安装。阅读技能文档无需 Python 或 Lua。

## 调用示例

```text
使用 $malodyv-skin-engineering 排查 Windows 4K 皮肤启动后黑屏的问题。
从 info.asm 和加载器确认实际入口，区分源码、备份和游戏正在加载的副本。
只分析，列出最先失败的环节、依据和下一步验证方法。
```

```text
使用 $malodyv-skin-engineering 修复暂停后报告漏记时间回退的问题。
保留原始 hit 和长条判定阶段，用连续小幅回退、恢复和 Retry 做回归测试。
只修改源码，不部署到游戏目录。
```

尽量提供目标版本、平台、模式、键位数、皮肤工程和复现步骤。涉及部署时请明确目标目录。技能会区分源码修改和部署，并说明哪些行为还需要在游戏中确认。

## 主要能力

| 方向 | 适用任务 |
| --- | --- |
| Lua 脚本与回调 | 追踪 `Init`、`Update`、`OnHit`、`OnInput`、`OnRetry` 等入口、事件和状态生命周期 |
| Free Mode | 分析 `CanPlay`、`OnProcessNote`、`OnDrawNote`、`OnNoteMove`、虚拟 Note、自定义轨迹与判定 |
| Composer / `info.asm` | 核对皮肤元数据、元件配置、布局、Scenes、Triggers、动画及 Lua 与静态属性的所有权 |
| 游玩数据与时序 | 分析判定事件、长条 Note、分数/准确率、音频与游戏时钟、暂停及重试后的状态恢复 |
| 开发与迁移 | 新皮肤结构规划、历史 UIS 皮肤迁移、现有模块复用与兼容性审查 |
| 性能与 Native | 排查高频回调、Composer 属性写入、缓存、Lua/native 接口与固定负载下的性能问题 |
| 验证与部署 | 设计最小化探针、回归样例、实机验收步骤、备份和回滚方案 |

## 资料来源与适用范围

**当前实现以[社区 Wiki v3](https://malody.top/wiki?page=skin-lua-mav) 为基准。** 据本项目维护者说明，这份手册依据源码整理。与历史官方文档冲突时，默认采用社区手册的行为。若目标版本的源码或实机结果显示不同，则以该版本为准。官方文档用于补缺和核对公开接口。资料来源和验证状态分别记录。

| 来源 | 使用方法 |
| --- | --- |
| [Mugzone 官方文档](https://github.com/Mugzone/Documents/tree/63cf43dbd25ce8ea05e2e9df8a7b0128a70f51e0/Creator/Skin) | [版本核对记录](references/version-ledger.md#official-document-check)列出官方文档明确给出的接口，包括回放信息、Free Mode 网络请求和结算回调。 |
| [玩家社区 Wiki v3](https://malody.top/wiki?page=skin-lua-mav) | 2026 年 12 月 28 日核对。[实现基准](references/community-api-supplement.md)覆盖常规游玩、自由模式和 Composer。 |
| 目标工程和实机记录 | 记录版本、平台、模式和回调。源码能说明调用方式，实际效果需要在相应宿主中观察。 |

以 Free Mode 为例，未分组的 Note 根节点默认以屏幕左下角为原点。比较有效轨道输入时使用 `note.x + 1 == ev:HitX()`，4K 首末轨分别对应 0 → 1 和 3 → 4。历史官方文档则描述为屏幕中心和从 1 起算。移植已有皮肤时检查原有转换，避免重复偏移。

- [编辑器视觉皮肤](references/editor-visual-skin.md)整理了 `.elua` 入口、拖轴回调、按拍分母着色和长条部件。此环境与谱面编辑器插件分开处理。
- [xLua 运行时检查](references/xlua-runtime-contracts.md)说明如何核对轨道索引、集合长度和复用对象。`FindNoteByTimeV2` 按社区手册的复用数组规则处理，兼容旧版时检查接口可用性。

## 只读工具

在仓库根目录运行以下命令，使用 Python 3.11 或更高版本。Lua 静态检查、入口追踪和 Python 测试依赖 `luaparser`，其余三个工具只需标准库。建议在虚拟环境中安装依赖。

```bash
python -m pip install luaparser==4.0.1
python -B scripts/check_lua.py evals/skin/main.lua
python -B scripts/inspect_skin.py evals/skin main.lua
```

最后一条命令会从示例入口找到 `report/clock.lua`。检查真实皮肤时，把 `evals/skin` 换成皮肤根目录，把 `main.lua` 换成已确认的相对入口路径。

| 工具与参数 | 如何解读结果 |
| --- | --- |
| [check_lua.py](scripts/check_lua.py) `FILE ...` | 检查 UTF-8、BOM、语法和同名函数声明。解析成功仍需确认游戏支持相应语法。 |
| [inspect_skin.py](scripts/inspect_skin.py) `ROOT ENTRY.lua` | 列出字面量 `require` 的候选文件。遇到动态名称、自定义加载器或多个候选时需进一步核对。 |
| [inspect_asm.py](scripts/inspect_asm.py) `info.asm` | 读取原始 protobuf 字段、模块类型和重复的 Desc。重复描述不能单独证明运行时 ID 冲突。 |
| [compare_events.py](scripts/compare_events.py) `expected.json actual.json` | 按顺序比较两个 JSON 对象数组，返回首个差异的零基索引。先统一时间单位，保留重复事件、Note 身份和阶段。 |
| [verify_deployment.py](scripts/verify_deployment.py) `SOURCE DEST FILE ...` | 对比两个目录下指定相对路径的 SHA-256。两侧都缺失也会报错。此工具不会复制文件。 |

两个 Lua 工具均接受 `--mode basic`、`--mode free` 或 `--mode editor`。默认只对 `.elua` 推断编辑器环境。以皮肤包根目录为起点，可执行 `python -B scripts/inspect_skin.py ./skin editor/main.elua`。输出中的 `scope_warnings` 提醒你核对跨环境调用，不影响退出码，也无法识别所有别名和动态调用。

工具输出 JSON。退出码非零时检查差异、输入和依赖。退出码为零时仍应查看诊断字段。详见[工具说明](references/tools.md)。

## 回归测试

**Python 工具测试** · 在仓库根目录运行 11 项测试，覆盖动态依赖、循环引用、损坏的 ASM、事件顺序和部署文件缺失等情况。

```bash
python -B evals/test_tools.py -v
```

**Lua 修复练习** · [示例皮肤](evals/skin/) 故意保留了累计回退漏计缺陷。请复制示例目录，在副本中使用 Lua 5.3 运行以下测试，将路径替换为本机的绝对路径。

```bash
lua "/path/to/malodyv-skin-engineering/evals/clock_test.lua"
```

原始样例应在 `time=900 expected=1 observed=0` 处失败。修复后再次运行，应看到 `clock checks passed`。样例使用 100 ms 阈值和模拟时钟，具体皮肤的阈值与回调行为仍需单独确认。

**社区示例测试** · 从仓库根目录执行 `lua evals/wiki_examples.lua`，用 Lua 5.3 模拟编辑器着色及 V2 空结果、满载和复用数组。这只检查示例代码，不代表游戏已支持这些接口。

**技能行为评测** · [test-prompts.json](test-prompts.json) 提供 22 组场景。只将 `prompt` 交给待测助手，再用 `expected` 核对结果。更多验证方法见[验证指南](references/validation.md)。

## 参考文档导航

所有专题资料位于 [`references/`](references/)；以下按任务分类，避免一次性阅读全部文件。

| 主题 | 对应文档 |
| --- | --- |
| Lua API 与版本差异 | [`official-basic.md`](references/official-basic.md)、[`official-free-mode.md`](references/official-free-mode.md)、[`version-ledger.md`](references/version-ledger.md) |
| Free Mode 与游玩规则 | [`free-mode-runtime.md`](references/free-mode-runtime.md)、[`player-gameplay-rules.md`](references/player-gameplay-rules.md)、[`gameplay-clock-anomalies.md`](references/gameplay-clock-anomalies.md) |
| Composer 与 ASM | [`composer-components.md`](references/composer-components.md)、[`asm-creation.md`](references/asm-creation.md)、[`ui-data-animation.md`](references/ui-data-animation.md)、[`textapi.md`](references/textapi.md) |
| 运行与安全 | [`runtime-deployment.md`](references/runtime-deployment.md)、[`implementation-safety.md`](references/implementation-safety.md)、[`validation.md`](references/validation.md) |
| 优化与可复用实现 | [`performance-engineering.md`](references/performance-engineering.md)、[`native-architecture.md`](references/native-architecture.md)、[`reusable-modules.md`](references/reusable-modules.md) |
| 旧版迁移 | [`legacy-uis-migration.md`](references/legacy-uis-migration.md)、[`legacy-beattube-case-study.md`](references/legacy-beattube-case-study.md) |
| 案例与来源追踪 | [`basic-mode-case-study.md`](references/basic-mode-case-study.md)、[`reference-module-provenance.md`](references/reference-module-provenance.md)、[`chart-identity.md`](references/chart-identity.md) |
| 特定工程约定 | [`project-conventions.md`](references/project-conventions.md)（仅适用于文档所述的历史 Analyzer / MinaCalc 工程） |

其中 `official-basic.md` 与 `official-free-mode.md` 保存的是**历史官方文档摘录**；`version-ledger.md` 汇总已记录的版本变化及特定宿主探针。使用这些资料时，应以任务涉及的目标版本和实机证据确认兼容性。

## 使用边界

- **宿主差异：** API 是否存在、回调触发时机、`require` 支持、Note/轨道索引、毫秒与秒的转换，都应基于目标环境确认。
- **Composer 所有权：** 静态 ASM 动画与 Lua 写入不应在未定义优先级的情况下同时控制同一属性。
- **事件与时钟：** 判定、Hold、回放、暂停、Retry 和时间回退需要保留事件身份与完整状态重置策略。
- **性能结论：** 本地模拟的调用次数下降不应直接写成实机 FPS 提升。
- **Native 依赖：** 只有在确有需求并验证加载方式、ABI 和结果一致性后，才引入原生计算边界。
- **安全修改：** 保留不相关文件和已有工作；部署前确认目标副本、备份范围与恢复步骤。

## 维护与贡献

建议在新增或修订规则时同步检查：

1. `SKILL.md` 中的适用范围、任务路由及相对链接；
2. 对应 `references/` 文档的资料来源、版本、模式和证据级别；
3. `test-prompts.json` 中是否需要补充正例、反例或回归场景；
4. `agents/openai.yaml` 中的显示信息与技能调用名称是否一致。

对于尚未在目标宿主验证的接口，不应根据单个历史案例直接给出跨版本保证。

## 许可

Copyright (C) 2026 Cjxlzjr

本仓库的原创代码、技能指令和文档采用 **GNU 通用公共许可证第 3 版（仅限第 3 版，`GPL-3.0-only`）**。你可以依照该许可证使用、修改和再分发这些内容。本项目不提供任何担保。完整条款见 [LICENSE](LICENSE)。

本许可不涵盖第三方材料，包括 [MalodyV 基础脚本文档摘录](references/official-basic.md) 和 [Free Mode 文档摘录](references/official-free-mode.md) 中的原文及示例。相关权利归各自权利人所有，使用和再分发时请核对原始授权。
