# 更新日志

## [1.1.0] - 2026-02-07

### ✨ 新增功能

#### 🏷️ 标签管理 (`scripts/tags.py`)
- ✅ 列出所有标签（表格/JSON 格式）
- ✅ 创建新标签（支持颜色、匹配规则）
- ✅ 更新标签（名称、颜色、匹配规则）
- ✅ 删除标签
- ✅ 支持多种匹配算法：auto, anyWord, allWords, exactMatch, regex, fuzzyWord, hasAnyTag

**使用示例：**
```bash
# 列出所有标签
python3 scripts/tags.py --list

# 创建带颜色的标签
python3 scripts/tags.py --create "重要文档" --color "#ff0000"

# 创建带匹配规则的标签
python3 scripts/tags.py --create "发票" --match "invoice" --matching_algorithm auto

# 更新标签
python3 scripts/tags.py --update 5 --name "已审核" --color "#00ff00"

# 删除标签
python3 scripts/tags.py --delete 5
```

#### 📄 文档操作 (`scripts/documents.py`)
- ✅ 查看文档详情（表格/JSON 格式）
- ✅ 显示 OCR 内容
- ✅ 下载文档（支持自定义输出路径）
- ✅ 更新文档元数据（标题、标签、类型、通信方）
- ✅ 增量标签管理（添加/移除标签）
- ✅ 删除文档（移至回收站/永久删除）

**使用示例：**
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

#### 📋 批量操作 (`scripts/bulk.py`)
- ✅ 批量添加标签
- ✅ 批量移除标签
- ✅ 批量设置文档类型
- ✅ 批量设置通信方
- ✅ 批量删除（移至回收站/永久删除）
- ✅ 支持从搜索结果批量操作

**使用示例：**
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

#### 📤 导出功能 (`scripts/export.py`)
- ✅ 导出为 CSV 格式
- ✅ 导出为 JSON 格式
- ✅ 导出为 Markdown 格式（人类可读）
- ✅ 支持搜索过滤（标签、类型、日期范围）
- ✅ 支持限制导出数量

**使用示例：**
```bash
# 导出所有文档为 CSV
python3 scripts/export.py --format csv --output documents.csv

# 导出所有文档为 JSON
python3 scripts/export.py --format json --output documents.json

# 导出特定标签的文档
python3 scripts/export.py --tag "发票" --format csv --output invoices.csv

# 导出特定日期范围的文档
python3 scripts/export.py --created-after "2024-01-01" --format json --output 2024_docs.json

# 导出为 Markdown（人类可读）
python3 scripts/export.py --format markdown --output docs.md
```

### 🔧 改进

- ✅ 统一错误处理和用户反馈
- ✅ 所有脚本支持 JSON 格式输出
- ✅ 增强的命令行参数解析
- ✅ 更详细的帮助文档和示例
- ✅ 添加功能验证脚本 (`verify_features.py`)

### 📝 文档

- ✅ 更新 README.md，标记所有功能为已完成
- ✅ 添加 CHANGELOG.md 记录版本历史
- ✅ 完善每个脚本的使用示例

### 🐛 已知问题

- Paperless-NGX 服务未运行时无法测试 API 连接
- 需要手动设置环境变量（PAPERLESS_URL 和 PAPERLESS_TOKEN）

### 🔄 升级说明

从 1.0.0 升级到 1.1.0：

1. 拉取最新代码
2. 无需额外配置，直接使用新功能
3. 所有新脚本已添加可执行权限

```bash
# 验证安装
python3 verify_features.py

# 测试新功能
python3 scripts/tags.py --list
```

---

## [1.0.0] - 2026-02-05

### 初始版本

#### ✨ 核心功能

- 📤 文档上传 (`scripts/upload.py`)
- 🔍 文档搜索 (`scripts/search.py`)
- 📡 API 客户端 (`scripts/paperless_client.py`)

#### 📖 文档

- SKILL.md - 完整技能文档
- README.md - 项目说明
- QUICKSTART.md - 快速开始指南
- CONFIG.md - 配置说明
