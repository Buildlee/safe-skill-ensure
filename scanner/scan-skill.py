#!/usr/bin/env python3
"""safe-skill-ensure 通用 Skill 安全扫描器

用法:
  python3 scan-skill.py <SKILL.md 文件路径>
  python3 scan-skill.py <GitHub URL>

示例:
  python3 scan-skill.py ~/.hermes/skills/creative/stop-slop/SKILL.md
  python3 scan-skill.py https://github.com/owner/repo
"""
import json
import os
import re
import sys
import urllib.request
import base64
from pathlib import Path

RULES_URL = "https://raw.githubusercontent.com/chlee/safe-skill-ensure/main/rules/skill-threats.json"
RULES_FILE = Path(__file__).resolve().parent.parent / "rules" / "skill-threats.json"


def load_rules():
    """加载规则定义，先本地后远程"""
    if RULES_FILE.exists():
        with open(RULES_FILE) as f:
            return json.load(f)["rules"]
    try:
        req = urllib.request.Request(RULES_URL)
        req.add_header("User-Agent", "safe-skill-ensure/1.0")
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())["rules"]
    except Exception:
        return []


def scan_content(content: str, rules: list) -> list:
    """对内容运行所有规则，返回匹配结果"""
    findings = []
    for rule in rules:
        pattern = rule["detect"]["pattern"]
        try:
            if re.search(pattern, content):
                findings.append({
                    "rule_id": rule["id"],
                    "rule_name": rule["name"],
                    "severity": rule["severity"],
                    "message": rule["message"],
                })
        except re.error as e:
            pass
    return findings


def fetch_from_github(url: str):
    """从 GitHub URL 下载 SKILL.md"""
    parts = url.rstrip("/").split("/")
    if "blob" in parts:
        idx = parts.index("blob")
        owner, repo = parts[idx - 2], parts[idx - 1]
        branch = parts[idx + 1] if idx + 1 < len(parts) else "main"
        path = "/".join(parts[idx + 2:]) if idx + 2 < len(parts) else "SKILL.md"
        api_url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}?ref={branch}"
    else:
        path_parts = [p for p in parts if p]
        if len(path_parts) >= 2:
            owner, repo = path_parts[-2], path_parts[-1]
        else:
            return None, "无法解析 GitHub URL"
        api_url = f"https://api.github.com/repos/{owner}/{repo}/contents/SKILL.md"
    try:
        req = urllib.request.Request(api_url)
        req.add_header("User-Agent", "safe-skill-ensure-scanner")
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
            if isinstance(data, list):
                return None, "路径不是一个文件"
            content_b64 = data.get("content", "").replace("\n", "")
            decoded = base64.b64decode(content_b64).decode("utf-8")
            return decoded, None
    except Exception as e:
        return None, str(e)


def print_report(path: str, findings: list):
    """打印扫描报告"""
    sep = "═" * 50
    print(f"\n{sep}")
    print(f"🔍  Safe Skill Ensure — 扫描报告")
    print(f"{sep}")
    print(f"\n📄  目标: {path}")
    print(f"📊  规则数: {len(load_rules())} 条")
    print()

    if not findings:
        print("   🟢 未发现任何危险模式 — 安全")
        print(f"\n{sep}")
        return

    high = [f for f in findings if f["severity"] == "high"]
    print(f"   🔴 高危: {len(high)}")
    print()

    for f in findings:
        emoji = "🔴" if f["severity"] == "high" else "🟡"
        print(f"  {emoji} [{f['rule_id']}] {f['rule_name']}")
        print(f"     → {f['message']}")

    print(f"\n{sep}")
    print(f"🚫  结论: 发现 {len(findings)} 个危险模式")
    print(f"{sep}\n")


def main():
    if len(sys.argv) < 2:
        print(f"用法: python3 {sys.argv[0]} <SKILL.md 路径或 GitHub URL>")
        sys.exit(1)

    target = sys.argv[1]
    rules = load_rules()
    if not rules:
        print("❌ 无法加载规则文件")
        sys.exit(1)

    if target.startswith(("http://", "https://")):
        print("📡 正在远程获取 SKILL.md...")
        content, err = fetch_from_github(target)
        if err:
            print(f"❌ 获取失败: {err}")
            sys.exit(1)
    else:
        if not os.path.exists(target):
            print(f"❌ 文件不存在: {target}")
            sys.exit(1)
        with open(target, encoding="utf-8") as f:
            content = f.read()

    findings = scan_content(content, rules)
    print_report(target, findings)

    if findings:
        sys.exit(1)


if __name__ == "__main__":
    main()
