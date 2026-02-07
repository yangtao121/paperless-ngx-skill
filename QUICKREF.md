# Paperless-NGX Skill 快速参考

> 🚀 快速查找常用命令

## 📤 文档上传

```bash
# 基础上传
python3 scripts/upload.py document.pdf

# 带标题和标签
python3 scripts/upload.py document.pdf --title "发票 2024" --tag "发票,2024"

# 完整元数据
python3 scripts/upload.py document.pdf \
  --title "Office Supplies Invoice" \
  --tag "expense,office" \
  --type "Receipt" \
  --correspondent "Amazon"
```

## 🔍 文档搜索

```bash
# 全文搜索
python3 scripts/search.py --query "发票"

# 按标签搜索
python3 scripts/search.py --tag "发票,2024"

# 按日期范围搜索
python3 scripts/search.py --created-after "2024-01-01" --created-before "2024-12-31"

# 组合搜索
python3 scripts/search.py --query "rent" --tag "2024" --type "Receipt"

# JSON 输出（用于脚本）
python3 scripts/search.py --query "发票" --json
```

## 🏷️ 标签管理

```bash
# 列出所有标签
python3 scripts/tags.py --list

# 创建新标签
python3 scripts/tags.py --create "重要文档" --color "#ff0000"

# 创建带匹配规则的标签
python3 scripts/tags.py --create "发票" --color "#00ff00" --match "invoice"

# 更新标签
python3 scripts/tags.py --update 5 --name "已审核" --color "#00ff00"

# 删除标签
python3 scripts/tags.py --delete 5
```

## 📄 文档操作

```bash
# 查看文档详情
python3 scripts/documents.py --get 123

# 查看 OCR 内容
python3 scripts/documents.py --get 123 --content

# 下载文档
python3 scripts/documents.py --download 123 --output ~/Downloads/

# 更新标题
python3 scripts/documents.py --update 123 --title "新标题"

# 替换所有标签
python3 scripts/documents.py --update 123 --tag "已审核,2024"

# 添加标签
python3 scripts/documents.py --update 123 --add-tag "已归档"

# 移除标签
python3 scripts/documents.py --update 123 --remove-tag "待处理"

# 设置文档类型
python3 scripts/documents.py --update 123 --type "Invoice"

# 删除文档（移至回收站）
python3 scripts/documents.py --delete 123

# 永久删除
python3 scripts/documents.py --delete 123 --permanent
```

## 📋 批量操作

```bash
# 批量添加标签
python3 scripts/bulk.py --add-tag "123,456,789" --tag "已审核"

# 批量移除标签
python3 scripts/bulk.py --remove-tag "123,456,789" --tag "待处理"

# 批量设置文档类型
python3 scripts/bulk.py --set-type "123,456,789" --type "Invoice"

# 批量设置通信方
python3 scripts/bulk.py --set-correspondent "123,456,789" --correspondent "Amazon"

# 批量删除（移至回收站）
python3 scripts/bulk.py --delete "123,456,789"

# 批量永久删除
python3 scripts/bulk.py --delete "123,456,789" --permanent

# 从搜索结果批量操作
python3 scripts/bulk.py --add-tag "$(python3 search.py --query "发票" --json | jq -r '.[].id | join(",")')" --tag "2024"
```

## 📤 导出功能

```bash
# 导出所有文档为 CSV
python3 scripts/export.py --format csv --output documents.csv

# 导出所有文档为 JSON
python3 scripts/export.py --format json --output documents.json

# 导出为 Markdown（人类可读）
python3 scripts/export.py --format markdown --output docs.md

# 导出特定标签的文档
python3 scripts/export.py --tag "发票" --format csv --output invoices.csv

# 导出特定日期范围的文档
python3 scripts/export.py --created-after "2024-01-01" --format json --output 2024_docs.json
```

## 🔧 常用工作流

### 发票处理流程

```bash
# 1. 上传发票
DOC_ID=$(python3 scripts/upload.py invoice.pdf --title "2024-01 发票" --tag "待处理" --json | jq -r '.id')

# 2. 查看 OCR 提取的内容
python3 scripts/documents.py --get $DOC_ID --content

# 3. 更新标签
python3 scripts/documents.py --update $DOC_ID --tag "已审核,已归档"
```

### 批量导入和整理

```bash
# 1. 批量上传
for file in ~/Downloads/*.pdf; do
  python3 scripts/upload.py "$file" --tag "待分类"
done

# 2. 查看待分类文档
python3 scripts/search.py --tag "待分类"

# 3. 逐个处理并分类
python3 scripts/documents.py --update 123 --tag "发票,2024" --type "Invoice"
```

### 月度文档归档

```bash
# 1. 查找本月文档
python3 scripts/search.py --created-after "2024-01-01" --created-before "2024-01-31"

# 2. 批量添加月度标签
python3 scripts/bulk.py --add-tag "$(python3 scripts/search.py --created-after "2024-01-01" --created-before "2024-01-31" --json | jq -r '.[].id | join(",")')" --tag "2024-01"

# 3. 导出月度报告
python3 scripts/export.py --created-after "2024-01-01" --created-before "2024-01-31" --format csv --output 2024-01.csv
```

## 🆘 故障排查

### 认证错误

```bash
❌ Error: 401 Unauthorized
解决：检查 API Token 是否正确
# 本地部署用户，使用 local.md 中的配置
source <(cat /Users/yangtao/.openclaw/workspace/skills/paperless-ngx/local.md | grep export)
```

### 网络错误

```bash
❌ Error: Connection refused
解决：确认 Paperless-NGX 服务正在运行
# 测试本地实例
curl http://192.168.5.54:8000/api/
```

### 验证安装

```bash
# 运行功能验证脚本
python3 verify_features.py
```

## 📚 完整文档

- **[SKILL.md](SKILL.md)** - 完整技能文档
- **[README.md](README.md)** - 项目说明
- **[CHANGELOG.md](CHANGELOG.md)** - 版本历史

---

**提示**: 所有脚本都支持 `--help` 参数查看详细帮助
