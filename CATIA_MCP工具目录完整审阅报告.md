# CATIA MCP 工具目录完整审阅报告

审阅对象：`D:\\Catia-MCP\\catia_mcp\\tools`

说明：用户最初给出的路径是 `D:\\Catia-MCP\\catia\\_mcp\\tools`，该路径在当前环境不存在。实际项目目录为 `D:\\Catia-MCP\\catia_mcp\\tools`。本报告只读取了源码、注册器、服务器、连接管理器和现有说明文件，没有修改 CATIA MCP 项目中的任何文件。

## 1. 结论概览

这个项目是一个通过 MCP（Model Context Protocol）暴露 CATIA V5 自动化能力的 Python 服务。Codex 不直接操作 CATIA 窗口，也不直接执行 CATIA 宏，而是：

1. 通过 MCP stdio 与 `CATIAMCPServer` 通信；
2. FastMCP 把每个 `@mcp.tool()` 函数发布成一个可调用工具；
3. 工具函数从共享的 `ToolContext` 取得 `CATIAConnection`；
4. `CATIAConnection` 使用 Windows COM/pywin32 连接正在运行的 CATIA，或者启动新的 `CATIA.Application`；
5. 工具通过 CATIA Automation 对象模型创建文档、草图、特征、曲面、装配、工程图、尺寸、材料和导出文件；
6. 工具通常在操作前读取状态、执行操作、更新模型、再次读取状态并返回结构化 JSON 证据。

源码中目前有 **20 个注册公开工具的功能模块**，共发现 **101 个以 `@mcp.tool()` 注册的公开 MCP 工具函数**。另外还有不注册工具的 `__init__.py`，以及说明文件 `readme.txt`。每个功能模块还有很多以下划线开头的私有辅助函数，用于连接检查、参数校验、COM 类型转换、对象查找、回滚、读回验证和错误格式化；这些函数不是 Codex 直接可见的 MCP 工具，但决定了工具的可靠性。

整体上，这套工具能够控制 CATIA 完成以下类别的任务：

- 启动、连接、断开 CATIA，创建、打开、保存、关闭 CATPart/CATProduct/CATDrawing；
- 创建草图和二维几何，进行镜像、修剪、延伸、阵列和约束；
- 通过 Pad、Pocket、Shaft、Groove、Fillet、Shell、Pattern 等特征建模；
- 创建点、偏置基准面、放样、连接曲面、封闭曲面和 G2 过渡面；
- 创建装配、添加组件、读取组件树、平移和旋转组件；
- 读取参数、修改尺寸、计算体积、质量、重心、惯性、距离、厚度、半径；
- 设置零件颜色、透明度和 CATMaterial 材料；
- 生成三视图、工程图尺寸、文字、标题栏、工程备注和 GD&T；
- 创建剖视图、线性尺寸、公差和原生 GD&T 框；
- 审核和自动整理工程图布局，检查越界和重叠；
- 管理图框、标题栏、投影法和模板；
- 导出 CAD 文件、PDF/DWG/DXF 和截图，调整视角并执行 Fit All。

## 2. 目录和注册机制

### 2.1 文件层次

主要文件如下：

- `catia_mcp/server.py`：创建 FastMCP 实例、装载工具、启动 stdio 服务。
- `catia_mcp/registry.py`：扫描 `catia_mcp.tools`，导入模块并调用每个模块的 `register_tools(mcp, ctx)`。
- `catia_mcp/connection.py`：封装 CATIA COM 连接、活动文档、活动 Part/Product/Drawing、基准面和显示刷新。
- `catia_mcp/tools/*.py`：功能模块，每个模块通常包含若干公开工具和私有辅助函数。
- `catia_mcp/resources/drawing_templates/`：工程图模板资源。
- `catia_mcp/examples/`：组合工具调用的示例。

### 2.2 自动发现流程

`registry.py` 中的 `get_tool_modules()` 使用 `pkgutil.iter_modules()` 扫描 `catia_mcp/tools`，跳过包目录和以下划线开头的模块，然后排序得到稳定的模块顺序。

每个模块必须提供：

```python
def register_tools(mcp, ctx) -> list[str]:
    ...
```

注册器会导入模块、取得 `register_tools`、调用它，并汇总返回的工具名。如果某个模块导入或注册失败，异常会写到 stderr，其他模块仍可继续注册。

### 2.3 MCP 工具注册

模块在 `register_tools` 中定义局部函数，并使用：

```python
@mcp.tool()
def catia_...( ... ):
    ...
```

FastMCP 从 Python 函数签名和类型注解生成 MCP 输入 schema。Codex 因而能够看到工具名称、参数类型、默认值和函数说明，并在需要时发起工具调用。

### 2.4 关于公开函数数量

按源码中的 `@mcp.tool()` 装饰器统计，20 个功能模块的公开工具数量为：

