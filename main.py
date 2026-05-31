import sys

# 导入我们写好的两个核心类
from visio_create.AutoModeler.core.llm_parser import LLMParser
from visio_create.AutoModeler.core.ea_driver import EADriver

# ==========================================
# 1. 大模型 API 配置区
# ==========================================
# ⚠️ 注意：这里必须填入你自己的真实 API_KEY 才能跑通！
# 以 DeepSeek 为例（接口便宜，写代码能力极强）：
API_KEY = "sk-XXXXXXXXXXXXX"
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"  # 如果你用智谱、Kimi等，请改为对方的地址
MODEL_NAME = "qwen-turbo"  # 对应的模型名称


def run_auto_modeler():
    # ==========================================
    # 2. 模拟用户输入的自然语言需求 (你可以随意修改这里测试)
    # ==========================================
    user_requirement = """
    我们需要开发一个【无人机飞行控制评估系统】。
    包含以下三个核心部件：
    1. 飞行姿态监控部件：负责接收无人机传回的实时姿态数据（如俯仰角、偏航角），需要有姿态数据记录表，并且能在姿态异常时触发警报。
    2. 航点任务管理部件：管理无人机的预设巡航路线，包含多个航点坐标的增删改查，以及记录当前正在执行的航点进度。
    3. 电池能源管理部件：监控电池的电压和电流状态，预测剩余飞行时间，当电量低于 20% 时必须强制执行返航指令。
    """

    print("==================================================")
    print("AutoModeler: 自然语言 -> 自动化系统建模")
    print("==================================================")

    # ==========================================
    # 3. 实例化“大脑” (LLM 解析器)
    # ==========================================
    parser = LLMParser(api_key=API_KEY, base_url=BASE_URL, model=MODEL_NAME)
    try:
        diagram_configs = parser.parse_text_to_class_config(user_requirement)
    except Exception as e:
        print("工作流因 LLM 解析失败而终止。请检查你的 API_KEY 余额或网络连接。")
        sys.exit(1)

    # ==========================================
    # 4. 实例化“四肢” (EA 驱动器)，开始作图
    # ==========================================
    print("\n⚡ 准备就绪，即将唤醒 Enterprise Architect 进行物理绘制...")
    try:
        driver = EADriver()
        # 1. 这里的方法名换成新的动态方法
        driver.generate_dynamic_class_diagrams("AI生成_无人机飞控架构_动态版", diagram_configs)
    except Exception as e:
        # 2. 把具体的错误信息 e 打印出来，以后就不怕闭眼瞎猜了
        print(f"驱动 EA 画图失败，具体错误: {e}")

    print("==================================================")
    print("全流程执行完毕！快切到 EA 窗口看看吧！")


if __name__ == "__main__":
    # 如果没填 API KEY 给出友好提示
    if API_KEY.startswith("sk-xxxx"):
        print("⚠运行中断：请先在 main.py 第 10 行填入你的真实 API_KEY！")
    else:
        run_auto_modeler()