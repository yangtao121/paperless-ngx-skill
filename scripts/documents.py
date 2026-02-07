#!/usr/bin/env python3
"""
Paperless-NGX 文档操作脚本
查看、下载、更新和删除文档
"""

import os
import sys
import json
import argparse
from typing import Optional, List, Dict, Any
from pathlib import Path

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


def get_document(client: PaperlessClient, doc_id: int, show_content: bool = False, output_format: str = "table") -> None:
    """
    获取文档详情

    Args:
        client: Paperless 客户端
        doc_id: 文档 ID
        show_content: 是否显示 OCR 内容
        output_format: 输出格式 (table, json)
    """
    try:
        response = client.get(f"/api/documents/{doc_id}/")

        if output_format == "json":
            print(json.dumps(response, indent=2, ensure_ascii=False))
            return

        # 表格输出
        print(f"\n📄 文档详情\n")
        print(f"{'ID':<15} {response.get('id', '')}")
        print(f"{'标题':<15} {response.get('title', '')}")

        # 文档类型
        doc_type = response.get("document_type")
        if isinstance(doc_type, dict):
            print(f"{'文档类型':<15} {doc_type.get('name', '未设置')}")
        elif isinstance(doc_type, int):
            print(f"{'文档类型':<15} ID: {doc_type}")
        else:
            print(f"{'文档类型':<15} 未设置")

        # 通信方
        correspondent = response.get("correspondent")
        if correspondent:
            if isinstance(correspondent, dict):
                print(f"{'通信方':<15} {correspondent.get('name', '')}")
            else:
                print(f"{'通信方':<15} ID: {correspondent}")

        # 标签
        tags = response.get("tags", [])
        if tags:
            tag_names = extract_tag_names(tags)
            print(f"{'标签':<15} {', '.join(tag_names)}")

        # 日期
        created = response.get("created")
        if created:
            print(f"{'创建时间':<15} {created}")

        modified = response.get("modified")
        if modified:
            print(f"{'修改时间':<15} {modified}")

        # ASN (Archive Serial Number)
        asn = response.get("archive_serial_number")
        if asn:
            print(f"{'ASN':<15} {asn}")

        # 内容
        if show_content:
            content = response.get("content", "")
            if content:
                print(f"\n📝 OCR 内容:\n")
                print(content[:1000])  # 限制显示长度
                if len(content) > 1000:
                    print(f"\n... (还有 {len(content) - 1000} 字符)")
            else:
                print("\n📝 无 OCR 内容")

    except PaperlessError as e:
        print(f"❌ 获取文档失败: {e}", file=sys.stderr)
        sys.exit(1)


def download_document(client: PaperlessClient, doc_id: int, output: Optional[str] = None) -> None:
    """
    下载文档

    Args:
        client: Paperless 客户端
        doc_id: 文档 ID
        output: 输出文件路径（默认为当前目录）
    """
    try:
        # 先获取文档信息
        doc_info = client.get(f"/api/documents/{doc_id}/")
        title = doc_info.get("title", f"document_{doc_id}")
        filename = doc_info.get("archive_filename", f"{title}.pdf")

        # 确定输出路径
        if output:
            output_path = Path(output)
            if output_path.is_dir():
                output_path = output_path / filename
        else:
            output_path = Path(filename)

        # 下载文档
        print(f"📥 正在下载文档...")
        url = f"/api/documents/{doc_id}/download/"

        # 使用原始请求下载文件
        import requests
        response = requests.get(
            f"{client.url}{url}",
            headers={"Authorization": client.headers["Authorization"]},
            timeout=client.timeout
        )
        response.raise_for_status()

        # 保存文件
        output_path.write_bytes(response.content)

        print(f"✅ 下载成功")
        print(f"   文件: {output_path}")
        print(f"   大小: {len(response.content)} 字节")

    except PaperlessError as e:
        print(f"❌ 下载失败: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ 下载失败: {e}", file=sys.stderr)
        sys.exit(1)


