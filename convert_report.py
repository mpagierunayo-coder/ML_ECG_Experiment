import os
import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_border(cell, **kwargs):
    """
    设置单元格的边框。
    kwargs 可以是 top, bottom, left, right 等，
    值是一个 dict，例如：{'sz': 12, 'val': 'single', 'color': '000000'}
    """
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn('w:tcBorders'))
    if tcBorders is None:
        tcBorders = OxmlElement('w:tcBorders')
        tcPr.append(tcBorders)
    
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        edge_data = kwargs.get(edge)
        if edge_data:
            tag = 'w:{}'.format(edge)
            element = tcBorders.find(qn(tag))
            if element is None:
                element = OxmlElement(tag)
                tcBorders.append(element)
            for key, val in edge_data.items():
                element.set(qn('w:{}'.format(key)), str(val))

def apply_three_line_table_style(table):
    """
    将表格设置为标准的学术论文三线表格式（上下粗线，表头下方细线，左右无边框）
    """
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    rows = table.rows
    num_rows = len(rows)
    num_cols = len(table.columns)
    
    # 边框定义
    thick_border = {'sz': 12, 'val': 'single', 'color': '000000'}  # 粗线 (约 1.5 磅)
    thin_border = {'sz': 6, 'val': 'single', 'color': '000000'}    # 细线 (约 0.75 磅)
    nil_border = {'val': 'nil'}                                   # 无线
    
    for r_idx, row in enumerate(rows):
        for c_idx in range(num_cols):
            cell = row.cells[c_idx]
            
            # 初始化所有边框为无边框
            border_kwargs = {
                'left': nil_border,
                'right': nil_border,
                'top': nil_border,
                'bottom': nil_border
            }
            
            if r_idx == 0:
                # 表头顶边是粗线，底边是细线
                border_kwargs['top'] = thick_border
                border_kwargs['bottom'] = thin_border
            elif r_idx == num_rows - 1:
                # 最后一行的底边是粗线
                border_kwargs['bottom'] = thick_border
            else:
                # 中间行无横线
                border_kwargs['bottom'] = nil_border
                
            set_cell_border(cell, **border_kwargs)

def set_font(run, font_name="SimSun", ascii_font_name="Times New Roman", size_pt=10.5, bold=False, italic=False, color=None):
    """
    精细控制特定 Run 上的字体。
    """
    run.font.name = ascii_font_name  # 西文字体
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color
    
    # 通过 XML 强制设置东亚中文字体
    rPr = run._r.get_or_add_rPr()
    # 先清除已有的 rFonts 以免冲突
    rFonts_exist = rPr.find(qn('w:rFonts'))
    if rFonts_exist is not None:
        rPr.remove(rFonts_exist)
        
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), ascii_font_name)
    rFonts.set(qn('w:hAnsi'), ascii_font_name)
    rFonts.set(qn('w:eastAsia'), font_name)
    rPr.append(rFonts)

