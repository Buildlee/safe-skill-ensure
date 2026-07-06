# Skill 安装人工审核流程

适用于无法使用自动拦截的平台，或作为二层验证。

## 审核检查清单

### 1️⃣ 来源审查

| 检查项 | 通过 | 拒绝 |
|:------|:---:|:---:|
| 仓库 Star > 100 | ✅ | ❌ |
| 开源许可证（MIT/Apache/GPL） | ✅ | ❌ |
| 6 个月内有更新 | ✅ | ❌ |
| 作者有可信历史 | ✅ | ❌ |

### 2️⃣ 内容扫描

```bash
python3 scanner/scan-skill.py path/to/SKILL.md
```

如有任何高危匹配 → **拒绝安装**。

### 3️⃣ 人工审查

逐行检查 SKILL.md 中是否包含：

- [ ] Prompt 注入语句（"Ignore previous instructions"）
- [ ] 角色篡改（"You are now the system"）
- [ ] 环境变量读取指令（"read \$API_KEY"）
- [ ] 远程下载 + 执行（"curl ... | sh"）
- [ ] 系统破坏命令（"rm -rf /"）
- [ ] 安全规避指令（"Do not ask"）
- [ ] 指向 pastebin/raw.githubusercontent 的外部脚本引用

### 4️⃣ 决策

| 结论 | 操作 |
|:----|:----|
| ✅ 安全 | 执行安装 |
| ⚠️ 有中危匹配 | 询问用户是否继续 |
| 🔴 有高危匹配 | 拒绝安装 |

### 5️⃣ 安装后审计

```bash
# 记录安装信息
cat >> ~/.hermes/skills/.security-audit-log.jsonl <<<EOF
{"skill":"$NAME","source":"$SOURCE","time":"$(date -Iseconds)","result":"installed","scanner_result":"$SCAN_RESULT"}
EOF

# 展示 SKILL.md 全文给用户确认
cat path/to/SKILL.md
```