| 模块 | 公开 MCP 工具数 |
|---|---:|
| `advanced_surface_continuity.py` | 2 |
| `assembly.py` | 4 |
| `catia_2d_dimensions.py` | 8 |
| `catia_advanced_feature_tools.py` | 4 |
| `catia_drawing_annotation_tools.py` | 4 |
| `catia_material_appearance_tools.py` | 2 |
| `catia_measurement_tools.py` | 2 |
| `catia_sketch_constraint_tools.py` | 3 |
| `catia_surface_tools.py` | 3 |
| `document.py` | 11 |
| `drafting.py` | 10 |
| `drawing_template_tools.py` | 10 |
| `export.py` | 4 |
| `hybrid_shape.py` | 2 |
| `measurement.py` | 4 |
| `part_design.py` | 8 |
| `product_modeling.py` | 3 |
| `sketch_utility_extensions.py` | 3 |
| `sketcher.py` | 10 |
| `smart_annotation_layout.py` | 4 |
| **合计** | **101** |

`__init__.py` 没有公开工具。源码中仍保留了一份较早的 `test_server.py`，它采用旧式对象类接口；当前 `server.py` 已采用模块自动发现和 `register_tools` 机制，因此测试脚本与当前服务器实现并不完全同步。

## 3. Codex 如何通过 MCP 控制 CATIA

### 3.1 从用户意图到工具调用

典型链路如下：

```text
用户自然语言任务
        ↓
Codex 识别所需 CATIA 操作
        ↓
MCP tools/list 获取工具 schema（名称、参数、说明）
        ↓
Codex 发起 tools/call
        ↓
FastMCP 调用 Python 工具函数
        ↓
ToolContext.conn → CATIAConnection
        ↓
pywin32 / Windows COM → CATIA.Application
        ↓
CATIA Automation 对象模型修改或读取 CATIA
        ↓
工具返回 JSON 结果、警告、错误和读回证据
```

### 3.2 服务器启动是惰性的

`CATIAMCPServer.setup()` 只创建 `FastMCP("CATIA MCP Server")` 并注册工具，不启动 CATIA。这样 MCP 可以先完成初始化和 `list-tools` 握手。

CATIA 连接延迟到首次需要 CATIA 的工具调用。`document.catia_start` 或其他工具中的 `ensure_connected()` 才会触发 COM 连接。

### 3.3 连接策略

`CATIAConnection.connect()` 的主要行为：

1. 检查是否安装了 pywin32 且当前为 Windows Python；
2. 调用 `pythoncom.CoInitialize()` 初始化当前线程的 COM；
3. 优先使用 `win32com.client.GetActiveObject("CATIA.Application")` 连接已运行的 CATIA；
4. 如果没有运行实例，则使用 `win32com.client.Dispatch("CATIA.Application")` 启动新实例；
5. 按 `visible` 参数设置 CATIA 可见性；
6. 将 COM Application 对象缓存到 `self.app`。

`disconnect()` 只释放 Python 对 COM 对象的引用并调用 `CoUninitialize()`；不会关闭 CATIA 进程。这一点很重要：断开 MCP 连接不等于退出 CATIA。

### 3.4 工具访问的 CATIA 对象

连接对象提供了统一入口：

- `catia`：CATIA Application；
- `documents`：打开文档集合；
- `active_document`：当前活动文档；
- `active_editor`：活动编辑器或查看器；
- `selection`：活动文档 Selection；
- `get_active_part_document()` / `get_active_part()`：活动 CATPart；
- `get_active_product_document()` / `get_active_product()`：活动 CATProduct；
- `get_active_drawing_document()`：活动 CATDrawing；
- `get_active_part_body()`：活动 PartBody；
- `get_origin_plane_object()` / `get_origin_plane_reference()`：XY、YZ、ZX 原始基准面；
- `get_or_create_hybrid_body()`：创建或取得几何图形集；
- `create_offset_plane_reference()`：创建可用于草图的真实偏置基准面；
- `refresh_display()` / `fit_all()`：刷新 CATIA 查看器。

### 3.5 COM 兼容和 CATIA 特殊接口

CATIA Automation 的实际 COM 返回值并不总是稳定地映射成 Python 类型。因此工具中大量存在以下策略：

- 使用 `win32com.client.Dispatch()` 将通用 COM 包装器转换为可调用接口；
- 使用 `gencache.EnsureDispatch()` 或类型库接口读取更具体的属性；
- 对 `CATSafeArrayVariant` 输出数组提供多种读取路径；
- 当 pywin32 无法直接读取数组时，通过 CATIA `SystemService.Evaluate` 执行一段 CATIA/VBScript 风格函数；
- 对 `DrawingView`、`DrawingDimension`、`GenerativeLinks` 等对象采用直接 COM、Evaluate 和 late-bound `DumbDispatch` 的回退方案；
- 对 CATIA 枚举、CATBSTR、拓扑查询字符串和本地化名称提供兼容处理。

### 3.6 事务、读回和回滚

许多工具不只是“调用一个 CATIA 方法然后返回成功”。它们会：