def parse_markdown_to_docx(md_path, docx_path, img_dir):
    doc = Document()
    
    # 1. 统一配置 Normal 样式默认属性（宋体五号，Times New Roman，1.25倍行距）
    normal_style = doc.styles['Normal']
    normal_font = normal_style.font
    normal_font.name = 'Times New Roman'
    normal_font.size = Pt(10.5)
    
    rPr = normal_style.element.get_or_add_rPr()
    # 移除原有的 w:rFonts
    for child in rPr:
        if child.tag.endswith('rFonts'):
            rPr.remove(child)
            
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), 'Times New Roman')
    rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    rFonts.set(qn('w:eastAsia'), 'SimSun')
    rPr.append(rFonts)

    # 2. 设置页面页边距（上下左右统一 2.5cm，约 1 英寸）
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # 读取 Markdown 文件
    with open(md_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    in_markdown_toc = False
    in_table = False
    table_data = []
    
    # 用于识别和生成 Word 标题级的计数器
    title_processed = False
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # 2.1 彻底检测并跳过手写 Markdown 目录区块
        if line.startswith('##') and '目录' in line:
            in_markdown_toc = True
            i += 1
            continue
        if in_markdown_toc:
            # 目录区块以 '---' 结束
            if line.startswith('---'):
                in_markdown_toc = False
            i += 1
            continue

        # 2.2 解析 Markdown 表格
        if line.startswith('|') and '|' in line:
            if re.match(r'^\|[\s:-|]+$', line):
                i += 1
                continue
            cells = [c.strip() for c in line.split('|')[1:-1]]
            table_data.append(cells)
            in_table = True
            i += 1
            continue
        else:
            # 渲染已读取的表格
            if in_table and table_data:
                cols_num = len(table_data[0])
                rows_num = len(table_data)
                
                table = doc.add_table(rows=rows_num, cols=cols_num)
                apply_three_line_table_style(table)
                
                for r_idx, row_cells in enumerate(table_data):
                    row = table.rows[r_idx]
                    for c_idx, text in enumerate(row_cells):
                        cell = row.cells[c_idx]
                        
                        p = cell.paragraphs[0]
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        p.paragraph_format.first_line_indent = None # 表格单元格绝对不要缩进！
                        p.paragraph_format.space_before = Pt(4)
                        p.paragraph_format.space_after = Pt(4)
                        
                        clean_text = text.replace('**', '')
                        run = p.add_run(clean_text)
                        
                        if r_idx == 0:
                            set_font(run, font_name="SimHei", ascii_font_name="Times New Roman", size_pt=10.5, bold=True)
                        else:
                            is_bold = ('Class' in clean_text or '合计' in clean_text or '总体准确率' in clean_text or '宏观平均' in clean_text or '加权平均' in clean_text)
                            set_font(run, font_name="SimSun", ascii_font_name="Times New Roman", size_pt=9.5, bold=is_bold)
                            
                # 表格后插入一个紧凑段落，且清除缩进
                p_after = doc.add_paragraph()
                p_after.paragraph_format.first_line_indent = None
                p_after.paragraph_format.space_before = Pt(0)
                p_after.paragraph_format.space_after = Pt(4)
                
                table_data = []
                in_table = False

        # 2.3 解析标题 (转换为 Word 对应的 Heading 级别)
        if line.startswith('#'):
            level = len(re.match(r'^#+', line).group())
            title_text = line.lstrip('#').strip()
            title_text = re.sub(r'[^\w\s\(\)（）\-\.\,\，\.\:\：\d]', '', title_text).strip()
            
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = None # 标题绝对不要首行缩进！
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            
            if level == 1:
                # 一级大标题（如主标题）
                run = p.add_run(title_text)
                set_font(run, font_name="SimHei", ascii_font_name="Times New Roman", size_pt=18, bold=True)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(18)
                
                # 在大标题下方自动插入专业带框线和页码指引的 Word 自动目录占位符
                if not title_processed:
                    # 插入目录标题
                    toc_p = doc.add_paragraph()
                    toc_p.paragraph_format.first_line_indent = None
                    toc_p.paragraph_format.space_before = Pt(18)
                    toc_p.paragraph_format.space_after = Pt(6)
                    toc_run = toc_p.add_run("目录 (自动目录占位)")
                    set_font(toc_run, font_name="SimHei", ascii_font_name="Times New Roman", size_pt=14, bold=True)
                    toc_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    
                    # 插入自动目录的说明引导框段落
                    toc_desc = doc.add_paragraph()
                    toc_desc.paragraph_format.first_line_indent = None
                    toc_desc.paragraph_format.space_before = Pt(6)
                    toc_desc.paragraph_format.space_after = Pt(18)
                    toc_desc.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    
                    # 提示框灰色背景/边框的文字指引
                    desc_run = toc_desc.add_run("【Word 排版指引】：本报告已完整配置标准的 Word 标题样式等级（Heading 1, Heading 2）。为保持最美观专业的排版，请您使用 Word 打开本文件后，在菜单栏点击【引用】 -> 【目录】 -> 选择【自动目录 1 或 2】，Word 将自动为您在此处生成带有点划线及精准页码的完美报告目录。生成后可直接删除本段提示。")
                    set_font(desc_run, font_name="KaiTi", ascii_font_name="Times New Roman", size_pt=9.5, italic=True)
                    
                    # 插入分页符，使正文与标题目录页隔离，这也是专业 PDF 格式提交的基本规范！
                    doc.add_page_break()
                    title_processed = True
            elif level == 2:
                # 对应章节一级标题 (如 "2. 数据说明与分析")
                run = p.add_run(title_text)
                set_font(run, font_name="SimHei", ascii_font_name="Times New Roman", size_pt=14, bold=True)
                p.paragraph_format.space_before = Pt(14)
                p.paragraph_format.space_after = Pt(8)
            elif level == 3:
                # 对应章节二级标题 (如 "2.1 实验数据背景")
                run = p.add_run(title_text)
                set_font(run, font_name="SimHei", ascii_font_name="Times New Roman", size_pt=12, bold=True)
            else:
                run = p.add_run(title_text)
                set_font(run, font_name="SimHei", ascii_font_name="Times New Roman", size_pt=10.5, bold=True)
                
            i += 1
            continue

        # 2.4 忽略空行和分割线
        if not line or line.startswith('---'):
            i += 1
            continue

        # 2.5 插入图片
        if '【图表插入占位符' in line or '【图表占位符' in line:
            match = re.search(r'（([^）]+)）|([a-zA-Z0-9_\-\.]+\.png)', line)
            img_filename = None
            if match:
                img_filename = match.group(1) if match.group(1) else match.group(2)
                
            if img_filename:
                img_path = os.path.join(img_dir, img_filename)
                if not img_path.endswith('.png'):
                    img_path += '.png'
                    
                if os.path.exists(img_path):
                    # 插入图片段落，清空首行缩进！以保证完美居中
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.first_line_indent = None
                    p.paragraph_format.space_before = Pt(8)
                    p.paragraph_format.space_after = Pt(4)
                    run = p.add_run()
                    run.add_picture(img_path, width=Inches(4.8)) # 稍微压缩宽度以防挤压换页
                    
                    # 插入图题说明，小五号字，斜体，清空首行缩进以完美居中！
                    p_caption = doc.add_paragraph()
                    p_caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p_caption.paragraph_format.first_line_indent = None
                    p_caption.paragraph_format.space_before = Pt(2)
                    p_caption.paragraph_format.space_after = Pt(12)
                    caption_text = img_filename.replace('.png', '').replace('_', ' ').title()
                    caption_run = p_caption.add_run(f"图：{caption_text}")
                    set_font(caption_run, font_name="SimSun", ascii_font_name="Times New Roman", size_pt=9.0, italic=True)
                else:
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.first_line_indent = None
                    run = p.add_run(f"[缺失图片文件：{img_filename}]")
                    set_font(run, font_name="SimSun", ascii_font_name="Times New Roman", size_pt=10.5, color=RGBColor(255, 0, 0))
            i += 1
            continue

        # 2.6 无序列表项目
        if line.startswith('-') or line.startswith('*'):
            clean_line = line.lstrip('-').lstrip('*').strip()
            p = doc.add_paragraph(style='List Bullet')
            p.paragraph_format.first_line_indent = None # 无序列表项目绝对不要缩进！
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            
            parts = re.split(r'(\*\*[^*]+\*\*)', clean_line)
            for part in parts:
                if part.startswith('**') and part.endswith('**'):
                    run = p.add_run(part.replace('**', ''))
                    set_font(run, font_name="SimSun", ascii_font_name="Times New Roman", size_pt=10.5, bold=True)
                else:
                    run = p.add_run(part)
                    set_font(run, font_name="SimSun", ascii_font_name="Times New Roman", size_pt=10.5)
            i += 1
            continue

        # 2.7 处理行间公式（$$ 包裹的独立公式段落）
        if line.startswith('$$') and line.endswith('$$'):
            clean_formula = line.replace('$$', '').strip()
            # 简化 LaTeX 字符以适应 Word 普通文本阅读
            clean_formula = clean_formula.replace('\\mathcal{L}', 'L').replace('\\mathbf', '').replace('\\sum', 'Σ').replace('\\log', 'log').replace('\\;', ' ').replace('\\cdot', '·')
            
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER # 独立公式居中对齐
            p.paragraph_format.first_line_indent = None # 居中对齐绝对不能缩进
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            
            run = p.add_run(clean_formula)
            set_font(run, font_name="SimSun", ascii_font_name="Times New Roman", size_pt=11, bold=False, italic=True)
            i += 1
            continue

        # 2.8 普通正文段落（宋体五号，Times New Roman，首行缩进 2 字符）
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.first_line_indent = Pt(21) # 首行缩进两个字 (21pt)
        
        # 解析正文中的加粗和行内公式
        parts = re.split(r'(\*\*[^*]+\*\*|\$\$[^$]+\$\$|\$[^$]+\$)', line)
        for part in parts:
            if part.startswith('**') and part.endswith('**'):
                run = p.add_run(part.replace('**', ''))
                set_font(run, font_name="SimSun", ascii_font_name="Times New Roman", size_pt=10.5, bold=True)
            elif part.startswith('$') and part.endswith('$'):
                clean_formula = part.replace('$$', '').replace('$', '')
                clean_formula = clean_formula.replace('\\mathcal{L}', 'L').replace('\\mathbf', '').replace('\\sum', 'Σ').replace('\\log', 'log').replace('\\;', ' ').replace('\\cdot', '·')
                run = p.add_run(clean_formula)
                set_font(run, font_name="SimSun", ascii_font_name="Times New Roman", size_pt=10.5, italic=True)
            else:
                run = p.add_run(part)
                # 默认继承 Normal 样式的宋体和 Times New Roman
                set_font(run, font_name="SimSun", ascii_font_name="Times New Roman", size_pt=10.5)
                
        i += 1

    # 导出文件
    try:
        doc.save(docx_path)
        print(f"Document successfully converted and saved to {docx_path}")
    except PermissionError:
        # 如果文件被锁住，自动输出为带有更新标记的备份版本，不阻塞流程
        backup_path = docx_path.replace(".docx", "_updated.docx")
        doc.save(backup_path)
        print("="*60)
        print(f"  [WARNING] 目标 Word 文件 {docx_path} 已被外部编辑软件打开锁定。")
        print(f"  已将最新报告内容另存为备份文件：")
        print(f"  => {backup_path}")
        print(f"  请关闭已打开的原文件窗口后重新运行，或直接使用备份文件！")
        print("="*60)

if __name__ == "__main__":
    md_file = "analysis_data/实验报告_1D_ResNet.md"
    docx_file = "analysis_data/实验报告_1D_ResNet.docx"
    images_dir = "analysis_data"
    
    if os.path.exists(md_file):
        parse_markdown_to_docx(md_file, docx_file, images_dir)
    else:
        print(f"Error: {md_file} not found!")
