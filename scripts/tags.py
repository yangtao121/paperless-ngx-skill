#!/usr/bin/env python3
"""
Paperless-NGX 标签管理脚本
列出、创建、更新和删除标签
"""

import os
import sys
import json
import argparse
from typing import Optional, List, Dict, Any

# 添加 scripts 目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from paperless_client import PaperlessClient, PaperlessError


def list_tags(client: PaperlessClient, output_format: str = "table") -> None:
    """
    列出所有标签

    Args:
        client: Paperless 客户端
        output_format: 输出格式 (table, json)
    """
    try:
        response = client.get("/api/tags/")
        tags = response.get("results", [])

        if output_format == "json":
            print(json.dumps(tags, indent=2, ensure_ascii=False))
        else:
            # 表格输出
            if not tags:
                print("📋 没有找到标签")
                return

            print(f"\n📋 标签列表 (共 {len(tags)} 个)\n")
            print(f"{'ID':<6} {'名称':<20} {'颜色':<10} {'匹配规则':<20}")
            print("-" * 60)

            for tag in tags:
                tag_id = tag.get("id", "")
                name = tag.get("name", "")
                color = tag.get("color", "")
                match = tag.get("match", "")

                color_display = f"#{color}" if color else ""
                match_display = match[:20] if match else ""

                print(f"{tag_id:<6} {name:<20} {color_display:<10} {match_display:<20}")

    except PaperlessError as e:
        print(f"❌ 获取标签失败: {e}", file=sys.stderr)
        sys.exit(1)


def create_tag(
    client: PaperlessClient,
    name: str,
    color: Optional[str] = None,
    match: Optional[str] = None,
    matching_algorithm: Optional[str] = None,
    is_inbox_tag: bool = False
) -> None:
    """
    创建新标签

    Args:
        client: Paperless 客户端
        name: 标签名称
        color: 标签颜色 (十六进制，如 #ff0000)
        match: 匹配规则
        matching_algorithm: 匹配算法
        is_inbox_tag: 是否为收件箱标签
    """
    try:
        # 检查标签是否已存在
        existing_tags = client.get("/api/tags/")
        for existing_tag in existing_tags.get("results", []):
            if existing_tag.get("name") == name:
                print(f"⚠️  标签 '{name}' 已存在 (ID: {existing_tag.get('id')})")
                return

        # 构建标签数据
        data = {
            "name": name,
            "is_inbox_tag": is_inbox_tag
        }

        if color:
            # 移除 # 号前缀（如果有）
            color = color.lstrip("#")
            # 确保是有效的 6 位 hex 颜色
            if len(color) != 6:
                print(f"⚠️  无效的颜色格式: {color}（应为 6 位十六进制，如 ff0000）")
                sys.exit(1)
            data["color"] = f"#{color}"

        if match:
            data["match"] = match

        if matching_algorithm:
            # 验证匹配算法
            valid_algorithms = [
                "auto", "anyWord", "allWords", "exactMatch",
                "regex", "fuzzyWord", "hasAnyTag"
            ]
            if matching_algorithm not in valid_algorithms:
                print(f"⚠️  无效的匹配算法: {matching_algorithm}")
                print(f"   有效值: {', '.join(valid_algorithms)}")
                sys.exit(1)
            data["matching_algorithm"] = matching_algorithm

        # 创建标签
        response = client.post("/api/tags/", data=data)
        tag_id = response.get("id")
        tag_name = response.get("name")

        print(f"✅ 标签创建成功")
        print(f"   ID: {tag_id}")
        print(f"   名称: {tag_name}")

        if color:
            print(f"   颜色: #{response.get('color', color)}")

        if match:
            print(f"   匹配规则: {match}")

    except PaperlessError as e:
        print(f"❌ 创建标签失败: {e}", file=sys.stderr)
        sys.exit(1)