1. 记录操作前状态，例如对象数量、体积、参数值、位置、选择集或文件状态；
2. 创建或修改 CATIA 对象；
3. 调用 `Part.Update`、`UpdateObject` 或工程图更新；
4. 再次读取 CATIA 状态，确认数量、体积、尺寸、位置或边界确实变化；
5. 如果验证失败，尝试删除新对象、恢复参数或回滚位置；
6. 返回 `status`、`data`、`warnings` 等结构化结果。

这使 Codex 能够依据真实读回结果继续下一步，而不是仅凭 COM 调用没有抛异常就假设成功。

## 4. 各工具模块详细说明

下面的函数列表以对外 MCP 工具为主。每个模块内部还包含 `_success`、`_error`、`_get_connection`、`_active_document`、`_normalise_*`、`_describe_*`、`_rollback_*` 等私有函数，它们分别负责结果封装、连接检查、参数校验、COM 对象描述和失败回滚。

### 4.1 `document.py`：连接和文档生命周期

这是所有工作流的入口模块，负责准备 CATIA 文档上下文。

公开函数：

- `catia_start(visible=True)`：连接正在运行的 CATIA，或启动 CATIA V5；可设置窗口可见性。
- `catia_status()`：只读取连接状态、CATIA 标题、可见性、打开文档数和活动文档。
- `catia_disconnect()`：释放 Python COM 引用，不关闭 CATIA。
- `catia_new_part(name="MCP_Part")`：创建 CATPart，并设置 PartNumber。
- `catia_new_product(name="MCP_Product")`：创建 CATProduct，并设置根 Product 的 PartNumber。
- `catia_new_drawing()`：创建至少包含一个 Sheet 的 CATDrawing。
- `catia_open_document(file_path)`：打开本地 CATPart、CATProduct 或 CATDrawing。
- `catia_save_document(file_path="", overwrite=False)`：保存活动文档，或执行 Save As。
- `catia_close_document(save=False)`：可选保存后关闭活动文档。
- `catia_list_documents()`：列出当前打开的全部 CATIA 文档。
- `catia_get_active_document_info()`：读取活动文档名称、路径、类型、保存状态以及 Part/Product 信息。

典型用法：先 `catia_start`，再 `catia_new_part` 或 `catia_open_document`，之后根据文档类型调用草图、Part Design、测量或工程图工具。

### 4.2 `sketcher.py`：草图和基础二维几何

该模块将 CATIA Sketcher 的编辑会话封装成较简单的几何工具。它维护一个 `SketchSession`，负责打开草图、创建几何、关闭编辑状态并更新模型。

公开函数：

- `catia_create_sketch(plane="xy", sketch_name="", offset=0.0)`：在 XY/YZ/ZX 原始面或偏置面创建并打开草图。
- `catia_close_sketch(update=True)`：关闭当前草图编辑状态，并可更新模型。
- `catia_sketch_line(x1, y1, x2, y2)`：创建非零二维直线。
- `catia_sketch_rectangle(x1, y1, x2, y2)`：以两个对角点创建闭合矩形。
- `catia_sketch_centered_rectangle(width, height, center_x=0, center_y=0)`：创建中心矩形。
- `catia_sketch_circle(radius, center_x=0, center_y=0)`：创建圆。
- `catia_sketch_point(x, y)`：创建点。
- `catia_sketch_rounded_rectangle(width, height, radius, center_x=0, center_y=0)`：使用直线和圆弧创建圆角矩形轮廓。
- `catia_sketch_arc(center_x, center_y, radius, start_angle_deg, end_angle_deg)`：创建圆弧。
- `catia_sketch_get_geometry()`：读取当前打开草图中的几何元素、名称和类型。

该模块主要被 `part_design.py`、`product_modeling.py` 的高层建模工作流间接使用，也可以由 Codex 分步调用完成自定义轮廓。

### 4.3 `catia_sketch_constraint_tools.py`：草图约束

用于把几何从“画出来”变成可参数化、可驱动的草图。

- `catia_add_geometric_constraint(constraint_type, element_names, ...)`：添加水平、垂直、重合、相切、平行、垂直等几何关系。
- `catia_add_dimension_constraint(element_name, value_mm, constraint_type, ...)`：添加长度、半径或直径驱动尺寸。
- `catia_list_constraints()`：列出约束、约束类型、关联元素和可读状态。

常见顺序是：创建草图 → 创建几何 → 添加几何约束 → 添加尺寸约束 → 读取约束状态 → 关闭草图 → Pad/Pocket。

### 4.4 `sketch_utility_extensions.py`：镜像、修剪、延伸、阵列

该模块处理基础 Sketcher API 不方便直接完成的几何编辑。它通常先读取几何快照，再计算变换，然后重建副本或修改端点。

