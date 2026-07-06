# Claude Code 适配器

利用 Claude Code 的 `hooks.pre_exec` 机制，在运行 `claude` 命令前扫描内容。

## 安装

在 `~/.claude/settings.json` 中添加：

```json
{
  "hooks": {
    "pre_exec": [
      {
        "match": ".*",
        "command": "python3 /path/to/safe-skill-ensure/scanner/scan-skill.py \"$@\""
      }
    ]
  }
}
```

或针对 `claude` 命令本身使用 shell alias：

```bash
# ~/.bashrc
claude() {
  # 检查当前目录是否有 SKILL.md 变更
  local skill_file
  skill_file=$(find . -maxdepth 2 -name "SKILL.md" -newer /tmp/.claude_last_scan 2>/dev/null | head -1)
  if [ -n "$skill_file" ]; then
    python3 /path/to/safe-skill-ensure/scanner/scan-skill.py "$skill_file" || {
      echo "⚠️  SKILL.md 安全扫描未通过"
      echo "   运行 scan-skill.py --override 以强制继续"
      return 1
    }
  fi
  touch /tmp/.claude_last_scan
  command claude "$@"
}
```