def update_tag(
    client: PaperlessClient,
    tag_id: int,
    name: Optional[str] = None,
    color: Optional[str] = None,
    match: Optional[str] = None,
    matching_algorithm: Optional[str] = None
) -> None:
    """
    更新标签

    Args:
        client: Paperless 客户端
        tag_id: 标签 ID
        name: 新名称
        color: 新颜色
        match: 新匹配规则
        matching_algorithm: 新匹配算法
    """
    try:
        # 构建更新数据
        data = {}

        if name:
            data["name"] = name

        if color:
            color = color.lstrip("#")
            # 确保是有效的 6 位 hex 颜色
            if len(color) != 6:
                print(f"⚠️  无效的颜色格式: {color}（应为 6 位十六进制，如 ff0000）")
                sys.exit(1)
            data["color"] = f"#{color}"

        if match is not None:  # 允许设置为空字符串
            data["match"] = match

        if matching_algorithm:
            valid_algorithms = [
                "auto", "anyWord", "allWords", "exactMatch",
                "regex", "fuzzyWord", "hasAnyTag"
            ]
            if matching_algorithm not in valid_algorithms:
                print(f"⚠️  无效的匹配算法: {matching_algorithm}")
                sys.exit(1)
            data["matching_algorithm"] = matching_algorithm

        if not data:
            print("⚠️  没有提供任何更新内容")
            sys.exit(1)

        # 更新标签
        response = client.patch(f"/api/tags/{tag_id}/", data=data)
        tag_name = response.get("name")

        print(f"✅ 标签更新成功")
        print(f"   ID: {tag_id}")
        print(f"   名称: {tag_name}")

    except PaperlessError as e:
        print(f"❌ 更新标签失败: {e}", file=sys.stderr)
        sys.exit(1)


def delete_tag(client: PaperlessClient, tag_id: int) -> None:
    """
    删除标签

    Args:
        client: Paperless 客户端
        tag_id: 标签 ID
    """
    try:
        # 先获取标签信息
        response = client.get(f"/api/tags/{tag_id}/")
        tag_name = response.get("name", "未知")

        # 删除标签
        client.delete(f"/api/tags/{tag_id}/")

        print(f"✅ 标签删除成功")
        print(f"   ID: {tag_id}")
        print(f"   名称: {tag_name}")

    except PaperlessError as e:
        print(f"❌ 删除标签失败: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Paperless-NGX 标签管理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 列出所有标签
  python3 tags.py --list

  # 创建新标签
  python3 tags.py --create "重要文档" --color "#ff0000"

  # 创建带匹配规则的标签
  python3 tags.py --create "发票" --match "invoice" --matching_algorithm auto

  # 更新标签
  python3 tags.py --update 5 --name "已审核" --color "#00ff00"

  # 删除标签
  python3 tags.py --delete 5

  # JSON 输出
  python3 tags.py --list --json
        """
    )

    # 操作选项
    action_group = parser.add_mutually_exclusive_group(required=True)
    action_group.add_argument("--list", action="store_true", help="列出所有标签")
    action_group.add_argument("--create", metavar="NAME", help="创建新标签")
    action_group.add_argument("--update", type=int, metavar="ID", help="更新标签 ID")
    action_group.add_argument("--delete", type=int, metavar="ID", help="删除标签 ID")

    # 创建/更新选项
    parser.add_argument("--color", metavar="#RRGGBB", help="标签颜色（十六进制）")
    parser.add_argument("--match", metavar="PATTERN", help="匹配规则")
    parser.add_argument(
        "--matching-algorithm",
        metavar="ALGORITHM",
        choices=["auto", "anyWord", "allWords", "exactMatch", "regex", "fuzzyWord", "hasAnyTag"],
        help="匹配算法"
    )
    parser.add_argument("--inbox-tag", action="store_true", help="设为收件箱标签")

    # 输出选项
    parser.add_argument("--json", action="store_true", help="JSON 格式输出")

    args = parser.parse_args()

    # 创建客户端
    try:
        client = PaperlessClient()
    except PaperlessError as e:
        print(f"❌ 初始化失败: {e}", file=sys.stderr)
        sys.exit(1)

    # 执行操作
    if args.list:
        list_tags(client, output_format="json" if args.json else "table")

    elif args.create:
        create_tag(
            client,
            name=args.create,
            color=args.color,
            match=args.match,
            matching_algorithm=args.matching_algorithm,
            is_inbox_tag=args.inbox_tag
        )

    elif args.update:
        update_tag(
            client,
            tag_id=args.update,
            name=args.create,  # 复用 --create 作为新名称
            color=args.color,
            match=args.match,
            matching_algorithm=args.matching_algorithm
        )

    elif args.delete:
        delete_tag(client, tag_id=args.delete)


if __name__ == "__main__":
    main()
