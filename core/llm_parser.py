import json
import re
from openai import OpenAI
from typing import List, Dict, Any


class LLMParser:
    """
    大语言模型 (LLM) 解析引擎
    负责将用户的非结构化自然语言需求，转化为 EADriver 可执行的标准化 JSON 数据字典。
    """

    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1", model: str = "gpt-4o"):
        """
        初始化解析器。
        兼容所有支持 OpenAI SDK 格式的大模型接口（如 DeepSeek, 智谱 GLM, Kimi 等）。
        """
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

        # 【核心魔法】：定义极其严格的系统提示词，强制大模型扮演架构师并输出特定格式
        self.system_prompt_class_diagram = """
你是一个资深的 C++ 软件架构师。你的任务是阅读用户提供的系统需求说明，并将其转化为严格符合标准的、面向对象的类图结构数据。

【架构拆解规范】
针对用户提供的每一个子系统/核心模块，你必须将其拆解为 1个主控类(Manager) 和 2个实体类/配置类(SubClass) 的结构：
1. 主控类（Manager）：负责统筹、生命周期管理、集合管理(包含对实体类的增删改查)、以及核心业务流程控制。
2. 实体类（SubClass）：负责具体的数据存储、原子操作或特定配置。

【C++ 命名规范】
- 类名使用大驼峰命名法（PascalCase），例如 `UserMgr`, `TaskRecord`。主控类通常以 `Manager` 或 `Mgr` 结尾。
- 属性名使用带有类型前缀的匈牙利命名法，例如 `m_sName` (string), `m_nAge` (int), `m_vItems` (vector), `m_pConfig` (指针)。
- 方法名使用小驼峰命名法（camelCase），例如 `loadConfig`, `startProcess`。

【严格输出约束】
你必须且只能输出合法的 JSON 格式数组。
绝对不能包含任何 Markdown 标记（如 ```json），不能有任何前言、解释或后语。
即使发生错误，也请尽力构造符合格式的 JSON。

JSON 的数据结构必须严格如下所示：
[
  {
    "diagram_name": "任意模块名称",
    "classes": [
      {
        "name": "BaseController",
        "stereotype": "abstract",  // 可以指定是普通类还是抽象类/接口
        "attributes": [["m_id", "int"]],
        "methods": [["start", "bool", []]]
      },
      {
        "name": "FlightController",
        "stereotype": "class",
        "attributes": [],
        "methods": [["adjustPitch", "void", [["angle", "float"]]]]
      }
      // 这里可以有 1 个、3 个，甚至 10 个类，由大模型根据需求自己决定
    ],
    "relations": [
      {
        "source": "FlightController",
        "target": "BaseController",
        "type": "Generalize"  // 泛化(继承)、Association(关联)、Dependency(依赖)
      }
    ]
  }
]
"""

    def _clean_json_string(self, raw_text: str) -> str:
        """
        [辅助方法] 清洗大模型返回的文本，剥离可能存在的 Markdown 代码块包裹，
        并清理引发 JSON 解析错误的不可见字符。
        """
        # 【关键修复】：将大模型生成的“不换行空格 (\xa0)”等特殊空白字符，强制替换为普通空格
        raw_text = raw_text.replace('\xa0', ' ')

        ticks = '`' * 3
        pattern = ticks + r"(?:json)?\s*([\s\S]*?)\s*" + ticks

        match = re.search(pattern, raw_text)
        if match:
            return match.group(1).strip()

        # 如果没有 markdown 标记，直接去除首尾空白字符
        return raw_text.strip()

    def parse_text_to_class_config(self, user_requirements: str) -> List[Dict[str, Any]]:
        """
        将自然语言需求发送给大模型，并解析为 EADriver 可用的 Python 字典列表。

        :param user_requirements: 用户的纯文本系统需求描述
        :return: 解析后的字典列表
        """
        print("正在呼叫大模型思考系统架构...")
        try:
            # 发起 API 请求
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                {"role": "system", "content": self.system_prompt_class_diagram},
                {"role": "user", "content": f"请为以下业务需求生成系统架构类图数据：\n\n{user_requirements}"}
                ],
                # temperature 设为 0.1，以极大地降低大模型的发散性，保证 JSON 格式的严格和稳定
                temperature=0.1
            )

            raw_output = response.choices[0].message.content

            # 清洗并解析 JSON
            cleaned_json_str = self._clean_json_string(raw_output)
            config_data = json.loads(cleaned_json_str)

            print("大模型架构设计完成，已成功转化为标准化绘图数据！\n")
            return config_data

        except json.JSONDecodeError as e:
            print("JSON 解析失败，大模型未能严格遵循输出格式。")
            print(f"--- 原始返回文本 ---\n{raw_output}\n--------------------")
            raise e
        except Exception as e:
            print(f"呼叫 LLM API 发生网络或认证错误: {e}")
            raise e