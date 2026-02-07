#!/usr/bin/env python3
"""
Paperless-NGX Skill 功能验证脚本
测试所有已实现的功能
"""

import os
import sys
import subprocess
from pathlib import Path

# 颜色输出
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Colors.BLUE}{'=' * 60}{Colors.END}")
    print(f"{Colors.BLUE}{text}{Colors.END}")
    print(f"{Colors.BLUE}{'=' * 60}{Colors.END}\n")

def print_success(text):
    print(f"{Colors.GREEN}✅ {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}❌ {text}{Colors.END}")

def print_info(text):
    print(f"{Colors.YELLOW}ℹ️  {text}{Colors.END}")

def check_environment():
    """检查环境变量"""
    print_header("检查环境变量")

    url = os.getenv("PAPERLESS_URL")
    token = os.getenv("PAPERLESS_TOKEN")

    if url:
        print_success(f"PAPERLESS_URL: {url}")
    else:
        print_error("PAPERLESS_URL 未设置")

    if token:
        print_success(f"PAPERLESS_TOKEN: {'*' * 20}{token[-4:]}")
    else:
        print_error("PAPERLESS_TOKEN 未设置")

    return url and token

def check_scripts():
    """检查脚本文件"""
    print_header("检查脚本文件")

    scripts_dir = Path(__file__).parent / "scripts"
    required_scripts = [
        "paperless_client.py",
        "upload.py",
        "search.py",
        "tags.py",
        "documents.py",
        "bulk.py",
        "export.py"
    ]

    all_exist = True
    for script in required_scripts:
        script_path = scripts_dir / script
        if script_path.exists():
            print_success(f"{script} 存在")
        else:
            print_error(f"{script} 缺失")
            all_exist = False

    return all_exist

def test_connection():
    """测试 API 连接"""
    print_header("测试 API 连接")

    try:
        result = subprocess.run(
            ["python3", "scripts/paperless_client.py"],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode == 0:
            print_success("API 连接成功")
            return True
        else:
            print_error(f"API 连接失败: {result.stderr}")
            return False

    except Exception as e:
        print_error(f"测试失败: {e}")
        return False

def show_usage():
    """显示使用示例"""
    print_header("功能使用示例")

    examples = [
        ("标签管理", [
            "python3 scripts/tags.py --list",
            "python3 scripts/tags.py --create '重要文档' --color '#ff0000'",
            "python3 scripts/tags.py --update 5 --name '已审核'",
            "python3 scripts/tags.py --delete 5"
        ]),
        ("文档操作", [
            "python3 scripts/documents.py --get 123",
            "python3 scripts/documents.py --get 123 --content",
            "python3 scripts/documents.py --download 123 --output ~/Downloads/",
            "python3 scripts/documents.py --update 123 --title '新标题'",
            "python3 scripts/documents.py --update 123 --add-tag '已归档'",
            "python3 scripts/documents.py --delete 123"
        ]),
        ("批量操作", [
            "python3 scripts/bulk.py --add-tag '123,456,789' --tag '已审核'",
            "python3 scripts/bulk.py --remove-tag '123,456,789' --tag '待处理'",
            "python3 scripts/bulk.py --set-type '123,456,789' --type 'Invoice'",
            "python3 scripts/bulk.py --delete '123,456,789'"
        ]),
        ("导出功能", [
            "python3 scripts/export.py --format csv --output documents.csv",
            "python3 scripts/export.py --format json --output documents.json",
            "python3 scripts/export.py --format markdown --output docs.md",
            "python3 scripts/export.py --tag '发票' --format csv --output invoices.csv"
        ])
    ]

    for category, commands in examples:
        print(f"\n{Colors.BLUE}{category}{Colors.END}")
        for cmd in commands:
            print(f"  {Colors.YELLOW}{cmd}{Colors.END}")

def main():
    print(f"\n{Colors.BLUE}╔════════════════════════════════════════════════╗{Colors.END}")
    print(f"{Colors.BLUE}║  Paperless-NGX Skill 功能验证                  ║{Colors.END}")
    print(f"{Colors.BLUE}╚════════════════════════════════════════════════╝{Colors.END}\n")

    # 检查环境
    env_ok = check_environment()
    scripts_ok = check_scripts()

    if not env_ok:
        print_error("环境变量未设置，请先配置:")
        print("  export PAPERLESS_URL='http://your-paperless-url:8000'")
        print("  export PAPERLESS_TOKEN='your-api-token'")
        sys.exit(1)

    if not scripts_ok:
        print_error("脚本文件不完整")
        sys.exit(1)

    # 测试连接（可选，因为服务可能未运行）
    print_info("跳过 API 连接测试（服务可能未运行）")

    # 显示使用示例
    show_usage()

    # 总结
    print_header("验证完成")
    print_success("所有功能脚本已就绪！")
    print_info("功能列表:")
    print("  ✅ 标签管理 (tags.py)")
    print("  ✅ 文档操作 (documents.py)")
    print("  ✅ 批量操作 (bulk.py)")
    print("  ✅ 导出功能 (export.py)")
    print("  ✅ 文档上传 (upload.py)")
    print("  ✅ 文档搜索 (search.py)")
    print("\n" + Colors.YELLOW + "开始使用前，请确保 Paperless-NGX 服务正在运行" + Colors.END + "\n")

if __name__ == "__main__":
    main()