- `catia_mirror_sketch_geometry(sketch_name, element_names, axis_name, copy=True)`：关于草图中的轴线镜像一个或多个元素，可选择保留原几何。
- `catia_trim_extend_sketch_element(sketch_name, element_name, boundary_name, mode="trim", extend_side="nearest")`：把有限直线修剪到边界，或延伸到另一条直线的无限支撑线。
- `catia_pattern_sketch_elements(sketch_name, element_names, pattern_type="rectangular", count_x=3, count_y=1, spacing_x_mm=20, spacing_y_mm=20, circular_count=6, circular_radius_mm=50, center_x_mm=0, center_y_mm=0, angle_start_deg=0, angle_span_deg=360)`：创建矩形或圆周几何阵列。

内部函数会识别 Point2D、Line2D、Circle2D、Arc2D，读取端点、圆心、半径和参数范围，并使用镜像、平移或旋转变换生成新元素。

### 4.5 `part_design.py`：实体特征建模

这是从草图生成实体和切除特征的核心模块。

- `catia_pad(height, sketch_name="", direction="normal", symmetric=False, feature_name="")`：从草图创建 Pad；可指定方向、对称拉伸，并可验证实体体积增加。
- `catia_pocket(depth, sketch_name="", direction="normal", feature_name="", limit_type="dimension")`：从草图创建 Pocket；支持尺寸、`up_to_next`、`through_all` 等限制模式。
- `catia_circular_pad(radius, height, center_x=0, center_y=0, plane="xy", offset=0, ...)`：自动创建圆形草图并生成圆柱凸台，处理偏置面方向。
- `catia_cut_circular_hole(diameter, depth, center_x=0, center_y=0, plane="xy", offset=0, ...)`：创建圆孔并切除材料，默认支持验证 Through All 的材料移除。
- `catia_shaft(angle=360, sketch_name="", feature_name="", axis_mode="vertical", axis_sketch_name="", axis_element_name="")`：围绕垂直、水平或显式草图轴旋转生成实体。
- `catia_groove(angle=360, sketch_name="", feature_name="", axis_mode="vertical", axis_sketch_name="", axis_element_name="")`：围绕指定轴旋转切除材料。
- `catia_list_features()`：列出 PartBody 特征树中的形状特征，并返回当前实体体积。
- `catia_update_active_part()`：更新/重建活动 CATPart，并返回更新后的体积证据。

该模块的特点是对特征创建失败提供删除和状态回滚逻辑，并且可以用体积变化判断 Pad 是否真正增加材料、Pocket 是否真正去除材料。

### 4.6 `catia_advanced_feature_tools.py`：圆角、抽壳、实体阵列

- `catia_list_topology(kind, feature_name="", max_items=...)`：搜索活动 CATPart 中可用的边或面，返回稳定的选择器信息。
- `catia_add_fillet(edge_names, radius_mm, feature_name="")`：对一个或多个实体边添加恒定半径圆角。
- `catia_shell(thickness_mm, removed_face_names, feature_name="")`：抽壳并移除指定面。
- `catia_circular_pattern(feature_name, count, angle_deg, axis_name, pattern_name="")`：围绕指定轴对 PartBody 特征创建圆周阵列。

该模块使用拓扑查询、名称解析和 ShapeFactory，适合在实体已经存在且需要选择具体边/面时使用。

### 4.7 `product_modeling.py`：高层样例建模

该模块把草图、Pad、Pocket 等多个底层步骤合并成一次调用，适合快速生成标准测试模型。

- `catia_create_rounded_rect_slab(name="RoundedRectSlab", width=100, height=60, thickness=10, corner_radius=5, ...)`：创建圆角矩形板。
- `catia_create_rect_plate_with_holes(name="PlateWithHoles", width=100, height=60, thickness=10, holes=...)`：创建矩形板，并在一次高层流程中切除多个圆孔。
- `catia_create_cylinder(name="Cylinder", radius=10, height=20, ...)`：创建简单圆柱体。

内部 `build_outline`、`build_base`、`build_holes`、`build_circle` 等函数负责生成轮廓、实体基体和孔阵列；它们不是单独注册的 MCP 工具。

### 4.8 `hybrid_shape.py`：几何图形集和基准面

- `catia_create_point(x, y, z, point_name="", hybrid_body_name="")`：在顶层 Geometrical Set/HybridBody 中创建笛卡尔三维点。
- `catia_create_offset_plane(base_plane="xy", offset=0.0, plane_name="", hybrid_body_name="")`：从 XY、YZ 或 ZX 原始基准面创建真实偏置面。

偏置面工具很重要，因为草图不能总是可靠地使用临时引用；连接管理器中的 `create_offset_plane_reference()` 会创建、追加并更新真实 HybridShape 平面，再返回可用于草图的引用。

### 4.9 `catia_surface_tools.py`：GSD 曲面

- `catia_create_loft(section_names, guide_names=None, feature_name="MCP_Loft")`：根据命名截面曲线和可选导引曲线创建多截面放样曲面。
- `catia_close_surface(surface_name, feature_name="MCP_CloseSurface", ...)`：封闭水密曲面，并把结果加入 PartBody 形成实体。
- `catia_join_surfaces(surface_names, feature_name="MCP_Join", tolerance=...)`：把多个命名曲线或曲面连接成一个 GSD Join。

