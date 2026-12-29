# 知识拓宽导师 · Knowledge Broadening v2.2

这是一个可移植、面向成年学习者的 Agent Skill。它帮助用户打破信息茧房：先做分层可评分的知识覆盖、推理和信心校准诊断，再定制 12 周课程，每天一个真实问题、一个有意义的图示和少量互动题，定期复盘并调整知识覆盖范围。

## 安装和使用（跨平台）

下载 [v2.2 ZIP](knowledge-broadening-skill-v2.2.zip) 后解压。遵循 [Agent Skills 开放规范](https://agentskills.io/specification)，只需一份完整的 `knowledge-broadening/` 文件夹，包含 SKILL.md、references、assets、scripts；`agents/openai.yaml` 是可忽略的可选 Codex 界面元数据。不要只复制入口文件，不用安装付费 API、数据库、MCP 或后台脚本。不把个人档案放进技能目录。

### 主流 Agent 的安装路径和调用方式

下列均指将完整 `knowledge-broadening/` 文件夹复制到表中目录，最终路径为 `<目录>/knowledge-broadening/SKILL.md`。项目目录相对于当前项目根目录，`~` 为用户主目录（Windows 对应 `$HOME`）。任选一种有效位置即可，避免同名副本互相覆盖。依据官方文档核对，2026-12-28；不是各产品的实机全流程测试。

| 产品 | 项目级 | 用户级（本机） | 调用 / 检查 |
|---|---|---|---|
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/` | `~/.agents/skills/` | `$knowledge-broadening` 或 `/skills` 选择 |
| [Google Antigravity](https://antigravity.google/docs/skills/) | `.agents/skills/` | `~/.agents/skills/` 或 `~/.gemini/config/skills/` | `/knowledge-broadening`；检查 Customizations |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `~/.claude/skills/` | `/knowledge-broadening` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.agents/skills/` 或 `.gemini/skills/` | `~/.agents/skills/` 或 `~/.gemini/skills/` | `/skills list` 检查，再自然语言请求使用；确认激活提示 |
| [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) | `.agents/skills/`、`.github/skills/` 或 `.claude/skills/` | `~/.agents/skills/` 或 `~/.copilot/skills/` | 请求使用 knowledge-broadening；本机编辑器 Agent / CLI 与云端权限不同 |
| [OpenCode](https://opencode.ai/docs/skills) | `.opencode/skills/` 或 `.agents/skills/` | `~/.config/opencode/skills/` 或 `~/.agents/skills/` | 自然语言请求使用 skill |
| [Cursor（2.4+）](https://cursor.com/changelog/2-4) | [SDK 官方项目路径 `.cursor/skills/`](https://prod.cursor.com/blog/typescript-sdk) | 此处不假定全局路径 | 用斜杠菜单选择或明确请求；新版本若迁移为其他产品，按该版本文档查看发现规则 |

对 Codex、Antigravity、Gemini CLI、Copilot 和 OpenCode，可优先共用本机的 `~/.agents/skills/`。Claude Code 使用其官方目录，Cursor 使用已核对的项目目录；不假定所有宿主都扫描同一个位置。云端、远程和移动会话未必读取本机目录，需按各宿主的远程技能上传或项目管理方式操作。Claude Cowork/claude.ai 技能按其自定义技能管理界面启用（若可用），不是保证读取 Claude Code 的本地目录。ChatGPT 的独立技能、插件与项目能力取决于产品和计划，不把 ZIP 称作已发布插件。未支持原生技能但能读附件的 Agent，可在会话中附上所需文件，要求先读取 SKILL.md 与对应 references/assets，手动调用流程；缺少原始题库则只做非正式练习，不宣称标准分。

### 可选手动复制命令（不覆盖已存在版本）

在解压目录中执行。根据上表选择目标目录；以下以跨工具用户目录为例。先确认源码可信，查看技能和脚本。若已安装，先在自己的文件管理器中备份并移动旧版本，再重新执行，不会自动删除旧内容。

**Windows PowerShell**

```powershell
$root = Join-Path $HOME '.agents/skills'
$dest = Join-Path $root 'knowledge-broadening'
if (-not (Test-Path -LiteralPath './knowledge-broadening/SKILL.md' -PathType Leaf)) { throw 'Run from extracted ZIP folder' }
if (Test-Path -LiteralPath $dest) { throw 'Existing skill; back it up and move it first' }
New-Item -ItemType Directory -Path $root -Force | Out-Null
Copy-Item -LiteralPath './knowledge-broadening' -Destination $dest -Recurse -ErrorAction Stop
```

**macOS / Linux (POSIX shell)**

```sh
root="$HOME/.agents/skills"
dest="$root/knowledge-broadening"
if [ ! -f ./knowledge-broadening/SKILL.md ]; then
  echo "Run from extracted ZIP folder" >&2
elif [ -e "$dest" ] || [ -L "$dest" ]; then
  echo "Existing skill; back it up and move it first" >&2
else
  mkdir -p "$root" && cp -R ./knowledge-broadening "$dest"
fi
```

项目级安装时，把 root 改为该产品的项目 skills 目录；比如 Claude Code 项目使用 `.claude/skills`。安装后重新启动会话或用宿主提供的重新发现功能，并从技能选择器或自然语言调用检查，不保证所有版本会即时刷新。

### 第一次学习

明确调用，或在任何能读取 skill 的 Agent 中自然语言输入：
```text
使用 knowledge-broadening，帮我拓宽知识面。先用开放题分阶段诊断，再按结果规划课程。
```

后续：“使用 knowledge-broadening，今日一课”、“每周复盘”、“导出进度”、“根据我附上的 checkpoint 继续”。用户也可以按需切换语言。个人进度用独立 JSON 文件或可复制文本在不同宿主之间迁移；只在用户明确要求时持久化，不分享给外部服务。

### v2.2 移植改进

- 单一开放标准目录，不依赖 Codex 专有工具；保留可选界面元数据。
- [能力适配与降级](knowledge-broadening/references/portability.md)：无图用示意图/表格，无表单用文本，无 Python 用人工核算公式，无持久化用可携带 JSON，无定时功能则按需调用；无资源时不冒充标准诊断。
- v2.1 核心和扩展题库、评分程序及 schema 2 逐字节不变，已锁定的原始得分不会因为切换 AI 产品而自动改变。
- 验证范围：标准 frontmatter、相对引用、ZIP 内容、历史题库与评分一致性、离线标准库计算和手工公式对照；各宿主原生发现、实际推送及交互组件仍需使用者在实际安装环境确认。普通 Markdown 能完成主要学习流程。

## v2.1 更新
- 核心 9 个领域、27 道计分锚题、36 道核心题（含9道进阶）与 v2.0 完全一致。
- 新增四个**可选独立计分模块**：经济学、人文/经济地理与空间推理、数量统计与证据素养、数字技术与信息素养。每个3道 L1/L2/L3 题、9个评分证据，共12题/36个新评分点；按需要选择，不并入核心总分。
- 公平诊断：不会专业名词不等于不懂机制；术语和机制分别看证据，内容提示后不补原分；允许一次完全中性的补充澄清并单独记录。法律与制度问题先澄清语境、角色；进阶题接受合理但不完美的方法及其局限。
- 旧 v2 档案兼容，原有分数不重算。

## 有图、有题、有记录，但不绑定产品

- **主动诊断**：9领域×L1概念记忆、L2运行机制、L3应用迁移=27道开放基线题，每题3个冻结证据点、0–3分；可选9道L4证据和边界题另计。分阶段评估，不在同一题段内暴露答案；明确“不知道”记0、未答/时间跳过不记0。提示和选择识别单独记录。
- **探索优先**：至少 60% 新课程用于陌生或待评估知识领域，避免个性化把自身锁在熟悉圈子。
- **课程图文并茂**：地图、流程、时间线或数据图有意义才使用；无图形工具时提供可读的文字示意。
- **互动问答**：宿主真正支持可回传文字时用开放表单；按钮用于提示、跳过或后续选择题。不支持交互时直接回复文本，不影响诊断。
- **学习档案**：通过空白 JSON 模板记录分层原始证据、覆盖率、课程和待复习概念；需要用户选择保存方式。导出的个人档案不要随公开技能包一起分享。
- **日程**：技能本身不会自动推送。宿主若支持定时任务且用户授权，可以设置每日通知；否则手动调用即可。

## 诊断分数怎么看？

单领域 L1/L2/L3 分别占25%/35%/40%；9个完整领域等权。基线未完成时只报告已观察证据和数学可能区间，不把缺失计0，也不给总分。L4单独呈现。配套 Python 标准库评分汇总脚本，依据已评定的3项证据点计算，不自动判断自然语言，不生成IQ或人群百分位。

此包没有外部 API、登录信息、个人学习记录或后台程序。安装后首次运行仍需要与学习者互动。通用技能目录可直接分享给朋友，跨宿主功能和持久化能力随产品环境变化。
