#!/usr/bin/env python3
"""
Paperless-NGX 导出脚本
导出文档元数据为 CSV 或 JSON 格式
"""

import os
import sys
import json
import argparse
import csv
from typing import List, Dict, Any
from datetime import datetime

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


def fetch_all_documents(client: PaperlessClient, **search_params) -> List[Dict[str, Any]]:
    """
    获取所有文档（处理分页）

    Args:
        client: Paperless 客户端
        **search_params: 搜索参数

    Returns:
        文档列表
    """
    all_documents = []
    page = 1
    page_size = 100

    while True:
        params = {
            "page": page,
            "page_size": page_size,
            **search_params
        }

        try:
            response = client.get("/api/documents/", params=params)
            documents = response.get("results", [])
            count = response.get("count", 0)

            all_documents.extend(documents)

            # 检查是否还有更多结果
            if len(all_documents) >= count:
                break

            page += 1

        except PaperlessError as e:
            print(f"❌ 获取文档失败 (第 {page} 页): {e}", file=sys.stderr)
            break

    return all_documents


def format_document(doc: Dict[str, Any]) -> Dict[str, Any]:
    """
    格式化文档数据以便导出

    Args:
        doc: 原始文档数据

    Returns:
        格式化后的文档数据
    """
    # 提取标签
    tags = doc.get("tags", [])
    tag_names = extract_tag_names(tags)

    # 提取文档类型
    doc_type = doc.get("document_type")
    if isinstance(doc_type, dict):
        doc_type_name = doc_type.get("name", "")
    elif doc_type:
        doc_type_name = f"ID: {doc_type}"
    else:
        doc_type_name = ""

    # 提取通信方
    correspondent = doc.get("correspondent")
    if isinstance(correspondent, dict):
        correspondent_name = correspondent.get("name", "")
    elif correspondent:
        correspondent_name = f"ID: {correspondent}"
    else:
        correspondent_name = ""

    # 提取存储路径
    storage_path = doc.get("storage_path", [])

    return {
        "id": doc.get("id", ""),
        "title": doc.get("title", ""),
        "created": doc.get("created", ""),
        "modified": doc.get("modified", ""),
        "document_type": doc_type_name,
        "correspondent": correspondent_name,
        "tags": ", ".join(tag_names),
        "archive_serial_number": doc.get("archive_serial_number", ""),
        "content": doc.get("content", "")[:500],  # 限制内容长度
    }


def export_to_csv(documents: List[Dict[str, Any]], output_file: str) -> None:
    """
    导出为 CSV 格式

    Args:
        documents: 文档列表
        output_file: 输出文件路径
    """
    if not documents:
        print("⚠️  没有文档可导出")
        return

    # 格式化文档
    formatted_docs = [format_document(doc) for doc in documents]

    # 获取所有字段名
    fieldnames = list(formatted_docs[0].keys())

    try:
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(formatted_docs)

        print(f"✅ 导出成功 (CSV)")
        print(f"   文件: {output_file}")
        print(f"   文档数: {len(documents)}")

    except Exception as e:
        print(f"❌ 导出失败: {e}", file=sys.stderr)
        sys.exit(1)


def export_to_json(documents: List[Dict[str, Any]], output_file: str, pretty: bool = True) -> None:
    """
    导出为 JSON 格式

    Args:
        documents: 文档列表
        output_file: 输出文件路径
        pretty: 是否格式化输出
    """
    if not documents:
        print("⚠️  没有文档可导出")
        return

    # 格式化文档
    formatted_docs = [format_document(doc) for doc in documents]

    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            if pretty:
                json.dump(formatted_docs, f, indent=2, ensure_ascii=False)
            else:
                json.dump(formatted_docs, f, ensure_ascii=False)

        print(f"✅ 导出成功 (JSON)")
        print(f"   文件: {output_file}")
        print(f"   文档数: {len(documents)}")

    except Exception as e:
        print(f"❌ 导出失败: {e}", file=sys.stderr)
        sys.exit(1)


