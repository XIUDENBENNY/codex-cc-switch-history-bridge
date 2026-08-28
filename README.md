# Codex CC Switch History Bridge

Windows 下用于连接 CC Switch 与 Codex Desktop 本地会话索引的桥接工具。

它解决的主要问题是：切换模型供应商后，Codex 本地任务仍保留在磁盘上，但由于 `model_provider` 标签不一致，任务可能不再出现在项目或最近列表中。

> 当前版本：`1.6.0-preview.1`  
> 状态：实验性公开预览版，仅支持 Windows。

## 功能

- 监控当前供应商变化，并在状态稳定后执行同步。
- 将显式第三方 provider 规范为稳定的 `custom` 别名。
- 同步本地 JSONL 会话首条 `session_meta` 记录。
- 同步 `state_5.sqlite` 与 `sqlite/codex-dev.db` 中的供应商索引。
- 仅处理本地 `local` 会话，排除 subagent、guardian 和远端 `chatgpt:*` 目录。
- 修改前创建备份，不删除聊天正文。
- 支持官方 Codex 启动恢复，也保留 Codex++ 兼容模式。

## 原理

Codex 的聊天正文和侧栏索引分开保存。供应商切换后，如果配置文件、JSONL 首行和 SQLite 索引中的 provider 标签不一致，任务列表可能会过滤掉旧任务。

桥接器的工作流程是：

```text
读取当前 provider
  → 等待 provider 稳定
  → 规范第三方 provider 别名
  → 检查 JSONL 与 SQLite 索引差异
  → 创建备份并同步元数据
  → 等待或补拉起 Codex
```

桥接器不会上传聊天内容，也不会修改后续聊天消息；它只针对本地 Codex 数据目录执行元数据同步。

## 安装

要求：

- Windows 10/11
- Python 3.10 或更高版本
- 已安装 Codex Desktop
- 使用 CC Switch 时，建议关闭其他会重复同步 Codex 会话的 watcher

将本仓库放在任意本地目录，然后在仓库目录打开 PowerShell：

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\provider_catalog_sync_control.ps1 -Action SwitchSyncEnable
```

控制脚本会在当前用户的启动文件夹创建隐藏启动快捷方式。它通过 `%USERPROFILE%\.codex` 查找 Codex 数据，也支持通过 `CODEX_HOME` 指定其他目录。

## 常用命令

查看桥接器状态和只读差异：

```powershell
.\provider_catalog_sync_control.ps1 -Action SwitchSyncStatus
```

运行隔离自测：

```powershell
.\provider_catalog_sync_control.ps1 -Action SelfTest
```

停止并移除桥接器启动集成：

```powershell
.\provider_catalog_sync_control.ps1 -Action SwitchSyncDisable
```

直接前台监控：

```powershell
python .\codex_provider_switch_bridge.py --watch --provider-mode assist --launch-target official
```

## 安全说明

- 第一次使用前，建议手动备份 `%USERPROFILE%\.codex`。
- 任何需要修改数据的操作都会先创建桥接器备份。
- 不要把真实的 `config.toml`、JSONL 会话、SQLite 数据库、日志或备份提交到 GitHub。
- provider 配置可能包含 API 地址或认证信息；发布问题时必须先脱敏。
- Codex Desktop 或 CC Switch 更新后，本地数据结构可能变化，请先运行 `SelfTest` 和只读检查。

## 文件说明

- `codex_provider_switch_bridge.py`：供应商变化 watcher、别名规范化、同步和启动恢复。
- `provider_catalog_sync.py`：JSONL、SQLite 和项目索引的审计、备份与修复逻辑。
- `codex_history_recovery.py`：一次性会话、项目和最近列表恢复工具。
- `provider_catalog_sync_control.ps1`：Windows 安装、启停、状态和维护入口。
- `tests/test_smoke.py`：只使用临时目录的隔离自测入口。

## 已知限制

- 依赖 Codex Desktop 本地文件结构，Codex 更新后可能需要适配。
- 只支持 Windows；不会处理 ChatGPT 云端聊天记录。
- 当前自测覆盖核心恢复路径，不等同于所有 Codex 版本兼容性测试。

## 许可证

本项目采用 MIT License，详见 `LICENSE`。
