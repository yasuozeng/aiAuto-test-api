"""
变量提取器工具
从HTTP响应中提取变量，支持JSONPath、正则表达式、Header提取
"""
import re
import json
from typing import Dict, Any, List, Optional, Union
from jsonpath_ng import parse


class VariableExtractor:
    """变量提取器"""

    @classmethod
    def extract(
        cls,
        response: Dict[str, Any],
        extractors: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        从响应中提取变量

        Args:
            response: HTTP响应
            extractors: 提取器配置列表

        Returns:
            提取的变量字典
        """
        extracted_vars = {}

        for extractor in extractors:
            var_name = extractor.get("variable_name")
            extract_type = extractor.get("type", "jsonpath")
            expression = extractor.get("expression", "")

            if not var_name:
                continue

            try:
                if extract_type == "jsonpath":
                    value = cls._extract_by_jsonpath(response, expression)
                elif extract_type == "regex":
                    value = cls._extract_by_regex(response, expression, extractor.get("match_index", 0))
                elif extract_type == "header":
                    value = cls._extract_header(response, expression)
                elif extract_type == "cookie":
                    value = cls._extract_cookie(response, expression)
                else:
                    continue

                extracted_vars[var_name] = value

            except Exception as e:
                # 提取失败时，可以记录日志但不影响其他变量提取
                pass

        return extracted_vars

    @classmethod
    def _extract_by_jsonpath(cls, response: Dict[str, Any], json_path: str) -> Any:
        """
        使用JSONPath提取值

        Args:
            response: HTTP响应
            json_path: JSONPath表达式

        Returns:
            提取的值
        """
        body = response.get("body")

        if body is None:
            return None

        # 如果JSONPath是根节点，返回整个body
        if json_path == "$" or json_path == "":
            return body

        try:
            jsonpath_expression = parse(json_path)
            matches = jsonpath_expression.find(body)

            if len(matches) == 0:
                return None
            elif len(matches) == 1:
                return matches[0].value
            else:
                # 如果有多个匹配，返回列表
                return [match.value for match in matches]
        except Exception as e:
            raise ValueError(f"JSONPath提取失败: {str(e)}")

    @classmethod
    def _extract_by_regex(
        cls,
        response: Dict[str, Any],
        regex_pattern: str,
        match_index: int = 0,
    ) -> Optional[str]:
        """
        使用正则表达式提取值

        Args:
            response: HTTP响应
            regex_pattern: 正则表达式
            match_index: 匹配索引（当有多个匹配时选择第几个）

        Returns:
            提取的字符串值
        """
        # 从响应体中提取
        body = response.get("body")

        if body is None:
            return None

        # 将body转换为字符串
        if isinstance(body, (dict, list)):
            text = json.dumps(body, ensure_ascii=False)
        else:
            text = str(body)

        try:
            pattern = re.compile(regex_pattern)
            matches = pattern.findall(text)

            if not matches:
                return None

            # 如果正则表达式包含分组，返回分组内容
            if pattern.groups > 0:
                # matches是分组的列表
                if len(matches) > match_index:
                    return matches[match_index] if isinstance(matches[match_index], str) else matches[match_index][0]
                return matches[0] if isinstance(matches[0], str) else matches[0][0]
            else:
                # 没有分组，返回完整匹配
                if len(matches) > match_index:
                    return matches[match_index]
                return matches[0]

        except Exception as e:
            raise ValueError(f"正则提取失败: {str(e)}")

    @classmethod
    def _extract_header(cls, response: Dict[str, Any], header_name: str) -> Optional[str]:
        """
        提取响应头值

        Args:
            response: HTTP响应
            header_name: 响应头名称

        Returns:
            响应头值
        """
        headers = response.get("headers", {})
        return headers.get(header_name)

    @classmethod
    def _extract_cookie(cls, response: Dict[str, Any], cookie_name: str) -> Optional[str]:
        """
        提取Cookie值

        Args:
            response: HTTP响应
            cookie_name: Cookie名称

        Returns:
            Cookie值
        """
        headers = response.get("headers", {})
        set_cookie_header = headers.get("set-cookie", "")

        if not set_cookie_header:
            return None

        # 解析Set-Cookie头
        cookies = set_cookie_header.split(";")

        for cookie in cookies:
            cookie = cookie.strip()
            if "=" in cookie:
                name, value = cookie.split("=", 1)
                if name.strip() == cookie_name:
                    return value.strip()

        return None

    @classmethod
    def validate_extractors(cls, extractors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        验证提取器配置

        Args:
            extractors: 提取器配置列表

        Returns:
            验证错误列表（空列表表示全部有效）
        """
        errors = []

        for i, extractor in enumerate(extractors):
            error = cls._validate_single_extractor(extractor)
            if error:
                errors.append({
                    "index": i,
                    "error": error,
                })

        return errors

    @classmethod
    def _validate_single_extractor(cls, extractor: Dict[str, Any]) -> Optional[str]:
        """
        验证单个提取器配置

        Args:
            extractor: 提取器配置

        Returns:
            错误信息（None表示有效）
        """
        var_name = extractor.get("variable_name")
        extract_type = extractor.get("type", "jsonpath")
        expression = extractor.get("expression", "")

        if not var_name:
            return "缺少变量名（variable_name）"

        if not expression and extract_type in ["jsonpath", "regex", "header", "cookie"]:
            return f"{extract_type}类型需要提供表达式（expression）"

        # 验证正则表达式
        if extract_type == "regex":
            try:
                re.compile(expression)
            except re.error as e:
                return f"无效的正则表达式: {str(e)}"

        # 验证JSONPath表达式
        if extract_type == "jsonpath":
            try:
                parse(expression)
            except Exception as e:
                return f"无效的JSONPath表达式: {str(e)}"

        return None
