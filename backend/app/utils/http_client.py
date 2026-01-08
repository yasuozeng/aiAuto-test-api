"""
HTTP客户端工具
封装httpx，提供请求构建、发送和响应处理功能
"""
import httpx
import json
from typing import Dict, Any, Optional, Union
from urllib.parse import urljoin


class HttpClient:
    """HTTP客户端类"""

    def __init__(self, timeout: float = 30.0, verify_ssl: bool = True):
        """
        初始化HTTP客户端

        Args:
            timeout: 请求超时时间（秒）
            verify_ssl: 是否验证SSL证书
        """
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self.client = httpx.Client(timeout=timeout, verify=verify_ssl)

    async def async_request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Union[Dict[str, Any], str, bytes]] = None,
        json: Optional[Dict[str, Any]] = None,
        cookies: Optional[Dict[str, str]] = None,
        timeout: Optional[float] = None,
        allow_redirects: bool = True,
    ) -> Dict[str, Any]:
        """
        发送异步HTTP请求

        Args:
            method: HTTP方法 (GET, POST, PUT, DELETE, etc.)
            url: 请求URL
            headers: 请求头
            params: URL查询参数
            data: 请求体数据
            json: JSON请求体
            cookies: Cookie
            timeout: 超时时间
            allow_redirects: 是否允许重定向

        Returns:
            包含响应信息的字典
        """
        start_time = httpx._time.time()

        try:
            async with httpx.AsyncClient(
                timeout=timeout or self.timeout,
                verify=self.verify_ssl,
                follow_redirects=allow_redirects,
            ) as client:
                response = await client.request(
                    method=method.upper(),
                    url=url,
                    headers=headers,
                    params=params,
                    content=data if isinstance(data, (str, bytes)) else None,
                    json=json,
                    cookies=cookies,
                )

                end_time = httpx._time.time()
                response_time_ms = int((end_time - start_time) * 1000)

                # 尝试解析JSON响应
                try:
                    response_body = response.json()
                except (json.JSONDecodeError, ValueError):
                    response_body = response.text

                return {
                    "success": response.is_success,
                    "status_code": response.status_code,
                    "headers": dict(response.headers),
                    "body": response_body,
                    "response_time_ms": response_time_ms,
                    "error": None,
                }

        except httpx.TimeoutException as e:
            return {
                "success": False,
                "status_code": 0,
                "headers": {},
                "body": None,
                "response_time_ms": int((httpx._time.time() - start_time) * 1000),
                "error": f"请求超时: {str(e)}",
            }
        except httpx.HTTPError as e:
            return {
                "success": False,
                "status_code": 0,
                "headers": {},
                "body": None,
                "response_time_ms": int((httpx._time.time() - start_time) * 1000),
                "error": f"HTTP错误: {str(e)}",
            }
        except Exception as e:
            return {
                "success": False,
                "status_code": 0,
                "headers": {},
                "body": None,
                "response_time_ms": int((httpx._time.time() - start_time) * 1000),
                "error": f"未知错误: {str(e)}",
            }

    def request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Union[Dict[str, Any], str, bytes]] = None,
        json: Optional[Dict[str, Any]] = None,
        cookies: Optional[Dict[str, str]] = None,
        timeout: Optional[float] = None,
        allow_redirects: bool = True,
    ) -> Dict[str, Any]:
        """
        发送同步HTTP请求

        Args:
            method: HTTP方法 (GET, POST, PUT, DELETE, etc.)
            url: 请求URL
            headers: 请求头
            params: URL查询参数
            data: 请求体数据
            json: JSON请求体
            cookies: Cookie
            timeout: 超时时间
            allow_redirects: 是否允许重定向

        Returns:
            包含响应信息的字典
        """
        start_time = httpx._time.time()

        try:
            response = self.client.request(
                method=method.upper(),
                url=url,
                headers=headers,
                params=params,
                content=data if isinstance(data, (str, bytes)) else None,
                json=json,
                cookies=cookies,
                follow_redirects=allow_redirects,
            )

            end_time = httpx._time.time()
            response_time_ms = int((end_time - start_time) * 1000)

            # 尝试解析JSON响应
            try:
                response_body = response.json()
            except (json.JSONDecodeError, ValueError):
                response_body = response.text

            return {
                "success": response.is_success,
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "body": response_body,
                "response_time_ms": response_time_ms,
                "error": None,
            }

        except httpx.TimeoutException as e:
            return {
                "success": False,
                "status_code": 0,
                "headers": {},
                "body": None,
                "response_time_ms": int((httpx._time.time() - start_time) * 1000),
                "error": f"请求超时: {str(e)}",
            }
        except httpx.HTTPError as e:
            return {
                "success": False,
                "status_code": 0,
                "headers": {},
                "body": None,
                "response_time_ms": int((httpx._time.time() - start_time) * 1000),
                "error": f"HTTP错误: {str(e)}",
            }
        except Exception as e:
            return {
                "success": False,
                "status_code": 0,
                "headers": {},
                "body": None,
                "response_time_ms": int((httpx._time.time() - start_time) * 1000),
                "error": f"未知错误: {str(e)}",
            }

    def build_url(self, base_url: str, path: str, path_params: Optional[Dict[str, Any]] = None) -> str:
        """
        构建完整URL

        Args:
            base_url: 基础URL
            path: 路径
            path_params: 路径参数（用于替换路径中的变量）

        Returns:
            完整的URL
        """
        # 替换路径参数
        if path_params:
            for key, value in path_params.items():
                path = path.replace(f"{{{key}}}", str(value))

        # 拼接完整URL
        full_url = urljoin(base_url.rstrip("/") + "/", path.lstrip("/"))
        return full_url

    def close(self):
        """关闭客户端"""
        if self.client:
            self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
