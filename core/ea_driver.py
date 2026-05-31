import win32com.client
import sys


class EADriver:
    """
    Enterprise Architect (EA) 自动化绘图驱动类 (动态拓扑升级版)
    """

    def __init__(self):
        try:
            print("正在初始化与 Enterprise Architect 的连接...")
            self.ea_app = win32com.client.Dispatch("EA.App")
            self.repository = self.ea_app.Repository

            if self.repository.ProjectGUID == "":
                raise RuntimeError("未检测到打开的 EA 工程！请先在 EA 中打开一个项目。")

            self.models = self.repository.Models
            if self.models.Count == 0:
                raise RuntimeError("工程模型为空！请先在 Project Browser 中创建一个基础 Model。")

            self.root_model = self.models.GetAt(0)
            print("成功连接到 EA 工程！\n")

        except Exception as e:
            print(f"EADriver 初始化失败: {e}")
            sys.exit(1)

    def _create_class_element(self, package, cls_data):
        """
        [私有方法] 根据动态字典创建类元素
        """
        elem = package.Elements.AddNew(cls_data['name'], "Class")
        # 如果大模型指定了类型（如 abstract），可以在这里扩展，暂时默认普通类
        elem.Update()

        # 挂载属性
        for attr_name, attr_type in cls_data.get('attributes', []):
            a = elem.Attributes.AddNew(attr_name, attr_type)
            a.Visibility = "Private"
            a.Update()

        # 挂载方法
        for meth_data in cls_data.get('methods', []):
            meth_name = meth_data[0]
            ret_type = meth_data[1]
            params = meth_data[2] if len(meth_data) > 2 else []

            m = elem.Methods.AddNew(meth_name, ret_type)
            m.Visibility = "Public"
            m.Update()
            for p_name, p_type in params:
                m.Parameters.AddNew(p_name, p_type).Update()

        return elem

    def _create_relation(self, source_elem, target_elem, rel_type="Association"):
        """
        [私有方法] 动态创建类之间的关系
        rel_type 可以是 Association (关联), Generalization (泛化/继承), Dependency (依赖) 等
        """
        # 在 EA COM 接口中，继承关系的类型叫 Generalization
        if rel_type.lower() == "generalize" or rel_type == "继承":
            rel_type = "Generalization"

        link = source_elem.Connectors.AddNew("", rel_type)
        link.SupplierID = target_elem.ElementID
        link.Direction = "Source -> Destination"
        link.Update()
        return link

    def generate_dynamic_class_diagrams(self, package_name, systems_config):
        """
        [公开方法] 批量生成动态拓扑类图
        """
        try:
            print(f"📂 正在创建工程包: [{package_name}]...")
            main_package = self.root_model.Packages.AddNew(package_name, "Package")
            main_package.Update()

            for config in systems_config:
                diagram_name = config.get('diagram_name', '未命名类图')
                print(f"正在绘制: {diagram_name} ...")

                # 创建画布
                diagram = main_package.Diagrams.AddNew(diagram_name, "Logical")
                diagram.Update()

                # 用于缓存生成的类元素，方便后面连线时查找
                created_elements = {}

                # 1. 遍历创建所有类，并使用【网格布局算法】进行排版
                classes = config.get('classes', [])

                # 排版参数：每行放 3 个类
                max_cols = 3
                x_spacing = 350  # 横向间距
                y_spacing = 250  # 纵向间距

                for i, cls_data in enumerate(classes):
                    # 创建类并放入字典缓存
                    elem = self._create_class_element(main_package, cls_data)
                    created_elements[cls_data['name']] = elem

                    # 计算网格坐标
                    row = i // max_cols
                    col = i % max_cols

                    left = 50 + col * x_spacing
                    right = left + 250
                    # EA 的 Y 轴向下是负数，所以 top 是越来越小的负数
                    top = -50 - row * y_spacing
                    bottom = top - 180  # 默认高度 180，如果属性太多，EA 打开时会自动撑开

                    # 放入图表中
                    d_obj = diagram.DiagramObjects.AddNew(f"l={left};r={right};t={top};b={bottom};", "")
                    d_obj.ElementID = elem.ElementID
                    d_obj.Update()

                # 2. 遍历创建所有的关联关系
                relations = config.get('relations', [])
                for rel in relations:
                    source_name = rel.get('source')
                    target_name = rel.get('target')
                    rel_type = rel.get('type', 'Association')

                    # 确保连线的两端类都存在
                    if source_name in created_elements and target_name in created_elements:
                        source_elem = created_elements[source_name]
                        target_elem = created_elements[target_name]
                        self._create_relation(source_elem, target_elem, rel_type)

                # 刷新并存入数据库
                self.repository.ReloadDiagram(diagram.DiagramID)

            print(f"\n批量生成完毕！请在 EA 中查看 [{package_name}] 包。")

        except Exception as e:
            print(f"绘图过程中发生严重错误: {e}")