# 🚀 AutoModeler: LLM-Driven System Architecture Modeler

**AutoModeler** 是一个轻量级、硬核的自动化系统建模工具。它通过大语言模型（LLM）理解非结构化的自然语言需求，并调用 Windows 底层 COM 接口，全自动在 Enterprise Architect (EA) 中生成排版整齐、逻辑严密的系统架构类图。

将繁琐的“拖拽画图”工作转化为“一句话生成”，让系统工程师和架构师将精力回归到业务逻辑本身。

---

## 核心特性

* * LLM 智能驱动**：告别固定模板。内置优化的 Prompt 引擎，自动从大白话需求中抽象出面向对象的拓扑结构（类、属性、方法、继承/关联关系）。
* **底层 COM 直连**：基于 `pywin32` 直接操控 EA 工程数据库，毫秒级静默渲染，无需任何前端 GUI 交互。
* *动态网格排版**：内置 Grid Layout 算法，支持任意数量类的自动化空间坐标计算，避免元素堆叠。
* **工业级容错处理**：针对大模型输出常见的“幻觉空格（如 `\xa0`）”与非标准 Markdown 标记，内置了正则清洗流水线，确保 JSON 100% 解析成功。

---

## 架构设计 (Data-Execution Decoupling)

本项目遵循**“数据与执行解耦”**原则：

1. **The Brain (`llm_parser.py`)**: 扮演资深架构师角色。接收输入需求，输出严格遵循规范的动态图数据 JSON。
2. **The Renderer (`ea_driver.py`)**: 纯粹的物理渲染引擎。读取 JSON 结构，操作 EA 句柄，实例化图表元素并连线。

---

## 快速开始

### 1. 环境准备
* **操作系统**：Windows (强依赖 COM 接口)
* **前置软件**：本地已安装 **Enterprise Architect**，且必须处于**打开状态并已建立基础 Model**。
* **运行环境**：Python >= 3.8

### 2. 安装依赖
克隆仓库并安装必要的 Python 库：

```bash
git clone [https://github.com/YourUsername/AutoModeler.git](https://github.com/YourUsername/AutoModeler.git)
cd AutoModeler
pip install -r requirements.txt