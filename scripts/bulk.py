#!/usr/bin/env python3
"""
Paperless-NGX 批量操作脚本
批量添加标签、删除、更新文档类型等
"""

import os
import sys
import json
import argparse
from typing import List, Optional

# 添加 scripts 目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from paperless_client import PaperlessClient, PaperlessError


def extract_tag_ids(tags: List) -> List[int]:
    """
    从标签列表中提取标签 ID
    支持两种格式：[id1, id2, ...] 或 [{"id": id1, ...}, {"id": id2, ...}, ...]

    Args:
        tags: 标签列表

    Returns:
        标签 ID 列表
    """
    if not tags:
        return []

    if isinstance(tags[0], dict):
        return [t["id"] for t in tags]
    else:
        return [int(t) for t in tags]


def extract_tag_names(tags: List) -> List[str]:
    """
    从标签列表中提取标签名称
    支持两种格式：[id1, id2, ...] 或 [{"id": id1, "name": name1, ...}, ...]

    Args:
        tags: 标签列表

    Returns:
        标签名称列表（如果有名称）或 ID 列表
    """
    if not tags:
        return []

    if isinstance(tags[0], dict):
        return [t.get("name", str(t.get("id", ""))) for t in tags]
    else:
        return [str(t) for t in tags]


def parse_document_ids(doc_ids_str: str) -> List[int]:
    """
    解析文档 ID 字符串

    Args:
        doc_ids_str: 逗号分隔的文档 ID 字符串

    Returns:
        文档 ID 列表
    """
    doc_ids = []

    for doc_id_str in doc_ids_str.split(","):
        doc_id_str = doc_id_str.strip()

        if not doc_id_str:
            continue

        try:
            doc_id = int(doc_id_str)
            doc_ids.append(doc_id)
        except ValueError:
            print(f"⚠️  跳过无效的文档 ID: {doc_id_str}", file=sys.stderr)

    return doc_ids


def bulk_add_tags(client: PaperlessClient, doc_ids: List[int], tags: str) -> None:
    """
    批量添加标签

    Args:
        client: Paperless 客户端
        doc_ids: 文档 ID 列表
        tags: 标签规范（逗号分隔）
    """
    from documents import parse_tags

    tag_ids = parse_tags(client, tags)

    if not tag_ids:
        print("❌ 没有有效的标签", file=sys.stderr)
        sys.exit(1)

    print(f"🏷️  批量添加标签到 {len(doc_ids)} 个文档...")
    print(f"   标签: {tags}\n")

    success_count = 0
    failed_docs = []

    for doc_id in doc_ids:
        try:
            # 获取当前文档
            doc_info = client.get(f"/api/documents/{doc_id}/")
            current_tags = doc_info.get("tags", [])
            current_tag_ids = extract_tag_ids(current_tags)

            # 添加新标签
            new_tag_ids = list(set(current_tag_ids + tag_ids))

            # 更新文档
            client.patch(f"/api/documents/{doc_id}/", data={"tags": new_tag_ids})
            success_count += 1

            print(f"   ✅ 文档 {doc_id}: {doc_info.get('title', '')[:50]}")

        except PaperlessError as e:
            failed_docs.append((doc_id, str(e)))
            print(f"   ❌ 文档 {doc_id}: {e}")

    print(f"\n📊 完成: {success_count}/{len(doc_ids)} 成功")

    if failed_docs:
        print(f"\n⚠️  失败的文档:")
        for doc_id, error in failed_docs:
            print(f"   - {doc_id}: {error}")


