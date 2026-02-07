#!/usr/bin/env python3
"""
Paperless-NGX 文档上传脚本
上传文档到 Paperless-NGX 系统，支持元数据设置
"""

import os
import sys
import argparse
from pathlib import Path
from typing import Optional

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paperless_client import PaperlessClient, PaperlessError


def upload_document(
    client: PaperlessClient,
    file_path: str,
    title: Optional[str] = None,
    tags: Optional[str] = None,
    document_type: Optional[str] = None,
    correspondent: Optional[str] = None,
    created: Optional[str] = None,
    json_output: bool = False
) -> dict:
    """
    上传文档到 Paperless-NGX

    Args:
        client: PaperlessClient 实例
        file_path: 文件路径
        title: 文档标题
        tags: 标签（逗号分隔）
        document_type: 文档类型
        correspondent: 通信人
        created: 创建日期
        json_output: 是否输出 JSON

    Returns:
        上传结果
    """
    # 检查文件是否存在
    file_path = Path(file_path)
    if not file_path.exists():
        raise PaperlessError(f"❌ 文件不存在: {file_path}")

    if not file_path.is_file():
        raise PaperlessError(f"❌ 不是文件: {file_path}")

    # 获取文件大小
    file_size = file_path.stat().st_size
    size_mb = file_size / (1024 * 1024)

    # 文件大小警告
    if size_mb > 100:
        print(f"⚠️  警告: 文件较大 ({size_mb:.1f}MB)，上传可能需要较长时间")

    # 准备上传数据
    data = {}
    files = {"document": (file_path.name, open(file_path, "rb"))}

    # 设置标题
    if title:
        data["title"] = title
    else:
        # 使用文件名作为标题（去掉扩展名）
        data["title"] = file_path.stem

    # 设置标签
    if tags:
        # 解析标签（支持名称或 ID）
        tag_list = [t.strip() for t in tags.split(",")]
        # 先尝试获取标签 ID
        tag_ids = []
        for tag in tag_list:
            try:
                # 如果是数字，直接作为 ID
                tag_id = int(tag)
                tag_ids.append(tag_id)
            except ValueError:
                # 如果是名称，查找标签 ID
                try:
                    tags_response = client.get("/api/tags/")
                    tag_obj = next(
                        (t for t in tags_response.get("results", []) if t["name"] == tag),
                        None
                    )
                    if tag_obj:
                        tag_ids.append(tag_obj["id"])
                    else:
                        print(f"⚠️  标签不存在: {tag}")
                except Exception as e:
                    print(f"⚠️  无法查找标签: {tag}")
        if tag_ids:
            data["tags"] = tag_ids

    # 设置文档类型
    if document_type:
        try:
            # 尝试作为 ID
            data["document_type"] = int(document_type)
        except ValueError:
            # 作为名称查找
            try:
                types_response = client.get("/api/document_types/")
                type_obj = next(
                    (t for t in types_response.get("results", []) if t["name"] == document_type),
                    None
                )
                if type_obj:
                    data["document_type"] = type_obj["id"]
                else:
                    print(f"⚠️  文档类型不存在: {document_type}")
            except Exception as e:
                print(f"⚠️  无法查找文档类型: {document_type}")

    # 设置通信人
    if correspondent:
        try:
            # 尝试作为 ID
            data["correspondent"] = int(correspondent)
        except ValueError:
            # 作为名称查找
            try:
                corr_response = client.get("/api/correspondents/")
                corr_obj = next(
                    (c for c in corr_response.get("results", []) if c["name"] == correspondent),
                    None
                )
                if corr_obj:
                    data["correspondent"] = corr_obj["id"]
                else:
                    print(f"⚠️  通信人不存在: {correspondent}")
            except Exception as e:
                print(f"⚠️  无法查找通信人: {correspondent}")

    # 设置创建日期
    if created:
        data["created"] = created

    # 发送上传请求
    print(f"📤 正在上传: {file_path.name} ({size_mb:.1f}MB)")

    try:
        response = client.post(
            "/api/documents/post_document/",
            data=data,
            files=files
        )

        # 关闭文件
        files["document"][1].close()

        # 检查响应
        # Paperless API 可能返回字符串 (UUID) 或包含 task_id 的字典
        if isinstance(response, str):
            task_id = response
        elif isinstance(response, dict) and "task_id" in response:
            task_id = response["task_id"]
        else:
            raise PaperlessError(f"❌ 上传失败：未收到任务 ID (响应类型: {type(response)})")

        if json_output:
            return {"task_id": task_id, "status": "pending"}
        else:
            print(f"✅ 上传成功！")
            print(f"   任务 ID: {task_id}")
            print(f"   提示: 使用以下命令检查处理状态:")
            print(f"   curl -s '{client.url}/api/tasks/?task_id={task_id}' \\")
            print(f"     -H 'Authorization: Token {client.token}' | jq")
            return {"task_id": task_id, "status": "pending"}

    except PaperlessError as e:
        files["document"][1].close()
        raise e


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="上传文档到 Paperless-NGX",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 基础上传
  %(prog)s document.pdf

  # 带标题和标签
  %(prog)s invoice.pdf --title "2024-01 发票" --tag "发票,2024"

  # 完整元数据
  %(prog)s file.pdf --title "合同" --tag "重要" --type "Contract" --correspondent "供应商A"

  # 批量上传
  %(prog)s *.pdf --tag "批量导入"
        """
    )

    parser.add_argument("file", help="要上传的文件路径")
    parser.add_argument("--title", "-t", help="文档标题")
    parser.add_argument("--tag", "-g", help="标签（逗号分隔，如: 标签1,标签2）")
    parser.add_argument("--type", "-y", help="文档类型（名称或 ID）")
    parser.add_argument("--correspondent", "-c", help="通信人（名称或 ID）")
    parser.add_argument("--created", "-d", help="创建日期（YYYY-MM-DD 或 ISO 格式）")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")

    args = parser.parse_args()

    # 创建客户端
    try:
        client = PaperlessClient()
    except PaperlessError as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)

    # 上传文档
    try:
        result = upload_document(
            client=client,
            file_path=args.file,
            title=args.title,
            tags=args.tag,
            document_type=args.type,
            correspondent=args.correspondent,
            created=args.created,
            json_output=args.json
        )

        if args.json:
            import json
            print(json.dumps(result, ensure_ascii=False, indent=2))

        sys.exit(0)

    except PaperlessError as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n⚠️  上传已取消", file=sys.stderr)
        sys.exit(130)


if __name__ == "__main__":
    main()
