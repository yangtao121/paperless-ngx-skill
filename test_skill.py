#!/usr/bin/env python3
"""
Paperless-NGX Skill 测试脚本
"""

import os
import sys

# 添加 scripts 目录到路径
script_dir = os.path.join(os.path.dirname(__file__), 'scripts')
sys.path.insert(0, script_dir)

def test_import():
    """测试模块导入"""
    print("🔍 测试 1: 模块导入")
    try:
        from paperless_client import PaperlessClient
        print("✅ PaperlessClient 导入成功")
        return True
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False

def test_env_check():
    """测试环境变量"""
    print("\n🔍 测试 2: 环境变量检查")
    url = os.environ.get('PAPERLESS_URL')
    token = os.environ.get('PAPERLESS_TOKEN')

    if url:
        print(f"✅ PAPERLESS_URL: {url}")
    else:
        print("⚠️  PAPERLESS_URL 未设置")

    if token:
        print(f"✅ PAPERLESS_TOKEN: {'*' * 20}{token[-4:]}")
    else:
        print("⚠️  PAPERLESS_TOKEN 未设置")

    return bool(url and token)

def test_client_creation():
    """测试客户端创建"""
    print("\n🔍 测试 3: 客户端创建")
    try:
        from paperless_client import PaperlessClient

        # 使用环境变量或测试值
        url = os.environ.get('PAPERLESS_URL', 'http://localhost:8000')
        token = os.environ.get('PAPERLESS_TOKEN', 'test-token')

        client = PaperlessClient(url=url, token=token)
        print(f"✅ 客户端创建成功")
        print(f"   - URL: {client.url}")
        print(f"   - Timeout: {client.timeout}s")
        return True
    except Exception as e:
        print(f"❌ 客户端创建失败: {e}")
        return False

def test_scripts_exist():
    """测试脚本文件"""
    print("\n🔍 测试 4: 脚本文件检查")
    scripts = ['upload.py', 'search.py', 'paperless_client.py']

    all_exist = True
    for script in scripts:
        path = os.path.join(script_dir, script)
        if os.path.exists(path):
            print(f"✅ {script} 存在")
        else:
            print(f"❌ {script} 缺失")
            all_exist = False

    return all_exist

def main():
    print("🚀 Paperless-NGX Skill 测试\n")
    print("=" * 50)

    results = []

    # 运行测试
    results.append(("模块导入", test_import()))
    results.append(("环境变量", test_env_check()))
    results.append(("客户端创建", test_client_creation()))
    results.append(("脚本文件", test_scripts_exist()))

    # 汇总结果
    print("\n" + "=" * 50)
    print("📊 测试汇总:")
    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"   {status} - {name}")

    print(f"\n总计: {passed}/{total} 通过")

    if passed == total:
        print("\n🎉 所有测试通过！Skill 可以正常使用。")
        return 0
    else:
        print("\n⚠️  部分测试失败，请检查配置。")
        return 1

if __name__ == '__main__':
    sys.exit(main())
