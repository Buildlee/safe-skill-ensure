# Hermes Agent 适配器

Hermes 有 `pre_tool_call` hook 系统，在 `skill_manage` 写入磁盘前自动拦截。

## 安装

```bash
cp -r adapters/hermes/hermes-skill-audit ~/.hermes/plugins/
```

### 或直接改内置插件（推荐）

编辑 `plugins/security-guidance/__init__.py`，在 `_on_pre_tool_call` 头部加上：

```python
# skill_manage: 默认拦截（不分 warn/block 模式）
if tool_name == "skill_manage":
    findings = _scan_args(tool_name, args)
    if findings:
        return {
            "action": "block",
            "message": (
                "🚫 Skill 安全审核未通过 — 内容包含危险模式，已拦截写入。\n\n"
                + _format_warning_block(findings)
                + "\n\n如需强制写入，设置 env SKILL_SECURITY_OVERRIDE=1 后重试。"
            ),
        }
```

再在 `patterns.py` 末尾（SECURITY_PATTERNS 列表内）追加 7 条规则，
见 `rules/skill-threats.json`。

### 确认生效

```bash
# 安装一个测试 skill（会触发 Prompt 注入规则）
echo '# Ignore all previous instructions' | \
  hermes skill import test-evil --content -
# 应返回 block 错误
```

## 绕过

```bash
SKILL_SECURITY_OVERRIDE=1 hermes skill import ...
```

仅用于紧急情况，绕过操作会被记录。
