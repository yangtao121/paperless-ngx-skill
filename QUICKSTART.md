# Paperless-NGX Skill 快速使用指南

## 🎯 五分钟快速上手

### 第一步：配置环境

```bash
# 复制环境变量模板
cp /Users/yangtao/.openclaw/workspace/skills/paperless-ngx/.env.example ~/.paperless-env

# 编辑并添加你的配置
export PAPERLESS_URL="http://PAPERLESS_HOST:8000"
export PAPERLESS_TOKEN="从 Paperless-NGX 设置中获取的 Token"
```

### 第二步：获取 API Token

1. 打开 Paperless-NGX 网页界面
2. 进入：设置 → 设置 → Token
3. 点击"创建新 Token"
4. 复制生成的 Token 到环境变量

### 第三步：测试连接

```bash
cd /Users/yangtao/.openclaw/workspace/skills/paperless-ngx

# 测试搜索功能
python3 scripts/search.py --query "test" --limit 5
```

如果返回文档列表，说明配置成功！

---

## 📤 常用操作示例

### 上传单个文档

```bash
# 基础上传
python3 scripts/upload.py ~/Downloads/invoice.pdf

# 带标题和标签
python3 scripts/upload.py ~/Downloads/invoice.pdf \
  --title "2024-01 亚马逊发票" \
  --tag "发票,2024,购物"
```

### 搜索文档

```bash
# 全文搜索
python3 scripts/search.py --query "发票"

# 按标签搜索
python3 scripts/search.py --tag "发票,2024"

# 组合搜索
python3 scripts/search.py --query "亚马逊" --tag "2024" --limit 10
```

### 批量操作

```bash
# 批量上传
for file in ~/Downloads/*.pdf; do
  python3 scripts/upload.py "$file" --tag "待分类"
done

# 查看所有待分类文档
python3 scripts/search.py --tag "待分类"
```

---

## 🔧 在 OpenClaw 中使用

在 OpenClaw 对话中，你可以直接使用自然语言操作：

```
你: 上传 ~/Downloads/receipt.pdf 到 Paperless，标记为发票
你: 搜索所有 2024 年的发票
你: 找到标题包含"合同"的文档
你: 给文档 123 添加"已审核"标签
```

OpenClaw 会自动调用相应的脚本执行操作。

---

## 📚 更多帮助

- **完整文档**: 查看 `SKILL.md`
- **API 参考**: 查看 `references/api-endpoints.md`
- **错误处理**: 查看 `references/error-codes.md`
- **测试报告**: 查看 `SKILL_TEST_REPORT.md`

---

## ⚡ 常见问题

**Q: 提示认证错误？**
A: 检查 PAPERLESS_TOKEN 是否正确，重新生成 Token。

**Q: 无法连接到 Paperless-NGX？**
A: 确认服务正在运行，检查 URL 和网络连接。

**Q: 上传后看不到文档？**
A: OCR 处理需要时间，等待几秒后刷新。

**Q: 如何批量处理？**
A: 使用 shell 脚本循环调用 upload.py，或使用 bulk.py。

---

**Skill 版本**: 1.0.0  
**最后更新**: 2026-02-05  
**兼容性**: Paperless-NGX 2.0+