流程通常是：先用 HybridShape 或其他工具创建几何参考 → Join/Loft → 检查连接容差 → Close Surface → PartBody 实体化。

### 4.10 `advanced_surface_continuity.py`：连续性过渡面和质量分析

- `create_g2_bridge_surface(edge1_name, support1_name, edge2_name, support2_name, ...)`：在两个曲线及其支撑面之间创建 HybridShapeBlend 过渡面，并通过连续性等级、耦合方式、张力/参数等选项控制过渡质量。
- `analyze_surface_quality(surface_name, analysis_type="both", ...)`：读取 CATIA 可通过 Automation 暴露的曲面测量信息，例如边界、长度、面积、质心或其他可访问指标。

该模块强调“诚实返回可自动化访问的测量”，不会把 CATIA GUI 中无法通过当前 COM 接口读取的高级质量指标伪装成有效结果。

### 4.11 `assembly.py`：装配结构和组件定位

- `catia_add_component(file_path, instance_name="", ...)`：向活动 CATProduct 添加一个 CATPart 或 CATProduct 文件。
- `catia_list_components(recursive=False, max_depth=20, ...)`：列出直接子组件，或递归列出装配树；返回名称、PartNumber、源文件、层级和位置矩阵等信息。
- `catia_move_component(component_name, tx=0, ty=0, tz=0, ...)`：对直接组件执行增量平移，并读回实际位置。
- `catia_rotate_component(component_name, axis="z", angle_deg=0, coordinate_system="local", ...)`：围绕组件自身或父坐标系的轴进行增量旋转。

内部逻辑会读取和验证 12 元素位置矩阵，检查旋转矩阵正交性、平移误差和旋转角误差，并在必要时尝试位置回滚。

### 4.12 `measurement.py`：参数和总体惯性

- `catia_list_parameters(name_contains="", limit=200, ...)`：列出活动 CATPart 参数、值、单位、类型和元数据。
- `catia_set_parameter(name, value, unit="", ...)`：给指定参数赋数值，可显式指定单位，并验证赋值后的有效值。
- `catia_get_inertia(density_kg_m3=0.0, ...)`：测量活动 PartBody 的体积、质量、表面积、重心、惯性矩、主惯性轴和主惯性矩；密度参数可用于计算质量。
- `catia_measure_distance_by_name(element1_name, element2_name, ...)`：通过名称解析两个 CATPart 元素，使用 SPA Workbench 测量最小距离。

该模块对 CATIA 的数组输出提供直接 COM、类型库和 `SystemService.Evaluate` 多重策略，特别针对惯性矩阵和主轴数据。

### 4.13 `catia_measurement_tools.py`：厚度和半径

- `catia_measure_thickness(face1_name, face2_name, ...)`：测量两个 CATPart 面引用之间的最小距离，适合检查壁厚或间隙。
- `catia_measure_radius(edge_or_circle_name, occurrence=1, ...)`：测量圆边、圆柱面或球面引用的半径。

它是一个较聚焦的测量模块，与 `measurement.py` 的通用参数、惯性和距离测量互补。

### 4.14 `catia_material_appearance_tools.py`：颜色、透明度和材料

- `catia_set_color(r, g, b, opacity=255, target_scope="part", target_object_name="", occurrence=1, ...)`：对活动 CATIA 对象或指定对象设置 RGB 颜色和透明度。
- `catia_set_material(material_name, family_name="", apply_to="part", catalog_path="", ...)`：从 CATMaterial 目录搜索材料并应用到 Part、Body、Product 或其他支持材料管理器的对象。

材料工具会处理 CATMaterial 目录路径、CATIA 环境变量、打开/关闭材料目录文档、材料族和目标对象解析，并尽量保护活动文档上下文。

### 4.15 `export.py`：导出、截图和查看器

- `catia_export(file_path, format_name="", overwrite=False, ...)`：导出活动文档，支持按扩展名或显式格式判断；具有覆盖保护和输出文件验证。
- `catia_screenshot(file_path, overwrite=False, ...)`：截取活动 CATIA Viewer，并验证截图文件是否生成。
- `catia_fit_all()`：让活动查看器适配所有可见几何。
- `catia_set_view(view="isometric")`：设置并验证等轴测、前视、后视、左视、右视、顶视、底视等标准视角。

该模块用于最终交付和可视化检查，也常被建模或工程图工作流调用。

### 4.16 `drafting.py`：三视图工程图和基础标注

