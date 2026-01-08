"""
断言验证工具
支持多种断言类型：状态码、响应体、Header、JSONPath、正则表达式
"""
import re
import json
from typing import Dict, Any, List, Union, Optional
from jsonpath_ng import parse


class AssertionValidator:
    """断言验证器"""

    # 断言操作符类型
    OPERATORS = {
        "equals": "等于",
        "not_equals": "不等于",
        "contains": "包含",
        "not_contains": "不包含",
        "greater_than": "大于",
        "less_than": "小于",
        "greater_or_equal": "大于等于",
        "less_or_equal": "小于等于",
        "in": "在列表中",
        "not_in": "不在列表中",
        "regex_match": "正则匹配",
        "type_is": "类型是",
        "is_empty": "为空",
        "not_empty": "不为空",
    }

    @classmethod
    def validate(
        cls,
        response: Dict[str, Any],
        validators: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        执行断言验证

        Args:
            response: HTTP响应
            validators: 断言验证器列表

        Returns:
            验证结果列表
        """
        results = []

        for validator in validators:
            result = cls._validate_single(response, validator)
            results.append(result)

        return results

    @classmethod
    def _validate_single(
        cls,
        response: Dict[str, Any],
        validator: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        执行单个断言验证

        Args:
            response: HTTP响应
            validator: 断言验证器

        Returns:
            验证结果
        """
        assert_type = validator.get("type", "body")
        operator = validator.get("operator", "equals")
        expected = validator.get("expected")
        json_path = validator.get("json_path", "$")
        regex = validator.get("regex")
        header_name = validator.get("header_name")

        try:
            # 根据断言类型获取实际值
            if assert_type == "status_code":
                actual = response.get("status_code")
            elif assert_type == "header":
                actual = cls._get_header_value(response, header_name)
            elif assert_type == "body":
                actual = cls._get_body_value(response, json_path)
            elif assert_type == "response_time":
                actual = response.get("response_time_ms", 0)
            else:
                return {
                    "passed": False,
                    "type": assert_type,
                    "operator": operator,
                    "expected": expected,
                    "actual": None,
                    "error": f"不支持的断言类型: {assert_type}",
                }

            # 执行验证
            passed, error = cls._compare_values(actual, expected, operator, regex)

            return {
                "passed": passed,
                "type": assert_type,
                "operator": operator,
                "expected": expected,
                "actual": actual,
                "error": error,
                "json_path": json_path if assert_type == "body" else None,
                "header_name": header_name if assert_type == "header" else None,
            }

        except Exception as e:
            return {
                "passed": False,
                "type": assert_type,
                "operator": operator,
                "expected": expected,
                "actual": None,
                "error": f"断言验证失败: {str(e)}",
            }

    @classmethod
    def _get_header_value(cls, response: Dict[str, Any], header_name: str) -> Optional[str]:
        """获取响应头值"""
        headers = response.get("headers", {})
        return headers.get(header_name)

    @classmethod
    def _get_body_value(cls, response: Dict[str, Any], json_path: str) -> Any:
        """
        使用JSONPath获取响应体值

        Args:
            response: HTTP响应
            json_path: JSONPath表达式

        Returns:
            提取的值
        """
        body = response.get("body")

        if body is None:
            return None

        # 如果JSONPath是根节点，直接返回整个body
        if json_path == "$" or json_path == "":
            return body

        # 使用JSONPath提取值
        try:
            jsonpath_expression = parse(json_path)
            matches = jsonpath_expression.find(body)

            if len(matches) == 0:
                return None
            elif len(matches) == 1:
                return matches[0].value
            else:
                # 返回所有匹配的值
                return [match.value for match in matches]
        except Exception:
            return None

    @classmethod
    def _compare_values(
        cls,
        actual: Any,
        expected: Any,
        operator: str,
        regex: Optional[str] = None,
    ) -> tuple[bool, Optional[str]]:
        """
        比较实际值和期望值

        Args:
            actual: 实际值
            expected: 期望值
            operator: 操作符
            regex: 正则表达式（用于regex_match操作符）

        Returns:
            (是否通过, 错误信息)
        """
        try:
            if operator == "equals":
                passed = actual == expected
                error = None if passed else f"值不匹配: {actual} != {expected}"

            elif operator == "not_equals":
                passed = actual != expected
                error = None if passed else f"值相等: {actual} == {expected}"

            elif operator == "contains":
                passed = expected in str(actual) if actual is not None else False
                error = None if passed else f"'{actual}' 不包含 '{expected}'"

            elif operator == "not_contains":
                passed = expected not in str(actual) if actual is not None else True
                error = None if passed else f"'{actual}' 包含 '{expected}'"

            elif operator == "greater_than":
                passed = float(actual) > float(expected)
                error = None if passed else f"{actual} 不大于 {expected}"

            elif operator == "less_than":
                passed = float(actual) < float(expected)
                error = None if passed else f"{actual} 不小于 {expected}"

            elif operator == "greater_or_equal":
                passed = float(actual) >= float(expected)
                error = None if passed else f"{actual} 不大于等于 {expected}"

            elif operator == "less_or_equal":
                passed = float(actual) <= float(expected)
                error = None if passed else f"{actual} 不小于等于 {expected}"

            elif operator == "in":
                passed = actual in expected if isinstance(expected, (list, tuple)) else False
                error = None if passed else f"{actual} 不在 {expected} 中"

            elif operator == "not_in":
                passed = actual not in expected if isinstance(expected, (list, tuple)) else True
                error = None if passed else f"{actual} 在 {expected} 中"

            elif operator == "regex_match":
                if regex:
                    pattern = re.compile(regex)
                    passed = pattern.search(str(actual)) is not None
                    error = None if passed else f"'{actual}' 不匹配正则: {regex}"
                else:
                    passed = False
                    error = "缺少正则表达式"

            elif operator == "type_is":
                expected_types = {
                    "string": str,
                    "int": int,
                    "float": (int, float),
                    "bool": bool,
                    "list": list,
                    "dict": dict,
                    "null": type(None),
                }
                type_class = expected_types.get(expected)
                if type_class:
                    passed = isinstance(actual, type_class)
                    error = None if passed else f"{type(actual).__name__} 不是 {expected}"
                else:
                    passed = False
                    error = f"不支持的类型: {expected}"

            elif operator == "is_empty":
                passed = actual is None or actual == "" or actual == []
                error = None if passed else "值不为空"

            elif operator == "not_empty":
                passed = actual is not None and actual != "" and actual != []
                error = None if passed else "值为空"

            else:
                return False, f"不支持的操作符: {operator}"

            return passed, error

        except Exception as e:
            return False, f"比较失败: {str(e)}"