def update_document(
    client: PaperlessClient,
    doc_id: int,
    title: Optional[str] = None,
    tag: Optional[str] = None,
    add_tag: Optional[str] = None,
    remove_tag: Optional[str] = None,
    document_type: Optional[str] = None,
    correspondent: Optional[str] = None
) -> None:
    """
    更新文档元数据

    Args:
        client: Paperless 客户端
        doc_id: 文档 ID
        title: 新标题
        tag: 替换所有标签（逗号分隔）
        add_tag: 添加标签（逗号分隔）
        remove_tag: 移除标签（逗号分隔）
        document_type: 文档类型
        correspondent: 通信方
    """
    try:
        # 先获取当前文档信息
        doc_info = client.get(f"/api/documents/{doc_id}/")

        # 构建更新数据
        data = {}

        if title:
            data["title"] = title

        # 处理标签
        if tag:
            # 替换所有标签
            tag_ids = parse_tags(client, tag)
            data["tags"] = tag_ids

        elif add_tag or remove_tag:
            # 增量更新标签
            current_tags = doc_info.get("tags", [])
            current_tag_ids = extract_tag_ids(current_tags)

            if add_tag:
                add_tag_ids = parse_tags(client, add_tag)
                current_tag_ids.extend(add_tag_ids)

            if remove_tag:
                remove_tag_ids = parse_tags(client, remove_tag)
                current_tag_ids = [tid for tid in current_tag_ids if tid not in remove_tag_ids]

            data["tags"] = list(set(current_tag_ids))  # 去重

        # 处理文档类型
        if document_type:
            type_id = parse_document_type(client, document_type)
            if type_id:
                data["document_type"] = type_id

        # 处理通信方
        if correspondent:
            correspondent_id = parse_correspondent(client, correspondent)
            if correspondent_id:
                data["correspondent"] = correspondent_id

        if not data:
            print("⚠️  没有提供任何更新内容")
            sys.exit(1)

        # 更新文档
        response = client.patch(f"/api/documents/{doc_id}/", data=data)

        print(f"✅ 文档更新成功")
        print(f"   ID: {doc_id}")
        print(f"   标题: {response.get('title', '')}")

        # 显示更新的标签
        if "tags" in data or add_tag or remove_tag:
            tags = response.get("tags", [])
            if tags:
                tag_names = extract_tag_names(tags)
                print(f"   标签: {', '.join(tag_names)}")

    except PaperlessError as e:
        print(f"❌ 更新文档失败: {e}", file=sys.stderr)
        sys.exit(1)


def delete_document(client: PaperlessClient, doc_id: int, permanent: bool = False) -> None:
    """
    删除文档

    Args:
        client: Paperless 客户端
        doc_id: 文档 ID
        permanent: 是否永久删除
    """
    try:
        # 先获取文档信息
        doc_info = client.get(f"/api/documents/{doc_id}/")
        title = doc_info.get("title", "未知")

        if permanent:
            # 永久删除
            client.delete(f"/api/documents/{doc_id}/")
            print(f"✅ 文档已永久删除")
        else:
            # 移至回收站
            # Paperless-NGX 使用 DELETE 请求移至回收站
            client.delete(f"/api/documents/{doc_id}/")
            print(f"✅ 文档已移至回收站")

        print(f"   ID: {doc_id}")
        print(f"   标题: {title}")

    except PaperlessError as e:
        print(f"❌ 删除文档失败: {e}", file=sys.stderr)
        sys.exit(1)


def parse_tags(client: PaperlessClient, tag_spec: str) -> List[int]:
    """
    解析标签规范并返回标签 ID 列表

    Args:
        client: Paperless 客户端
        tag_spec: 标签规范（逗号分隔的名称或 ID）

    Returns:
        标签 ID 列表
    """
    tag_ids = []
    tags = tag_spec.split(",")

    for tag in tags:
        tag = tag.strip()

        if not tag:
            continue

        # 尝试解析为数字（ID）
        try:
            tag_id = int(tag)
            tag_ids.append(tag_id)
            continue
        except ValueError:
            pass

        # 尝试按名称查找
        try:
            response = client.get("/api/tags/", params={"query": tag})
            results = response.get("results", [])

            for result in results:
                if result.get("name") == tag:
                    tag_ids.append(result["id"])
                    break
            else:
                print(f"⚠️  未找到标签: {tag}", file=sys.stderr)

        except PaperlessError as e:
            print(f"⚠️  查找标签失败 ({tag}): {e}", file=sys.stderr)

    return tag_ids