def bulk_remove_tags(client: PaperlessClient, doc_ids: List[int], tags: str) -> None:
    """
    批量移除标签

    Args:
        client: Paperless 客户端
        doc_ids: 文档 ID 列表
        tags: 标签规范（逗号分隔）
    """
    from documents import parse_tags

    tag_ids = parse_tags(client, tags)

    if not tag_ids:
        print("❌ 没有有效的标签", file=sys.stderr)
        sys.exit(1)

    print(f"🏷️  从 {len(doc_ids)} 个文档批量移除标签...")
    print(f"   标签: {tags}\n")

    success_count = 0
    failed_docs = []

    for doc_id in doc_ids:
        try:
            # 获取当前文档
            doc_info = client.get(f"/api/documents/{doc_id}/")
            current_tags = doc_info.get("tags", [])
            current_tag_ids = extract_tag_ids(current_tags)

            # 移除标签
            new_tag_ids = [tid for tid in current_tag_ids if tid not in tag_ids]

            # 更新文档
            client.patch(f"/api/documents/{doc_id}/", data={"tags": new_tag_ids})
            success_count += 1

            print(f"   ✅ 文档 {doc_id}: {doc_info.get('title', '')[:50]}")

        except PaperlessError as e:
            failed_docs.append((doc_id, str(e)))
            print(f"   ❌ 文档 {doc_id}: {e}")

    print(f"\n📊 完成: {success_count}/{len(doc_ids)} 成功")

    if failed_docs:
        print(f"\n⚠️  失败的文档:")
        for doc_id, error in failed_docs:
            print(f"   - {doc_id}: {error}")


def bulk_set_type(client: PaperlessClient, doc_ids: List[int], document_type: str) -> None:
    """
    批量设置文档类型

    Args:
        client: Paperless 客户端
        doc_ids: 文档 ID 列表
        document_type: 文档类型名称或 ID
    """
    from documents import parse_document_type

    type_id = parse_document_type(client, document_type)

    if not type_id:
        print(f"❌ 未找到文档类型: {document_type}", file=sys.stderr)
        sys.exit(1)

    print(f"📄 批量设置 {len(doc_ids)} 个文档的类型...")
    print(f"   类型: {document_type}\n")

    success_count = 0
    failed_docs = []

    for doc_id in doc_ids:
        try:
            # 更新文档
            response = client.patch(
                f"/api/documents/{doc_id}/",
                data={"document_type": type_id}
            )
            success_count += 1

            print(f"   ✅ 文档 {doc_id}: {response.get('title', '')[:50]}")

        except PaperlessError as e:
            failed_docs.append((doc_id, str(e)))
            print(f"   ❌ 文档 {doc_id}: {e}")

    print(f"\n📊 完成: {success_count}/{len(doc_ids)} 成功")

    if failed_docs:
        print(f"\n⚠️  失败的文档:")
        for doc_id, error in failed_docs:
            print(f"   - {doc_id}: {error}")


def bulk_delete(client: PaperlessClient, doc_ids: List[int], permanent: bool = False) -> None:
    """
    批量删除文档

    Args:
        client: Paperless 客户端
        doc_ids: 文档 ID 列表
        permanent: 是否永久删除
    """
    action = "永久删除" if permanent else "移至回收站"
    print(f"🗑️  批量{action} {len(doc_ids)} 个文档...\n")

    # 确认
    if not permanent:
        print("⚠️  文档将被移至回收站，可以稍后恢复")
    else:
        print("⚠️  ⚠️  ⚠️  永久删除无法恢复！")

    confirm = input(f"\n确认继续? (yes/no): ")
    if confirm.lower() not in ["yes", "y"]:
        print("❌ 已取消")
        sys.exit(0)

    success_count = 0
    failed_docs = []

    for doc_id in doc_ids:
        try:
            # 获取文档信息（用于显示）
            doc_info = client.get(f"/api/documents/{doc_id}/")

            # 删除文档
            client.delete(f"/api/documents/{doc_id}/")
            success_count += 1

            print(f"   ✅ 文档 {doc_id}: {doc_info.get('title', '')[:50]}")

        except PaperlessError as e:
            failed_docs.append((doc_id, str(e)))
            print(f"   ❌ 文档 {doc_id}: {e}")

    print(f"\n📊 完成: {success_count}/{len(doc_ids)} 成功")

    if failed_docs:
        print(f"\n⚠️  失败的文档:")
        for doc_id, error in failed_docs:
            print(f"   - {doc_id}: {error}")


