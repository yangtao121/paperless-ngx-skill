# Paperless-NGX Skill 配置指南

## 📋 环境变量配置

### 必需配置

```bash
# Paperless-NGX 实例地址
export PAPERLESS_URL="http://your-paperless-url:8000"

# API Token（从 Paperless-NGX 设置中获取）
export PAPERLESS_TOKEN="your-api-token-here"
```

### 可选配置

```bash
# 默认文档类型
export PAPERLESS_DEFAULT_TYPE="Document"

# 默认标签
export PAPERLESS_DEFAULT_TAGS="inbox,unsorted"
```

---

## 🚀 配置方法

### 方法一：临时配置

```bash
# 在当前终端会话中设置
export PAPERLESS_URL="http://your-paperless-url:8000"
export PAPERLESS_TOKEN="your-api-token-here"
```

### 方法二：永久配置

```bash
# 添加到 shell 配置文件
echo 'export PAPERLESS_URL="http://your-paperless-url:8000"' >> ~/.zshrc
echo 'export PAPERLESS_TOKEN="your-api-token-here"' >> ~/.zshrc

# 重新加载配置
source ~/.zshrc
```

### 方法三：使用 .env 文件

```bash
# 在 skill 目录创建 .env 文件
cat > .env << EOF
PAPERLESS_URL=http://your-paperless-url:8000
PAPERLESS_TOKEN=your-api-token-here
EOF
```

---

## 📚 常用命令

### 搜索文档

```bash
# 全文搜索
python3 scripts/search.py --query "论文"

# 按标签搜索
python3 scripts/search.py --tag "研究"

# 组合搜索
python3 scripts/search.py --query "AI" --tag "2024" --limit 10
```

### 上传文档

```bash
# 基础上传
python3 scripts/upload.py document.pdf

# 带元数据上传
python3 scripts/upload.py document.pdf \
  --title "论文标题" \
  --tag "研究,AI" \
  --type "Document"
```

---

## ⚠️ 安全提示

1. **Token 安全**:
   - 不要将 API Token 提交到公开仓库
   - 使用 `.env` 文件时确保已添加到 `.gitignore`
   - 定期更换 Token

2. **网络安全**:
   - 如果使用 HTTPS，确保证书有效
   - 不要将 Paperless-NGX 端口暴露到公网
   - 使用强密码和双因素认证

---

## 🎯 下一步

1. 📖 阅读 `SKILL.md` 了解完整功能
2. 🚀 使用 `QUICKSTART.md` 快速上手
3. 🔍 尝试搜索现有文档
4. 📤 上传测试文档验证功能