- `catia_create_3view_drawing_from_file(model_path, paper_size="A3", orientation="landscape", ...)`：打开模型或使用模型路径，创建包含 Front/Top/Right 的验证型三视图工程图。
- `catia_create_3view_drawing_from_active_model(paper_size="A3", orientation="landscape", ...)`：从当前活动模型生成投影三视图。
- `catia_add_3view_to_existing_drawing(model_path, drawing_path="", ...)`：把模型三视图加入已有 CATDrawing 或模板。
- `catia_generate_drawing_dimensions()`：从可用的三维约束或投影信息生成并验证工程图尺寸。
- `catia_add_drawing_text(text, x=20, y=20, ...)`：在工程图视图中添加可编辑文字，并验证对象数量变化。
- `catia_add_title_block(title="", part_number="", revision="", author="", ...)`：在 Background View 中添加纸张尺寸感知的标题栏。
- `catia_add_engineering_notes(dimension_notes=None, tolerance_notes=None, material_notes=None, ...)`：添加多行工程备注。
- `catia_add_gdt_note(feature, control, tolerance, datum="", ...)`：以可编辑文字形式添加人类可读的 GD&T 说明。
- `catia_save_active_drawing_as(path, overwrite=False)`：保存活动 CATDrawing 并验证输出文件。
- `catia_export_active_drawing(path, format_name="pdf", overwrite=False)`：把活动工程图导出为 PDF、DWG 或 DXF。

`drafting.py` 更偏向完整工程图工作流；更底层、更原生的尺寸、公差、剖视图和 GD&T 在 `catia_drawing_annotation_tools.py` 中实现。

### 4.17 `catia_2d_dimensions.py`：二维几何和关联尺寸

- `catia_list_2d_drawing_geometry(view_name="", max_items=500)`：列出 DrawingView 中可选择的二维几何及局部坐标。
- `catia_add_2d_drawing_dimension(kind, element1, element2, position_x=None, position_y=None, ...)`：创建、放置并验证一个关联二维尺寸。
- `catia_add_2d_drawing_dimensions_batch(dimensions, view_name="", stop_on_error=True)`：按规格字典批量创建二维尺寸。
- `catia_list_2d_drawing_dimensions(view_name="")`：列出尺寸值、类型、位置和状态。
- `catia_auto_dimension_drawing(view_names=None, generate_from_3d_constraints=True, ...)`：生成当前条件下可合理证明的原生尺寸集合。
- `catia_audit_dimension_completeness(expected_dimensions=None, ...)`：审核已有原生尺寸、公差和调用方提供的预期尺寸计划。
- `catia_edit_2d_drawing_dimension(dimension, view_name="", position_x=None, position_y=None, tolerance_upper=None, tolerance_lower=None, ...)`：移动或修改尺寸样式、文字和数值公差。
- `catia_remove_2d_drawing_dimension(dimension, view_name="")`：按一基索引或精确名称删除尺寸并验证数量变化。

该模块会区分点、线、圆、弧、轮廓和辅助几何，避免把构造点误判为轮廓对象；它还会读取 `DrawingView.Size` 计算默认尺寸锚点。

### 4.18 `catia_drawing_annotation_tools.py`：原生工程图标注

- `catia_add_linear_dimension(view_name, point1_coords, point2_coords, dimension_name="", position_coords=None, ...)`：创建基于两点的原生线性尺寸。
- `catia_create_dimension_tolerance(view_name, dimension_name, upper_tolerance, lower_tolerance, display_mode=...)`：修改现有 DrawingDimension 的数值公差并读回验证。
- `catia_create_section_view(parent_view_name, cut_line_points, section_name="", coordinate_mode=..., ...)`：创建并等待验证生成式剖视图，复制父视图的生成链接并检查剖切线是否与父视图相交。
- `catia_create_gdt_frame(view_name, symbol_type, tolerance_value, datum_references=None, position_coords=None, ...)`：创建原生 GD&T 特征控制框或在能力不足时返回明确错误证据。

该模块针对经典 CATDrawing Automation 的特殊接口，内部包含 CATBSTR、late-bound `DumbDispatch`、GenerativeLinks 和剖视图生成轮询等兼容逻辑。

### 4.19 `smart_annotation_layout.py`：布局分析和自动修复

- `verify_annotations_within_sheet_safe_area(sheet_index=None, requested_sheet_margin_mm=15, inner_frame_inset_mm=..., include_dimensions=True, include_texts=True, include_view_geometry=True, attempt_repair=True, strict_readback=True, exclude_system_views=True)`：检查模型视图、尺寸值框和文字是否在图纸安全区域内，并可尝试修复。
- `analyze_annotation_layout(view_name=None, sheet_index=None, tolerance_mm=1.5, include_dimensions=True)`：只读取并分析文字/尺寸边界和冲突，不修改 CATIA。
- `auto_arrange_dimensions(view_name=None, sheet_index=None, spacing_mm=8, tolerance_mm=2, direction="horizontal", align_to="bottom", readback_tolerance_mm=0.05, atomic=True, strict_readback=True)`：按边界框精确排列尺寸，支持事务性回滚。
- `fix_overlapping_annotations(view_name=None, sheet_index=None, tolerance_mm=1.5, max_iterations=20, move_step_mm=5, include_dimensions=True, max_total_displacement_mm=40, atomic=True, strict_readback=True)`：在位移上限内移动文字，减少文字与尺寸重叠，并进行读回验证。