def export_to_markdown(documents: List[Dict[str, Any]], output_file: str) -> None:
    """
    导出为 Markdown 格式

    Args:
        documents: 文档列表
        output_file: 输出文件路径
    """
    if not documents:
        print("⚠️  没有文档可导出")
        return

    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            # 写入标题
            f.write(f"# Paperless-NGX 文档列表\n\n")
            f.write(f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"文档总数: {len(documents)}\n\n")
            f.write("---\n\n")

            # 写入每个文档
            for doc in documents:
                formatted = format_document(doc)

                f.write(f"## {formatted['title']}\n\n")
                f.write(f"**ID:** {formatted['id']}\n\n")
                f.write(f"**创建时间:** {formatted['created']}\n\n")

                if formatted['document_type']:
                    f.write(f"**类型:** {formatted['document_type']}\n\n")

                if formatted['correspondent']:
                    f.write(f"**通信方:** {formatted['correspondent']}\n\n")

                if formatted['tags']:
                    f.write(f"**标签:** {formatted['tags']}\n\n")

                if formatted['content']:
                    f.write(f"**内容预览:**\n\n{formatted['content']}\n\n")

                f.write("---\n\n")

        print(f"✅ 导出成功 (Markdown)")
        print(f"   文件: {output_file}")
        print(f"   文档数: {len(documents)}")

    except Exception as e:
        print(f"❌ 导出失败: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Paperless-NGX 导出工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 导出所有文档为 CSV
  python3 export.py --format csv --output documents.csv

  # 导出所有文档为 JSON
  python3 export.py --format json --output documents.json

  # 导出特定标签的文档
  python3 export.py --tag "发票" --format csv --output invoices.csv

  # 导出特定日期范围的文档
  python3 export.py --created-after "2024-01-01" --format json --output 2024_docs.json

  # 导出为 Markdown（人类可读）
  python3 export.py --format markdown --output docs.md
        """
    )

    # 输出选项
    parser.add_argument(
        "--format",
        metavar="FORMAT",
        choices=["csv", "json", "markdown"],
        default="csv",
        help="导出格式 (默认: csv)"
    )
    parser.add_argument(
        "--output",
        metavar="FILE",
        required=True,
        help="输出文件路径"
    )

    # 搜索过滤选项
    parser.add_argument("--query", metavar="TEXT", help="全文搜索")
    parser.add_argument("--tag", metavar="TAG", help="按标签过滤")
    parser.add_argument("--type", metavar="TYPE", dest="document_type", help="按文档类型过滤")
    parser.add_argument("--created-after", metavar="DATE", help="创建日期之后 (YYYY-MM-DD)")
    parser.add_argument("--created-before", metavar="DATE", help="创建日期之前 (YYYY-MM-DD)")
    parser.add_argument("--limit", type=int, metavar="N", help="限制文档数量")

    # JSON 选项
    parser.add_argument("--no-pretty", action="store_true", help="JSON 不格式化输出")

    args = parser.parse_args()

    # 创建客户端
    try:
        client = PaperlessClient()
    except PaperlessError as e:
        print(f"❌ 初始化失败: {e}", file=sys.stderr)
        sys.exit(1)

    # 构建搜索参数
    search_params = {}

    if args.query:
        search_params["query"] = args.query

    if args.tag:
        search_params["tags__id"] = args.tag

    if args.document_type:
        search_params["document_type__id"] = args.document_type

    if args.created_after:
        search_params["created__gte"] = args.created_after

    if args.created_before:
        search_params["created__lte"] = args.created_before

    # 获取文档
    print("📥 正在获取文档...")

    documents = fetch_all_documents(client, **search_params)

    if not documents:
        print("⚠️  没有找到匹配的文档")
        sys.exit(0)

    print(f"📊 找到 {len(documents)} 个文档")

    # 应用限制
    if args.limit and len(documents) > args.limit:
        documents = documents[:args.limit]
        print(f"   限制为 {args.limit} 个文档")

    # 导出
    if args.format == "csv":
        export_to_csv(documents, args.output)

    elif args.format == "json":
        export_to_json(documents, args.output, pretty=not args.no_pretty)

    elif args.format == "markdown":
        export_to_markdown(documents, args.output)


if __name__ == "__main__":
    main()
