"""
变量渲染工具
支持模板变量的替换和渲染
"""
import re
import json
from typing import Dict, Any, Union, List


class VariableRenderer:
    """变量渲染器"""

    # 变量占位符正则表达式：${variable_name}
    VARIABLE_PATTERN = re.compile(r"\$\{([^}]+)\}")

    @classmethod
    def render(cls, template: Any, context: Dict[str, Any]) -> Any:
        """
        渲染模板中的变量

        Args:
            template: 模板（字符串、字典、列表等）
            context: 变量上下文

        Returns:
            渲染后的结果
        """
        if isinstance(template, str):
            return cls._render_string(template, context)
        elif isinstance(template, dict):
            return cls._render_dict(template, context)
        elif isinstance(template, list):
            return cls._render_list(template, context)
        else:
            return template

    @classmethod
    def _render_string(cls, template: str, context: Dict[str, Any]) -> str:
        """
        渲染字符串模板

        Args:
            template: 字符串模板
            context: 变量上下文

        Returns:
            渲染后的字符串
        """
        def replace_var(match):
            var_path = match.group(1)
            value = cls._get_nested_value(context, var_path)
            if value is None:
                # 如果变量不存在，保持原样或返回空字符串
                return match.group(0)
            # 将值转换为字符串
            return str(value)

        return cls.VARIABLE_PATTERN.sub(replace_var, template)

    @classmethod
    def _render_dict(cls, template: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        渲染字典模板

        Args:
            template: 字典模板
            context: 变量上下文

        Returns:
            渲染后的字典
        """
        result = {}
        for key, value in template.items():
            # 渲染键和值
            rendered_key = cls.render(key, context)
            rendered_value = cls.render(value, context)
            result[rendered_key] = rendered_value
        return result

    @classmethod
    def _render_list(cls, template: List[Any], context: Dict[str, Any]) -> List[Any]:
        """
        渲染列表模板

        Args:
            template: 列表模板
            context: 变量上下文

        Returns:
            渲染后的列表
        """
        return [cls.render(item, context) for item in template]

    @classmethod
    def _get_nested_value(cls, data: Dict[str, Any], path: str) -> Any:
        """
        获取嵌套字典中的值

        Args:
            data: 数据字典
            path: 变量路径（支持点号分隔，如：user.name）

        Returns:
            变量的值，如果不存在返回None
        """
        keys = path.split(".")
        value = data

        try:
            for key in keys:
                # 尝试列表索引访问
                if "[" in key and key.endswith("]"):
                    key_name = key.split("[")[0]
                    index = int(key.split("[")[1].rstrip("]"))
                    value = value[key_name][index]
                else:
                    value = value[key]
            return value
        except (KeyError, IndexError, TypeError):
            return None

    @classmethod
    def extract_variables(cls, template: Any) -> List[str]:
        """
        从模板中提取所有变量名

        Args:
            template: 模板

        Returns:
            变量名列表
        """
        variables = set()

        def extract_from_value(value):
            if isinstance(value, str):
                matches = cls.VARIABLE_PATTERN.findall(value)
                variables.update(matches)
            elif isinstance(value, dict):
                for v in value.values():
                    extract_from_value(v)
            elif isinstance(value, list):
                for item in value:
                    extract_from_value(item)

        extract_from_value(template)
        return sorted(list(variables))

    @classmethod
    def render_json(cls, json_str: str, context: Dict[str, Any]) -> str:
        """
        渲染JSON字符串中的变量

        Args:
            json_str: JSON字符串
            context: 变量上下文

        Returns:
            渲染后的JSON字符串
        """
        try:
            data = json.loads(json_str)
            rendered_data = cls.render(data, context)
            return json.dumps(rendered_data, ensure_ascii=False)
        except json.JSONDecodeError:
            # 如果不是有效的JSON，直接作为字符串渲染
            return cls._render_string(json_str, context)
