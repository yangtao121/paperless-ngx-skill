#!/usr/bin/env python3
"""
Paperless-NGX API Client Wrapper
提供统一的 API 访问接口，包含认证、错误处理和重试逻辑
"""

import os
import sys
import json
import time
from urllib.parse import urljoin
from typing import Optional, Dict, Any, List
from urllib3.exceptions import HTTPError as URLError3

try:
    import requests
except ImportError:
    print("❌ 缺少 requests 库，请安装: pip3 install requests", file=sys.stderr)
    sys.exit(1)


class PaperlessError(Exception):
    """Paperless-NGX API 错误基类"""
    pass


class PaperlessAuthError(PaperlessError):
    """认证错误"""
    pass


class PaperlessRateLimitError(PaperlessError):
    """速率限制错误"""
    pass


class PaperlessAPIError(PaperlessError):
    """API 错误"""
    pass


class PaperlessClient:
    """Paperless-NGX API 客户端"""

    def __init__(
        self,
        url: Optional[str] = None,
        token: Optional[str] = None,
        timeout: int = 30,
        max_retries: int = 3
    ):
        """
        初始化 Paperless-NGX 客户端

        Args:
            url: Paperless-NGX 实例 URL
            token: API Token
            timeout: 请求超时时间（秒）
            max_retries: 最大重试次数
        """
        self.url = url or os.getenv("PAPERLESS_URL", os.getenv("PAPERLESS_URL", "http://localhost:8000"))
        self.token = token or os.getenv("PAPERLESS_TOKEN", "")
        self.timeout = timeout
        self.max_retries = max_retries

        # 验证配置
        if not self.url:
            raise PaperlessError("❌ 未设置 PAPERLESS_URL 环境变量")
        if not self.token:
            raise PaperlessError("❌ 未设置 PAPERLESS_TOKEN 环境变量")

        # 移除末尾斜杠
        self.url = self.url.rstrip("/")

        # 检查 URL 协议
        if not self.url.startswith(("http://", "https://")):
            raise PaperlessError(f"❌ 无效的 URL: {self.url}（必须以 http:// 或 https:// 开头）")

        # HTTP 警告
        if self.url.startswith("http://"):
            print(f"⚠️  警告: 使用 HTTP 连接 ({self.url})，建议使用 HTTPS", file=sys.stderr)

        # 请求头
        self.headers = {
            "Authorization": f"Token {self.token}",
            "Accept": "application/json",
        }

    def _request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        发送 API 请求

        Args:
            method: HTTP 方法
            endpoint: API 端点
            **kwargs: 其他请求参数

        Returns:
            响应 JSON 数据

        Raises:
            PaperlessAuthError: 认证失败
            PaperlessRateLimitError: 速率限制
            PaperlessAPIError: 其他 API 错误
        """
        url = urljoin(self.url, endpoint)
        kwargs.setdefault("headers", self.headers)
        kwargs.setdefault("timeout", self.timeout)

        # 重试逻辑
        for attempt in range(self.max_retries):
            try:
                response = requests.request(method, url, **kwargs)
                response.raise_for_status()

                # 尝试解析 JSON，如果失败则返回文本
                try:
                    return response.json()
                except ValueError:
                    # 如果不是 JSON，返回文本内容
                    return response.text

            except requests.exceptions.HTTPError as e:
                status_code = response.status_code

                # 认证错误
                if status_code == 401:
                    raise PaperlessAuthError(
                        "❌ 认证失败：API Token 无效或已过期\n"
                        f"解决方法：检查 PAPERLESS_TOKEN 环境变量或重新生成 Token"
                    )

                # 速率限制
                elif status_code == 429:
                    retry_after = int(response.headers.get("Retry-After", 60))
                    if attempt < self.max_retries - 1:
                        print(f"⏳ 速率限制，等待 {retry_after} 秒后重试...")
                        time.sleep(retry_after)
                        continue
                    else:
                        raise PaperlessRateLimitError(
                            f"❌ 速率限制：请求过于频繁，请等待 {retry_after} 秒后重试"
                        )

                # 其他错误
                else:
                    error_msg = response.text[:200] if response.text else "无错误信息"
                    raise PaperlessAPIError(
                        f"❌ API 错误 ({status_code}): {error_msg}"
                    )

            except requests.exceptions.Timeout:
                if attempt < self.max_retries - 1:
                    print(f"⏳ 请求超时，重试 {attempt + 1}/{self.max_retries}...")
                    time.sleep(2 ** attempt)
                    continue
                else:
                    raise PaperlessError(f"❌ 请求超时: {url}")

            except requests.exceptions.ConnectionError as e:
                raise PaperlessError(
                    f"❌ 连接失败: 无法连接到 {self.url}\n"
                    f"解决方法：检查 Paperless-NGX 服务是否正在运行"
                )

            except requests.exceptions.RequestException as e:
                raise PaperlessError(f"❌ 请求失败: {e}")

        # 不应该到这里
        raise PaperlessError("❌ 未知错误")

    def get(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """GET 请求"""
        return self._request("GET", endpoint, params=params)

    def post(self, endpoint: str, data: Optional[Dict] = None, files: Optional[Dict] = None) -> Dict[str, Any]:
        """POST 请求"""
        kwargs = {}
        if data:
            kwargs["json"] = data
        if files:
            kwargs["headers"] = {**self.headers, "Accept": "application/json"}
            kwargs["files"] = files
        return self._request("POST", endpoint, **kwargs)

    def put(self, endpoint: str, data: Dict) -> Dict[str, Any]:
        """PUT 请求"""
        return self._request("PUT", endpoint, json=data)

    def patch(self, endpoint: str, data: Dict) -> Dict[str, Any]:
        """PATCH 请求"""
        return self._request("PATCH", endpoint, json=data)

    def delete(self, endpoint: str) -> Dict[str, Any]:
        """DELETE 请求"""
        return self._request("DELETE", endpoint)

    def health_check(self) -> bool:
        """健康检查"""
        try:
            response = self.get("/api/")
            return True
        except Exception:
            return False


def create_client() -> PaperlessClient:
    """创建 Paperless-NGX 客户端实例"""
    return PaperlessClient()


if __name__ == "__main__":
    # 测试连接
    try:
        client = create_client()
        if client.health_check():
            print("✅ 连接成功")
        else:
            print("❌ 连接失败")
    except PaperlessError as e:
        print(f"❌ 错误: {e}", file=sys.stderr)
        sys.exit(1)