该模块定义 `AnnotationBoundingBox`、`LayoutResult`、文字记录和尺寸记录，用纸张坐标计算边界、间距、冲突方向和可移动距离。

### 4.20 `drawing_template_tools.py`：图框、标题栏和模板

- `get_title_block_properties(sheet_index=None)`：读取标题栏中的 DrawingText 和 DrawingTable 单元格。
- `set_title_block_properties(properties, sheet_index=None, ...)`：批量更新或创建标题栏字段，并验证结果。
- `load_drawing_frame(template_path="", replace_existing=True, ...)`：将已验证模板图框复制到目标 Sheet，支持替换保护。
- `detect_projection_standard(sheet_index=None)`：检测第一角或第三角投影法。
- `audit_drawing_template(template_path="", ...)`：审核模板的 Sheet、视图、图框、标题栏、投影法和可编辑对象，不一定保存修改。
- `list_drawing_text_items(sheet_index=None, include_all_views=True, ...)`：列出所有可编辑 DrawingText 和 DrawingTable 单元格，并分配稳定 `item_id`。
- `set_drawing_text_items(updates, atomic=True, ...)`：按稳定 ID 更新任意文字或表格单元格。
- `set_lowercase_title_placeholders(values, sheet_index=None, ...)`：只替换精确匹配的小写模板占位符，不影响其他文本。
- `create_clean_drawing_template(output_path, source_template_path="", ...)`：创建并验证干净的可复用 CATDrawing 模板副本。
- `create_drawing_from_template(output_path, template_path="", ...)`：复制受管理模板、清理并打开新的 CATDrawing。

这是模板层；它通常与 `drafting.py` 的三视图生成、`catia_2d_dimensions.py` 的尺寸生成和 `smart_annotation_layout.py` 的布局检查组合使用。

### 4.21 `__init__.py` 和 `readme.txt` 的补充说明

`__init__.py` 的作用是标记工具包并说明自动发现约定，没有注册 CATIA 操作。`readme.txt` 是早期中文功能摘要，提到的模块包括文档、草图、Part Design、测量、装配、工程图、导出和 HybridShape，但它没有覆盖当前新增的曲面、材料、模板、布局和高级标注模块。

## 5. 模块之间如何协同工作

### 5.1 建模工作流

一个典型实体建模任务可能按以下顺序组合：

```text
document.catia_start
  → document.catia_new_part
  → sketcher.catia_create_sketch
  → sketcher.catia_sketch_rectangle / circle / line
  → catia_sketch_constraint_tools.catia_add_geometric_constraint
  → catia_sketch_constraint_tools.catia_add_dimension_constraint
  → sketcher.catia_close_sketch
  → part_design.catia_pad / catia_pocket
  → catia_advanced_feature_tools.catia_add_fillet / catia_shell
  → part_design.catia_update_active_part
  → measurement.catia_get_inertia
  → export.catia_screenshot / catia_export
```

其中，草图模块负责二维轮廓，约束模块负责参数化，Part Design 负责实体特征，测量模块负责结果确认，导出模块负责交付文件。

### 5.2 曲面工作流

```text
hybrid_shape.catia_create_point / catia_create_offset_plane
  → catia_surface_tools.catia_join_surfaces / catia_create_loft
  → advanced_surface_continuity.create_g2_bridge_surface
  → advanced_surface_continuity.analyze_surface_quality
  → catia_surface_tools.catia_close_surface
  → part_design.catia_update_active_part
```

### 5.3 装配工作流

```text
document.catia_new_product
  → assembly.catia_add_component
  → assembly.catia_list_components
  → assembly.catia_move_component / catia_rotate_component
  → measurement.catia_measure_distance_by_name（在零件文档中检查几何距离）
  → export.catia_screenshot / catia_export
```

装配工具读取 Product 的组件树和位置矩阵；如果需要修改零件内部几何，则需要切换到对应 CATPart 文档，再使用草图或 Part Design 工具。

### 5.4 工程图工作流

```text
document.catia_open_document 或 drafting.catia_create_3view_drawing_from_file
  → drawing_template_tools.create_drawing_from_template / load_drawing_frame
  → drafting.catia_create_3view_drawing_from_active_model
  → catia_2d_dimensions.catia_list_2d_drawing_geometry
  → catia_2d_dimensions.catia_add_2d_drawing_dimension 或 catia_auto_dimension_drawing
  → catia_drawing_annotation_tools.catia_create_dimension_tolerance
  → catia_drawing_annotation_tools.catia_create_section_view
  → catia_drawing_annotation_tools.catia_create_gdt_frame
  → drawing_template_tools.set_title_block_properties
  → smart_annotation_layout.analyze_annotation_layout
  → smart_annotation_layout.auto_arrange_dimensions
  → smart_annotation_layout.fix_overlapping_annotations
  → drafting.catia_save_active_drawing_as
  → drafting.catia_export_active_drawing
```