def parse_document_type(client: PaperlessClient, type_spec: str) -> Optional[int]:
    """
    解析文档类型规范并返回类型 ID

    Args:
        client: Paperless 客户端
        type_spec: 文档类型名称或 ID

    Returns:
        文档类型 ID，如果未找到返回 None
    """
    # 尝试解析为数字（ID）
    try:
        return int(type_spec)
    except ValueError:
        pass

    # 尝试按名称查找
    try:
        response = client.get("/api/document_types/", params={"query": type_spec})
        results = response.get("results", [])

        for result in results:
            if result.get("name") == type_spec:
                return result["id"]

        print(f"⚠️  未找到文档类型: {type_spec}", file=sys.stderr)
        return None

    except PaperlessError as e:
        print(f"⚠️  查找文档类型失败 ({type_spec}): {e}", file=sys.stderr)
        return None


def parse_correspondent(client: PaperlessClient, correspondent_spec: str) -> Optional[int]:
    """
    解析通信方规范并返回通信方 ID

    Args:
        client: Paperless 客户端
        correspondent_spec: 通信方名称或 ID

    Returns:
        通信方 ID，如果未找到返回 None
    """
    # 尝试解析为数字（ID）
    try:
        return int(correspondent_spec)
    except ValueError:
        pass

    # 尝试按名称查找
    try:
        response = client.get("/api/correspondents/", params={"query": correspondent_spec})
        results = response.get("results", [])

        for result in results:
            if result.get("name") == correspondent_spec:
                return result["id"]

        print(f"⚠️  未找到通信方: {correspondent_spec}", file=sys.stderr)
        return None

    except PaperlessError as e:
        print(f"⚠️  查找通信方失败 ({correspondent_spec}): {e}", file=sys.stderr)
        return None


def main():
    parser = argparse.ArgumentParser(
        description="Paperless-NGX 文档操作工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 查看文档详情
  python3 documents.py --get 123

  # 查看 OCR 内容
  python3 documents.py --get 123 --content

  # 下载文档
  python3 documents.py --download 123 --output ~/Downloads/

  # 更新标题
  python3 documents.py --update 123 --title "新标题"

  # 替换所有标签
  python3 documents.py --update 123 --tag "已审核,2024"

  # 添加标签
  python3 documents.py --update 123 --add-tag "已归档"

  # 移除标签
  python3 documents.py --update 123 --remove-tag "待处理"

  # 设置文档类型
  python3 documents.py --update 123 --type "Invoice"

  # 删除文档（移至回收站）
  python3 documents.py --delete 123

  # 永久删除
  python3 documents.py --delete 123 --permanent
        """
    )

    # 操作选项
    action_group = parser.add_mutually_exclusive_group(required=True)
    action_group.add_argument("--get", type=int, metavar="ID", help="获取文档详情")
    action_group.add_argument("--download", type=int, metavar="ID", help="下载文档")
    action_group.add_argument("--update", type=int, metavar="ID", help="更新文档")
    action_group.add_argument("--delete", type=int, metavar="ID", help="删除文档")

    # 选项
    parser.add_argument("--content", action="store_true", help="显示 OCR 内容")
    parser.add_argument("--output", metavar="PATH", help="输出文件/目录路径")
    parser.add_argument("--title", metavar="TITLE", help="文档标题")
    parser.add_argument("--tag", metavar="TAGS", help="替换所有标签（逗号分隔）")
    parser.add_argument("--add-tag", metavar="TAGS", help="添加标签（逗号分隔）")
    parser.add_argument("--remove-tag", metavar="TAGS", help="移除标签（逗号分隔）")
    parser.add_argument("--type", metavar="TYPE", dest="document_type", help="文档类型")
    parser.add_argument("--correspondent", metavar="NAME", help="通信方")
    parser.add_argument("--permanent", action="store_true", help="永久删除")
    parser.add_argument("--json", action="store_true", help="JSON 格式输出")

    args = parser.parse_args()

    # 创建客户端
    try:
        client = PaperlessClient()
    except PaperlessError as e:
        print(f"❌ 初始化失败: {e}", file=sys.stderr)
        sys.exit(1)

    # 执行操作
    if args.get:
        get_document(client, args.get, show_content=args.content, output_format="json" if args.json else "table")

    elif args.download:
        download_document(client, args.download, output=args.output)

    elif args.update:
        update_document(
            client,
            doc_id=args.update,
            title=args.title,
            tag=args.tag,
            add_tag=args.add_tag,
            remove_tag=args.remove_tag,
            document_type=args.document_type,
            correspondent=args.correspondent
        )

    elif args.delete:
        delete_document(client, args.delete, permanent=args.permanent)


if __name__ == "__main__":
    main()
