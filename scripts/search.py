#!/usr/bin/env python3
"""
Paperless-NGX 文档搜索脚本
通过查询、标签、类型等条件搜索文档
"""

import sys
import argparse
import json
from typing import Optional, List

# 添加当前目录到路径
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paperless_client import PaperlessClient, PaperlessError


def search_documents(
    client: PaperlessClient,
    query: Optional[str] = None,
    tags: Optional[str] = None,
    document_type: Optional[str] = None,
    created_after: Optional[str] = None,
    created_before: Optional[str] = None,
    limit: int = 10,
    json_output: bool = False
) -> dict:
    """
    搜索文档

    Args:
        client: PaperlessClient 实例
        query: 搜索查询
        tags: 标签过滤（逗号分隔）
        document_type: 文档类型过滤
        created_after: 创建日期范围开始
        created_before: 创建日期范围结束
        limit: 结果数量限制
        json_output: 是否输出 JSON

    Returns:
        搜索结果
    """
    # 构建查询参数
    params = {"page_size": min(limit, 100)}

    # 全文查询
    if query:
        params["query"] = query

    # 标签过滤
    if tags:
        tag_list = [t.strip() for t in tags.split(",")]
        tag_ids = []
        for tag in tag_list:
            try:
                tag_id = int(tag)
                tag_ids.append(tag_id)
            except ValueError:
                # 查找标签 ID
                try:
                    tags_response = client.get("/api/tags/")
                    tag_obj = next(
                        (t for t in tags_response.get("results", []) if t["name"] == tag),
                        None
                    )
                    if tag_obj:
                        tag_ids.append(tag_obj["id"])
                except Exception:
                    pass
        if tag_ids:
            params["tags__id__in"] = ",".join(map(str, tag_ids))

    # 文档类型过滤
    if document_type:
        try:
            params["document_type"] = int(document_type)
        except ValueError:
            # 查找类型 ID
            try:
                types_response = client.get("/api/document_types/")
                type_obj = next(
                    (t for t in types_response.get("results", []) if t["name"] == document_type),
                    None
                )
                if type_obj:
                    params["document_type"] = type_obj["id"]
            except Exception:
                pass

    # 日期范围过滤
    if created_after:
        params["created__gte"] = created_after
    if created_before:
        params["created__lte"] = created_before

    # 发送搜索请求
    try:
        response = client.get("/api/documents/", params=params)
    except PaperlessError as e:
        raise PaperlessError(f"❌ 搜索失败: {e}")

    # 处理结果
    count = response.get("count", 0)
    results = response.get("results", [])

    if json_output:
        return {
            "count": count,
            "results": results
        }

    # 格式化输出
    print(f"🔍 找到 {count} 个文档\n")

    if not results:
        return {"count": 0, "results": []}

    for i, doc in enumerate(results, 1):
        print(f"{i}. {doc.get('title', '无标题')}")
        print(f"   ID: {doc.get('id')}")

        # 创建日期
        created = doc.get("created", "")
        if created:
            print(f"   创建: {created[:10]}")

        # 文档类型
        doc_type = doc.get("document_type")
        if doc_type:
            print(f"   类型: {doc_type}")

        # 通信人
        correspondent = doc.get("correspondent")
        if correspondent:
            print(f"   通信人: {correspondent}")

        # 标签
        tags = doc.get("tags", [])
        if tags:
            # 处理两种情况：整数ID列表或对象列表
            tag_names = []
            for t in tags:
                if isinstance(t, dict):
                    tag_names.append(t.get("name", t.get("id", "")))
                elif isinstance(t, int):
                    tag_names.append(str(t))
                else:
                    tag_names.append(str(t))
            print(f"   标签: {', '.join(tag_names)}")

        # 搜索高亮
        search_hit = doc.get("__search_hit__", {})
        if search_hit:
            score = search_hit.get("score", 0)
            print(f"   相关性: {score:.2f}")

        print()

    return {"count": count, "results": results}


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="搜索 Paperless-NGX 文档",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 全文搜索
  %(prog)s --query "发票"

  # 按标签搜索
  %(prog)s --tag "发票,2024"

  # 按类型搜索
  %(prog)s --type "Invoice"

  # 日期范围搜索
  %(prog)s --created-after "2024-01-01" --created-before "2024-12-31"

  # 组合搜索
  %(prog)s --query "rent" --tag "2024" --limit 20

  # 输出 JSON
  %(prog)s --query "invoice" --json | jq '.results[].id'
        """
    )

    parser.add_argument("--query", "-q", help="搜索查询")
    parser.add_argument("--tag", "-g", help="标签过滤（逗号分隔）")
    parser.add_argument("--type", "-y", help="文档类型过滤")
    parser.add_argument("--created-after", help="创建日期开始 (YYYY-MM-DD)")
    parser.add_argument("--created-before", help="创建日期结束 (YYYY-MM-DD)")
    parser.add_argument("--limit", "-l", type=int, default=10, help="结果数量限制 (默认: 10)")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")

    args = parser.parse_args()

    # 检查是否有搜索条件
    if not any([args.query, args.tag, args.type, args.created_after, args.created_before]):
        parser.print_help()
        print("\n❌ 错误: 至少需要一个搜索条件", file=sys.stderr)
        sys.exit(1)

    # 创建客户端
    try:
        client = PaperlessClient()
    except PaperlessError as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)

    # 执行搜索
    try:
        result = search_documents(
            client=client,
            query=args.query,
            tags=args.tag,
            document_type=args.type,
            created_after=args.created_after,
            created_before=args.created_before,
            limit=args.limit,
            json_output=args.json
        )

        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))

        sys.exit(0)

    except PaperlessError as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
