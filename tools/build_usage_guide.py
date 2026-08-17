#!/usr/bin/env python3
"""Build the Chinese Word usage guide for review-schematic-datasheets."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "review-schematic-datasheets-使用说明.docx"
BLUE = "2E74B5"
DARK = "1F4D78"
LIGHT = "E8EEF5"
PALE = "F4F6F9"
MUTED = "667085"
FONT = "Microsoft YaHei"
CONTENT_DXA = 9360


def set_font(run, size=11, bold=False, color="000000", italic=False):
    run.font.name = FONT
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
    run._element.rPr.rFonts.set(qn("w:ascii"), FONT)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths):
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.first_child_found_in("w:tblInd")
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            cell.width = Inches(width / 1440)
            tc_w = cell._tc.get_or_add_tcPr().first_child_found_in("w:tcW")
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    marker = OxmlElement("w:tblHeader")
    marker.set(qn("w:val"), "true")
    tr_pr.append(marker)


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        set_cell_shading(cell, LIGHT)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        set_font(p.add_run(header), 9.5, True, DARK)
    set_repeat_header(table.rows[0])
    for values in rows:
        cells = table.add_row().cells
        for index, value in enumerate(values):
            p = cells[index].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            set_font(p.add_run(str(value)), 9.2)
    set_table_geometry(table, widths)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_numbering(doc):
    numbering = doc.part.numbering_part.element
    for num_id, abstract_id, fmt, text, left, hanging in (
        (90, 90, "bullet", "•", 540, 270), (91, 91, "decimal", "%1.", 540, 270)
    ):
        abstract = OxmlElement("w:abstractNum")
        abstract.set(qn("w:abstractNumId"), str(abstract_id))
        lvl = OxmlElement("w:lvl")
        lvl.set(qn("w:ilvl"), "0")
        start = OxmlElement("w:start"); start.set(qn("w:val"), "1"); lvl.append(start)
        num_fmt = OxmlElement("w:numFmt"); num_fmt.set(qn("w:val"), fmt); lvl.append(num_fmt)
        lvl_text = OxmlElement("w:lvlText"); lvl_text.set(qn("w:val"), text); lvl.append(lvl_text)
        suff = OxmlElement("w:suff"); suff.set(qn("w:val"), "tab"); lvl.append(suff)
        p_pr = OxmlElement("w:pPr")
        tabs = OxmlElement("w:tabs"); tab = OxmlElement("w:tab"); tab.set(qn("w:val"), "num"); tab.set(qn("w:pos"), str(left)); tabs.append(tab); p_pr.append(tabs)
        ind = OxmlElement("w:ind"); ind.set(qn("w:left"), str(left)); ind.set(qn("w:hanging"), str(hanging)); p_pr.append(ind)
        lvl.append(p_pr); abstract.append(lvl); numbering.append(abstract)
        num = OxmlElement("w:num"); num.set(qn("w:numId"), str(num_id))
        abs_id = OxmlElement("w:abstractNumId"); abs_id.set(qn("w:val"), str(abstract_id)); num.append(abs_id); numbering.append(num)


def add_list_item(doc, text, numbered=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    p_pr = p._p.get_or_add_pPr()
    num_pr = OxmlElement("w:numPr")
    ilvl = OxmlElement("w:ilvl"); ilvl.set(qn("w:val"), "0")
    num_id = OxmlElement("w:numId"); num_id.set(qn("w:val"), "91" if numbered else "90")
    num_pr.extend([ilvl, num_id]); p_pr.append(num_pr)
    set_font(p.add_run(text), 11)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.add_run(text)
    return p


def add_body(doc, text, bold_prefix=""):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.25
    if bold_prefix and text.startswith(bold_prefix):
        set_font(p.add_run(bold_prefix), 11, True, DARK)
        set_font(p.add_run(text[len(bold_prefix):]), 11)
    else:
        set_font(p.add_run(text), 11)
    return p


def add_code(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.18)
    p.paragraph_format.right_indent = Inches(0.18)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(7)
    p_pr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), "F2F4F7"); p_pr.append(shd)
    run = p.add_run(text)
    run.font.name = "Consolas"; run.font.size = Pt(9); run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    return p


def add_callout(doc, label, text, fill=PALE):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.12)
    p.paragraph_format.right_indent = Inches(0.12)
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.2
    p_pr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), fill); p_pr.append(shd)
    set_font(p.add_run(label + "  "), 10.5, True, DARK)
    set_font(p.add_run(text), 10.5)


def configure_styles(doc):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = FONT; normal.font.size = Pt(11); normal.font.color.rgb = RGBColor(0, 0, 0)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    for name, size, color, before, after in (
        ("Heading 1", 16, BLUE, 18, 10), ("Heading 2", 13, BLUE, 14, 7), ("Heading 3", 12, DARK, 10, 5)
    ):
        style = styles[name]
        style.font.name = FONT; style.font.size = Pt(size); style.font.bold = True; style.font.color.rgb = RGBColor.from_string(color)
        style._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        style.paragraph_format.space_before = Pt(before); style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True


def configure_section(section):
    section.page_width = Inches(8.5); section.page_height = Inches(11)
    section.top_margin = Inches(1); section.bottom_margin = Inches(1)
    section.left_margin = Inches(1); section.right_margin = Inches(1)
    section.header_distance = Inches(0.492); section.footer_distance = Inches(0.492)
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_font(header.add_run("review-schematic-datasheets · 使用说明"), 8.5, False, MUTED)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(footer.add_run("面向各类电子设计的证据驱动原理图与器件资料审查"), 8.5, False, MUTED)


def build():
    doc = Document()
    configure_styles(doc)
    configure_section(doc.sections[0])
    add_numbering(doc)

    # Editorial-cover opening, resolved as a named override to compact_reference_guide.
    for _ in range(5):
        doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(p.add_run("CODEX SKILL 使用手册"), 11, True, BLUE)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(8)
    set_font(p.add_run("review-schematic-datasheets"), 27, True, DARK)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(28)
    set_font(p.add_run("从项目用途界定到 S1–S4 报告、Cadence PST 与专项验证的完整流程"), 13, False, MUTED)
    add_callout(doc, "适用读者", "第一次使用该 Skill 的硬件工程师、评审组织者，以及需要向团队演示审查方法的人。")
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(36)
    set_font(p.add_run("版本 1.2 · 2026-08-17"), 10, False, MUTED)
    doc.add_page_break()

    add_heading(doc, "1. 先认识它：能做什么，不能做什么")
    add_body(doc, "这个 Skill 适用于各类电子原理图，包括电源、模拟、数字、嵌入式、传感、控制、通信、高速、混合信号和 RF/微波设计。它先界定项目用途、工作条件与验收标准，再把原理图 PDF、连接网表、可选 BOM/装配变体和制造商官方资料放进同一条证据链。")
    add_table(doc, ["它会做", "它不会做"], [
        ("先确认用途、工况和验收标准；核对 PDF/网表/BOM；解析连接；确认完整型号；检索官方资料；输出 S1–S4 报告", "不直接修改原理图；不猜型号；不把相似器件资料套用；不把低置信度判断写成事实"),
        ("按项目需求选择检查类别；区分原理图可确认、布局/仿真/实测依赖；保留问题关闭历史", "不凭原理图宣称用途适配、安全、EMC、RF、SI、热、封装方向或系统级性能已经通过"),
    ], [4680, 4680])
    add_callout(doc, "核心原则", "网表是连接权威，PDF 是页码、符号、层次和设计意图证据。任何 PDF 连接结论都必须用网表交叉确认。", "EAF2F8")

    add_heading(doc, "2. 准备输入材料")
    add_table(doc, ["材料", "必要性", "准备要求"], [
        ("原理图 PDF", "必需", "完整导出、页码可见；优先包含设计名、版本、日期"),
        ("对应网表", "必需", "必须来自同一版源设计；KiCad XML、规范 CSV/TSV，或 Cadence PST 解析结果"),
        ("BOM/装配表", "推荐", "保留完整位号、制造商、完整订货型号、封装、Variant、Fitted/DNP"),
        ("项目用途与要求", "强烈推荐", "系统角色、工作/异常状态、输入输出范围、负载、接口、环境、安全/法规、可靠性和验收阈值"),
        ("官方资料", "可选", "已有 Datasheet、Design Guide、Errata、S 参数、IBIS/SPICE 等"),
        ("跨板/布局证据", "按需", "连接器映射、PCB/库、Stackup、FPGA 型号/封装/XDC/Bank 电压"),
    ], [1800, 1200, 6360])
    add_list_item(doc, "把同一发布包的 PDF、网表和 BOM 放在一个明确目录中。", True)
    add_list_item(doc, "写清项目用途、目标装配变体、工作/异常模式、配套系统、环境约束和验收要求。", True)
    add_list_item(doc, "Cadence 项目保留 pstxnet.dat、pstxprt.dat、pstchip.dat 和 netlist.log。", True)
    add_list_item(doc, "对每个输入保留文件名、版本、导出日期和 SHA-256。", True)

    add_heading(doc, "3. 如何触发 Skill")
    add_body(doc, "在同一任务中上传 PDF 和网表，说明项目要实现什么、如何使用、有哪些工作和异常状态、适用环境及验收标准，再提出检查连接、查器件手册、识别设计问题、优化电路或生成审查报告。只上传 PDF 而没有网表时，Skill 应提示连接证据不足，而不是继续猜测。")
    add_code(doc, "请使用 $review-schematic-datasheets 审查这份原理图 PDF、对应网表和 BOM。该板用于 24 V 工业传感器采集与阀门控制，工作温度 -20～70 ℃，目标变体为 PROD。先确认项目用途、工况、验收标准及三类工件是否同版，再检查电源、模拟精度、隔离、接口、失效安全和保护，按 S1–S4 输出报告。")
    add_code(doc, "请审查这套 Cadence PST 原理图。使用 $cadence-schematic-parser 生成规范连接模型，再用 $review-schematic-datasheets 检查 PDF/网表/BOM 一致性；保留 ORCAP 告警并区分明确错误、待人工确认和资料缺失。")
    add_code(doc, "这是 1–10 GHz 载波、100 ns 包络的微波注入实验板。请额外检查注入/监测/远端采样旁路、器件 SRF/S 参数、差分链路、测量带宽和 VNA S11/S21 验证计划；不要把 100 ns 包络当成单极性高压脉冲。")

    add_heading(doc, "4. 完整运行流程")
    steps = [
        "用途与需求门禁：明确系统角色、用户场景、工作/异常状态、电气边界、环境与安全约束、验收标准；缺失项标为 requirement-missing。",
        "输入盘点：记录每个工件的哈希、版本、导出日期、设计名和目标变体。",
        "一致性门禁：检查 PDF↔网表版本、网表↔BOM 位号集合、型号/封装冲突和跨板身份。",
        "连接建模：解析器件、物理引脚、网络、引脚功能和电气类型；PDF 连接逐项回查网表。",
        "器件身份：只接受明确制造商和完整订货型号；VALUE、库符号、封装或系列前缀不能代替 MPN。",
        "官方资料台账：优先制造商 Datasheet、Design Guide、Reference Manual、App Note、Errata、Reference Design。",
        "分类审查：从实际设计与用途选择电源、模拟/传感、控制、数字/嵌入式、时钟、接口、隔离/安全、EMC、高速或 RF/微波等检查；不固定套用某一领域。",
        "证据分层：区分 schematic-confirmable、layout-dependent、simulation-dependent、measurement-dependent、requirement-missing。",
        "问题分级：严重度 S1–S4、置信度、判定三轴独立；每项给出关闭或推翻所需证据。",
        "版本复核：设计修改后重新从同一源版本导出 PDF/PST/BOM，生成 delta 并复核变更。",
    ]
    for item in steps:
        add_list_item(doc, item, True)

    add_heading(doc, "5. Cadence PST 项目的推荐路径")
    add_body(doc, "Cadence 的 PST 展开网表先由专门解析器处理。本 Skill 不复制这套解析逻辑，而是消费稳定输出并进行审查门禁。")
    add_table(doc, ["阶段", "输入/输出", "必须关注"], [
        ("Cadence 解析", "pstxnet.dat、pstxprt.dat、pstchip.dat、netlist.log → cadence_design.json/CSV", "validation_errors、原生 warnings、物理引脚保真"),
        ("审查建模", "cadence_connections.csv + cadence_design.json + PDF + BOM → analysis.json", "版本、位号集合、身份冲突、结构性候选问题"),
        ("人工复核", "PDF 页面 + 网表路径 + 官方资料", "ORCAP-36038 检查真实连接；ORCAP-36042 只保留日志，不自动判错"),
    ], [1700, 4160, 3500])
    add_code(doc, "python scripts/analyze_design_inputs.py --pdf schematic.pdf --netlist cadence_connections.csv --bom bom.csv --cadence-json cadence_design.json --output analysis.json")
    add_callout(doc, "重要", "Cadence PST 通常没有可靠版本字段。版本未知时必须显式写入限制；位号集合匹配也不能单独证明同版。", "FFF4E5")

    add_heading(doc, "6. 如何读 analysis.json 和报告")
    add_table(doc, ["字段/章节", "读法"], [
        ("artifact_consistency", "先看 revision、reference_sets、identity_conflicts；不通过时不要直接进入设计结论"),
        ("unresolved_parts", "型号不完整或有冲突的待确认清单；不能据此套用同系列资料"),
        ("structural_findings", "单节点网、重复节点、可能多驱动等候选项；必须结合设计意图人工确认"),
        ("cadence", "解析校验、告警代码和处置语义；有 validation_errors 时连接结论阻断"),
        ("问题明细", "每项应同时包含严重度、置信度、判定、验证类别和关闭证据"),
        ("官方资料台账", "核对制造商、完整型号、封装/引脚数、文档号、版本、日期、官方链接和覆盖状态"),
    ], [2400, 6960])
    add_table(doc, ["维度", "含义", "不要混淆"], [
        ("严重度 S1–S4", "后果与可信发生可能性", "不是证据充分程度"),
        ("置信度 High/Medium/Low", "结论证据质量", "低置信度不能写成事实"),
        ("判定", "明确错误 / 待人工确认 / 资料缺失", "后两类不计入明确错误总数"),
        ("验证类别", "原理图 / 布局 / 仿真 / 实测 / 要求缺失", "标明结论应在哪里被证实"),
    ], [1800, 3800, 3760])

    add_heading(doc, "7. 按项目用途加载专项检查")
    add_body(doc, "通用门禁通过后，只加载与实际电路和项目用途有关的专项模块。RF/微波是其中一个可选域，不是该 Skill 的默认边界。")
    add_table(doc, ["项目类型/用途", "重点补充检查", "典型关闭证据"], [
        ("电源与功率", "拓扑、环路、启动/关断、瞬态、热、磁性器件、保护和降额", "仿真、纹波/瞬态/热测试、SOA 与器件曲线"),
        ("模拟、传感与控制", "精度、噪声、带宽、稳定性、校准、执行器能量、失效安全", "误差预算、环路仿真、校准和响应/故障测试"),
        ("数字、嵌入式与存储", "电源时序、复位、启动配置、Bank/电平、存储拓扑、调试和固件假设", "时序/约束、启动掉电测试、固件配置记录"),
        ("接口、高速与通信", "共模、电平、终端、回流、极性、ESD、隔离、协议和跨板映射", "眼图/BER、协议、EMC、绝缘或接口互操作测试"),
        ("安全、EMC 与环境", "爬电间隙、隔离、接地屏蔽、浪涌/EFT/ESD、单故障、温湿度与寿命", "适用标准条款、布局证据、型式/预一致性和环境测试"),
        ("RF/微波与纳秒事件", "激励定义、参考面、注入/监测旁路、SRF/S 参数、带宽和功率边界", "VNA S11/S21、功率分级、频域/时域测量和校准记录"),
    ], [1900, 4300, 3160])
    add_callout(doc, "专项模块原则", "先用项目用途决定需要证明什么，再选择数据手册、仿真、布局或实测证据。未给出验收阈值时，不替用户发明通过标准。", "EAF2F8")

    add_heading(doc, "8. 常见异常与正确处理")
    add_table(doc, ["异常", "Skill 应如何处理"], [
        ("PDF 与网表版本不同", "阻断设计结论，列出差异并要求同版文件"),
        ("版本字段缺失", "继续时声明限制；交叉文件结论标待人工确认"),
        ("型号只有系列名/通配符", "不得猜测；列出缺失后缀、封装、温度等级等"),
        ("BOM 与网表 MPN/封装冲突", "保留两端原值，不静默覆盖；按位号逐项确认"),
        ("BOM 多/少位号", "区分 netlist-only、BOM-only 和大小写差异；结合装配变体解释"),
        ("PDF 页面无可提取文字", "强制渲染并逐页视觉检查，不以 OCR/文本为空推断空白"),
        ("Cadence 解析校验失败", "连接审查阻断；先修复/解释解析问题"),
        ("官方资料无法获取", "记录缺失，不用来源不明镜像替代"),
        ("客户要求发生变化", "保留旧问题历史，写明新要求、关闭原因和日期"),
    ], [2700, 6660])

    add_heading(doc, "9. 一套可直接照着讲的演示流程")
    demo = [
        "开场（1 分钟）：说明这是适用于各类原理图的证据链审查，不是自动改图工具；展示 PDF、网表、BOM 三类输入。",
        "用途（2 分钟）：说明示例项目要实现什么、工况和异常状态、环境边界及验收要求；展示缺失要求如何标为 requirement-missing。",
        "触发（1 分钟）：粘贴示例提示词，强调目标变体、项目用途、重点电路和验收要求。",
        "门禁（2 分钟）：展示 revision、reference_sets 和 identity_conflicts；解释为什么先确认用途与同版工件再评审。",
        "连接（2 分钟）：选一个网络，沿“网络→位号.引脚→位号.引脚”展示网表交叉确认。",
        "资料（2 分钟）：选一个关键器件，展示完整 MPN、官方文档版本和精确章节引用。",
        "结论（3 分钟）：用一个明确错误和一个待人工确认对比严重度、置信度、判定和验证类别。",
        "专项扩展（2 分钟）：按示例用途选择电源、模拟、控制、高速、安全/EMC 或 RF 模块，展示“原理图初筛”和“仿真/实测关闭证据”的边界。",
        "异常（2 分钟）：换成 Rev B 或 malformed.net，展示版本阻断和解析失败不会被掩盖。",
        "收尾（1 分钟）：说明修改后重新导出同版工件、运行差分并保留问题沿革。",
    ]
    for item in demo:
        add_list_item(doc, item, True)
    add_callout(doc, "演示判定标准", "观众应能说清四件事：为什么先确认项目用途、为什么网表是连接权威、为什么完整 MPN 是资料门禁、为什么安全/EMC/RF/布局/实测结论不能只凭原理图。", "EAF2F8")

    add_heading(doc, "10. 复核清单")
    checks = [
        "□ 项目用途、系统角色、工作/异常状态、环境约束和验收标准是否明确？",
        "□ 检查类别是否来自实际电路和项目需求，而不是固定套用某个领域？",
        "□ PDF、网表、BOM 是否同版，目标 Variant 是否明确？",
        "□ Cadence validation_errors 和原生告警是否逐项处理？",
        "□ 关键器件制造商、完整 MPN、封装和引脚数是否精确？",
        "□ 每项连接结论是否有网表路径和 PDF 页码？",
        "□ 每项规范依据是否包含文档号、版本、日期及章节/表/图/公式/页码？",
        "□ 明确错误、待人工确认、资料缺失是否分别统计？",
        "□ 严重度、置信度、判定和验证类别是否独立填写？",
        "□ 装配变体、跨板依赖、XDC/Bank/PCB/库证据是否按需确认？",
        "□ 用途适配、安全/EMC、RF/SI、热和封装方向是否避免仅凭原理图宣称通过？",
        "□ 修改后是否重新导出同版工件、生成 delta 并保留关闭历史？",
    ]
    for item in checks:
        add_list_item(doc, item)

    add_heading(doc, "附录 A：常用命令")
    add_code(doc, "python -m unittest discover -s tests -v")
    add_code(doc, "python scripts/analyze_design_inputs.py --pdf schematic.pdf --netlist design.net --bom bom.csv --output analysis.json")
    add_code(doc, "python scripts/compare_design_revisions.py --old old-analysis.json --new new-analysis.json --output delta.json")
    add_body(doc, "报告模板位于 assets/review-report-template.md；官方来源规则、通用类别检查表、严重度规则、审查门禁，以及按需使用的 RF/微波清单位于 references/。")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build()