def bulk_set_correspondent(client: PaperlessClient, doc_ids: List[int], correspondent: str) -> None:
    """
    批量设置通信方

    Args:
        client: Paperless 客户端
        doc_ids: 文档 ID 列表
        correspondent: 通信方名称或 ID
    """
    from documents import parse_correspondent

    correspondent_id = parse_correspondent(client, correspondent)

    if not correspondent_id:
        print(f"❌ 未找到通信方: {correspondent}", file=sys.stderr)
        sys.exit(1)

    print(f"👤 批量设置 {len(doc_ids)} 个文档的通信方...")
    print(f"   通信方: {correspondent}\n")

    success_count = 0
    failed_docs = []

    for doc_id in doc_ids:
        try:
            # 更新文档
            response = client.patch(
                f"/api/documents/{doc_id}/",
                data={"correspondent": correspondent_id}
            )
            success_count += 1

            print(f"   ✅ 文档 {doc_id}: {response.get('title', '')[:50]}")

        except PaperlessError as e:
            failed_docs.append((doc_id, str(e)))
            print(f"   ❌ 文档 {doc_id}: {e}")

    print(f"\n📊 完成: {success_count}/{len(doc_ids)} 成功")

    if failed_docs:
        print(f"\n⚠️  失败的文档:")
        for doc_id, error in failed_docs:
            print(f"   - {doc_id}: {error}")


def main():
    parser = argparse.ArgumentParser(
        description="Paperless-NGX 批量操作工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 批量添加标签
  python3 bulk.py --add-tag "123,456,789" --tag "已审核"

  # 批量移除标签
  python3 bulk.py --remove-tag "123,456,789" --tag "待处理"

  # 批量设置文档类型
  python3 bulk.py --set-type "123,456,789" --type "Invoice"

  # 批量设置通信方
  python3 bulk.py --set-correspondent "123,456,789" --correspondent "Amazon"

  # 批量删除（移至回收站）
  python3 bulk.py --delete "123,456,789"

  # 批量永久删除
  python3 bulk.py --delete "123,456,789" --permanent

  # 从搜索结果批量操作
  python3 bulk.py --add-tag "$(python3 search.py --query "发票" --json | jq -r '.[].id | join(",")')" --tag "2024"
        """
    )

    # 文档 ID（必需）
    parser.add_argument(
        "documents",
        metavar="IDS",
        help="文档 ID 列表（逗号分隔）"
    )

    # 操作选项（互斥）
    action_group = parser.add_mutually_exclusive_group(required=True)
    action_group.add_argument("--add-tag", metavar="TAGS", help="添加标签（逗号分隔）")
    action_group.add_argument("--remove-tag", metavar="TAGS", help="移除标签（逗号分隔）")
    action_group.add_argument("--set-type", metavar="TYPE", dest="document_type", help="设置文档类型")
    action_group.add_argument("--set-correspondent", metavar="NAME", dest="correspondent", help="设置通信方")
    action_group.add_argument("--delete", action="store_true", help="删除文档")

    # 其他选项
    parser.add_argument("--permanent", action="store_true", help="永久删除（配合 --delete 使用）")

    args = parser.parse_args()

    # 解析文档 ID
    doc_ids = parse_document_ids(args.documents)

    if not doc_ids:
        print("❌ 没有有效的文档 ID", file=sys.stderr)
        sys.exit(1)

    # 创建客户端
    try:
        client = PaperlessClient()
    except PaperlessError as e:
        print(f"❌ 初始化失败: {e}", file=sys.stderr)
        sys.exit(1)

    # 执行操作
    if args.add_tag:
        bulk_add_tags(client, doc_ids, args.add_tag)

    elif args.remove_tag:
        bulk_remove_tags(client, doc_ids, args.remove_tag)

    elif args.document_type:
        bulk_set_type(client, doc_ids, args.document_type)

    elif args.correspondent:
        bulk_set_correspondent(client, doc_ids, args.correspondent)

    elif args.delete:
        bulk_delete(client, doc_ids, permanent=args.permanent)


if __name__ == "__main__":
    main()
