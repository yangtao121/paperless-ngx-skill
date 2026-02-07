# Paperless-NGX Skill for OpenClaw

📄 **智能文档管理** - 通过自然语言指令管理 Paperless-NGX 文档系统

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-Skill-blue)](https://github.com/openclaw/openclaw)

## ✨ 功能特性

- 📤 **文档上传** - 支持单个/批量上传，自动 OCR 识别
- 🔍 **智能搜索** - 全文搜索、标签过滤、日期范围查询
- 🏷️ **标签管理** - 创建、编辑、删除标签
- 📄 **文档操作** - 查看、下载、更新、删除文档
- 📋 **批量操作** - 批量添加标签、删除、更新元数据
- 🎯 **自然语言** - 通过对话方式管理文档

## 🚀 快速开始

### 1. 安装依赖

```bash
# macOS
brew install python3 curl jq

# 安装 Python 依赖
pip3 install requests
```

### 2. 配置环境变量

```bash
# 设置 Paperless-NGX 实例地址
export PAPERLESS_URL="http://your-paperless-url:8000"

# 设置 API Token（从 Paperless-NGX 设置中获取）
export PAPERLESS_TOKEN="your-api-token-here"
```

### 3. 使用示例

```bash
# 上传文档
python3 scripts/upload.py ~/Downloads/invoice.pdf --title "2024-01 发票" --tag "发票"

# 搜索文档
python3 scripts/search.py --query "发票"

# 查看文档详情
python3 scripts/documents.py --get 123
```

## 📖 详细文档

- **[完整功能文档](SKILL.md)** - 所有命令和功能说明
- **[快速开始指南](QUICKSTART.md)** - 快速上手教程
- **[配置指南](CONFIG.md)** - 详细配置说明

## 🎯 主要命令

### 文档上传

```bash
# 基础上传
python3 scripts/upload.py document.pdf

# 带元数据上传
python3 scripts/upload.py document.pdf \
  --title "文档标题" \
  --tag "标签1,标签2" \
  --type "Document"
```

### 文档搜索

```bash
# 全文搜索
python3 scripts/search.py --query "关键词"

# 按标签搜索
python3 scripts/search.py --tag "发票"

# 组合搜索
python3 scripts/search.py --query "发票" --tag "2024" --limit 10
```

### 标签管理

```bash
# 列出所有标签
python3 scripts/tags.py --list

# 创建标签
python3 scripts/tags.py --create "重要" --color "#ff0000"
```

## 📂 项目结构

```
paperless-ngx-skill/
├── SKILL.md              # 完整技能文档
├── README.md             # 项目说明
├── QUICKSTART.md         # 快速开始指南
├── CONFIG.md             # 配置说明
├── scripts/              # 核心脚本
│   ├── paperless_client.py   # API 客户端
│   ├── upload.py             # 上传脚本
│   ├── search.py             # 搜索脚本
│   ├── documents.py          # 文档操作
│   └── tags.py               # 标签管理
└── assets/               # 资源文件
```

## ⚠️ 安全提示

1. **不要提交敏感信息**:
   - API Token 应该存储在环境变量或 `.env` 文件中
   - `.env` 文件已添加到 `.gitignore`
   - 不要将 `local.md` 或其他包含凭证的文件提交到公开仓库

2. **网络安全**:
   - 如果使用 HTTPS，确保证书有效
   - 不要将 Paperless-NGX 端口暴露到公网
   - 使用强密码和双因素认证

## 🔧 配置 OpenClaw

将此 skill 添加到 OpenClaw 配置文件 `~/.openclaw/openclaw.json`:

```json
{
  "skills": [
    "/path/to/paperless-ngx-skill"
  ]
}
```

## 📝 开发说明

### API 客户端

所有 API 交互都通过 `scripts/paperless_client.py` 进行：

```python
from paperless_client import PaperlessClient

client = PaperlessClient(
    url=os.getenv("PAPERLESS_URL"),
    token=os.getenv("PAPERLESS_TOKEN")
)

# 搜索文档
results = client.search_documents("发票")

# 上传文档
doc = client.upload_document("invoice.pdf", title="发票")
```

### 环境变量

- `PAPERLESS_URL` - Paperless-NGX 实例地址
- `PAPERLESS_TOKEN` - API Token（必需）
- `PAPERLESS_DEFAULT_TYPE` - 默认文档类型（可选）
- `PAPERLESS_DEFAULT_TAGS` - 默认标签（可选）

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🔗 相关链接

- [Paperless-NGX 官方文档](https://docs.paperless-ngx.com/)
- [OpenClaw 项目](https://github.com/openclaw/openclaw)
- [Paperless-NGX API 文档](https://docs.paperless-ngx.com/api.html)

---

**Made with ❤️ for OpenClaw**