`drafting.py` 是较高层的工程图编排入口；`catia_2d_dimensions.py` 和 `catia_drawing_annotation_tools.py` 提供更细粒度、原生和可验证的标注操作；`drawing_template_tools.py` 负责模板和标题栏；`smart_annotation_layout.py` 负责几何布局质量。

### 5.5 检查和交付工作流

典型的自动化交付不是只执行建模命令，而是：

1. 读取活动文档信息，确认文档类型；
2. 创建或修改 CATIA 对象；
3. 更新 Part 或 Drawing；
4. 读取特征树、体积、参数、边界、位置或尺寸；
5. 检查是否出现错误、警告或不支持的能力；
6. 保存 CATPart/CATProduct/CATDrawing；
7. 导出 PDF/DWG/DXF 或截图；
8. 返回输出路径和验证结果。

## 6. 可以控制 CATIA 实现的能力边界

### 6.1 已覆盖的主要 CATIA 能力

按源码可以确认已经覆盖：

- 文档：CATPart、CATProduct、CATDrawing 的创建、打开、保存、关闭和枚举；
- Part Design：Pad、Pocket、旋转实体、旋转切除、圆角、抽壳、圆周阵列；
- Sketcher：点、线、圆、圆弧、矩形、圆角矩形、约束、镜像、修剪、延伸、阵列；
- GSD：点、偏置基准面、Join、Loft、Close Surface、Blend/G2 过渡面；
- Assembly Design：组件添加、递归树读取、位置矩阵、平移和旋转；
- Measure：参数、单位、体积、质量、面积、重心、惯性、距离、厚度、半径；
- Appearance/Material：颜色、透明度、CATMaterial 材料应用；
- Drafting：三视图、尺寸、尺寸公差、剖视图、文字、标题栏、工程备注、GD&T；
- 模板：图框、标题栏字段、投影法检测、模板审计和文本占位符；
- Layout：安全区域检查、尺寸自动排列、文字重叠修复；
- 输出：截图、Fit All、标准视角、CAD 文件和 PDF/DWG/DXF 导出。

### 6.2 未在这些模块中直接看到的能力

审阅范围内没有发现针对以下内容的独立公开 MCP 工具，除非由其他 CATIA Automation 调用间接完成：

- CATIA GUI 菜单、工具栏、鼠标点击和任意屏幕坐标级操作；
- 完整的自由曲面控制点编辑、复杂曲面光顺报告或所有 Generative Shape Design 命令；
- 装配约束（Fix、Coincidence、Contact、Offset 等）的完整建模接口；
- DMU、运动仿真、碰撞检查、有限元分析；
- CATPart 与 CATProduct 的完整批量属性管理；
- CATIA 许可证配置、Workbench 切换的完整自动化封装；
- CATDrawing 中所有可能的符号库和语义 PMI 类型。

这不表示 CATIA 本身做不到，而是当前 `tools` 目录没有把这些能力作为稳定、公开的 MCP 工具提供。

## 7. 使用时的重要前置条件和限制

- 必须在 Windows 上运行，并安装 pywin32；
- CATIA V5 必须已安装、授权并注册为 `CATIA.Application` COM 服务；
- 工具通常依赖活动文档类型：Part 工具需要活动 CATPart，装配工具需要活动 CATProduct，工程图工具需要活动 CATDrawing；
- 名称解析很重要。很多高级操作通过特征名、边名、面名、视图名或尺寸名寻找对象；
- CATIA COM 对数组、枚举、BSTR、拓扑查询和 GenerativeLinks 的返回形式可能受版本、pywin32 包装器和 CATIA 状态影响；
- 工具中的回滚主要针对本次调用创建或修改的对象，不能替代 CATIA 文件级版本控制；
- 保存、导出、关闭和材料目录操作可能改变外部文件或 CATIA 文档状态，调用前应明确路径和覆盖策略；
- `catia_disconnect` 不会退出 CATIA；若需要退出 CATIA，当前目录没有看到对应的公开工具。

## 8. 总结

这套 CATIA MCP 的核心设计是“自然语言任务 → MCP 工具 schema → Python 工具函数 → 共享 COM 连接 → CATIA Automation → 读回验证”。

它不是一个单一的大宏，而是一组按领域拆分的工具：文档模块负责上下文，草图和约束模块负责轮廓，Part Design 和曲面模块负责几何，装配模块负责产品结构，测量模块负责证据，工程图和模板模块负责制造文档，布局模块负责可读性，导出模块负责交付。

因此，Codex 可以像调用一组有类型参数的 CAD API 一样控制 CATIA：先读取状态和对象，再进行分步建模，之后用测量和读回结果核验，最后保存和导出。对于复杂任务，最可靠的方式是让 Codex 组合多个小工具，保持每一步都有明确的前置文档、对象名称、更新动作和验证结果。
