# Paperless-NGX Skill for OpenClaw

📄 **智能文档管理** - 通过自然语言指令管理 Paperless-NGX 文档系统

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-Skill-blue)](https://github.com/openclaw/openclaw)

## ✨ 功能特性

- ✅ **文档上传** - 支持单个文档上传，自动 OCR 识别
- ✅ **智能搜索** - 全文搜索、标签过滤、日期范围查询
- ✅ **标签管理** - 创建、查看、更新、删除标签
- ✅ **文档操作** - 查看、下载、更新、删除文档
- ✅ **批量操作** - 批量添加标签、删除、更新文档类型
- ✅ **导出功能** - 导出为 CSV、JSON、Markdown 格式
- ✅ **JSON 输出** - 支持 JSON 格式输出，便于脚本集成
- 🎯 **OpenClaw 集成** - 可作为 OpenClaw Skill 使用

> **完整功能**: 所有核心功能已完成开发，可直接使用！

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
python3 scripts/upload.py ~/Downloads/invoice.pdf --title "2024-01 发票"

# 搜索文档
python3 scripts/search.py --query "发票" --limit 10

# 按日期搜索
python3 scripts/search.py --created-after "2024-01-01"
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
python3 scripts/search.py --tag "标签ID或名称"

# 按日期范围搜索
python3 scripts/search.py --created-after "2024-01-01" --created-before "2024-12-31"

# 组合搜索
python3 scripts/search.py --query "发票" --tag "2024" --limit 10
```

## 📂 项目结构

```
paperless-ngx-skill/
├── SKILL.md              # 完整技能文档
├── README.md             # 项目说明
├── QUICKSTART.md         # 快速开始指南
├── CONFIG.md             # 配置说明
├── LICENSE               # MIT 许可证
├── .gitignore            # Git 忽略规则
├── scripts/              # 核心脚本
│   ├── paperless_client.py   # API 客户端（核心）
│   ├── upload.py             # 文档上传脚本
│   └── search.py             # 文档搜索脚本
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
import os

# 创建客户端
client = PaperlessClient(
    url=os.getenv("PAPERLESS_URL"),
    token=os.getenv("PAPERLESS_TOKEN")
)

# 搜索文档
response = client.get("/api/documents/", params={"query": "发票"})
count = response.get("count", 0)
results = response.get("results", [])

# 上传文档
with open("document.pdf", "rb") as f:
    response = client.post(
        "/api/documents/post_document/",
        data={"title": "发票"},
        files={"document": ("document.pdf", f)}
    )
    task_id = response  # 返回任务 ID（字符串）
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
