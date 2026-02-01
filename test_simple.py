"""
PDF识别工具 - 简化的自动测试
使用Selenium（如果可用）或仅验证文件和代码
"""

import os
import json

# 项目根目录
PROJECT_DIR = r"D:\AI\Open Code\pdf-recognizer"

# 测试结果
test_results = []

def log_test(test_name, status, message=""):
    """记录测试结果"""
    result = {
        "test": test_name,
        "status": status,
        "message": message
    }
    test_results.append(result)
    status_symbol = "[PASS]" if status == "PASS" else "[FAIL]"
    print(f"{status_symbol} {test_name}: {message}")

def test_file_structure():
    """测试文件结构"""
    print("\n" + "=" * 80)
    print("测试1: 文件结构检查")
    print("=" * 80)

    required_files = [
        "index.html",
        "style.css",
        "script.js",
        "table-extractor.js",
        "simple-table-extractor.js",
        "debug.js",
        "README.md",
        "TESTING.md",
        "TROUBLESHOOTING.md"
    ]

    for file_name in required_files:
        file_path = os.path.join(PROJECT_DIR, file_name)
        exists = os.path.exists(file_path)
        size = os.path.getsize(file_path) if exists else 0
        log_test(f"文件存在: {file_name}", "PASS" if exists else "FAIL",
                 f"大小: {size} bytes" if exists else "不存在")

def test_html_structure():
    """测试HTML结构"""
    print("\n" + "=" * 80)
    print("测试2: HTML结构检查")
    print("=" * 80)

    html_path = os.path.join(PROJECT_DIR, "index.html")
    with open(html_path, 'r', encoding='utf-8') as f:
        html_content = f.read()

    required_ids = [
        "dropZone",
        "fileInput",
        "fileInfo",
        "fileName",
        "clearFile",
        "pdfViewer",
        "prevPage",
        "nextPage",
        "pageInfo",
        "zoomLevel",
        "startOCR",
        "ocrLanguage",
        "ocrProgress",
        "ocrResult",
        "convertToImages",
        "imageQuality",
        "qualityValue",
        "imageProgress",
        "imageGallery",
        "extractTables",
        "exportExcel",
        "tableProgress",
        "tableResults"
    ]

    for element_id in required_ids:
        exists = f'id="{element_id}"' in html_content
        log_test(f"元素ID存在: #{element_id}", "PASS" if exists else "FAIL")

    # 检查选项卡
    tabs = ["preview", "ocr", "images", "tables"]
    for tab in tabs:
        exists = f'data-tab="{tab}"' in html_content
        log_test(f"选项卡存在: {tab}", "PASS" if exists else "FAIL")

def test_script_loading():
    """测试脚本加载顺序"""
    print("\n" + "=" * 80)
    print("测试3: 脚本加载检查")
    print("=" * 80)

    html_path = os.path.join(PROJECT_DIR, "index.html")
    with open(html_path, 'r', encoding='utf-8') as f:
        html_content = f.read()

    required_scripts = [
        ("pdf.js", "PDF.js"),
        ("tesseract.js", "Tesseract.js"),
        ("xlsx.full.min.js", "SheetJS"),
        ("table-extractor.js", "表格提取器"),
        ("simple-table-extractor.js", "简单表格提取器"),
        ("debug.js", "调试工具"),
        ("script.js", "主脚本")
    ]

    script_order = []
    for script_part, name in required_scripts:
        exists = script_part in html_content
        log_test(f"脚本引入: {name}", "PASS" if exists else "FAIL")
        if exists:
            # 查找script标签的位置
            index = html_content.find(f'src="{script_part}"')
            script_order.append((index, name))

    # 检查加载顺序（debug.js应该在script.js之前）
    debug_index = None
    main_index = None
    for index, name in script_order:
        if name == "调试工具":
            debug_index = index
        elif name == "主脚本":
            main_index = index

    if debug_index and main_index:
        log_test("脚本加载顺序", "PASS" if debug_index < main_index else "FAIL",
                 "debug.js在script.js之前" if debug_index < main_index else "顺序错误")

def test_css_classes():
    """测试CSS类"""
    print("\n" + "=" * 80)
    print("测试4: CSS类检查")
    print("=" * 80)

    css_path = os.path.join(PROJECT_DIR, "style.css")
    with open(css_path, 'r', encoding='utf-8') as f:
        css_content = f.read()

    required_classes = [
        ".container",
        ".drop-zone",
        ".tab-btn",
        ".tab-content",
        ".pdf-viewer",
        ".table-item",
        ".empty-cell",
        ".progress-bar",
        ".action-btn"
    ]

    for css_class in required_classes:
        exists = css_class in css_content
        log_test(f"CSS类存在: {css_class}", "PASS" if exists else "FAIL")

def test_javascript_functions():
    """测试JavaScript函数"""
    print("\n" + "=" * 80)
    print("测试5: JavaScript函数检查")
    print("=" * 80)

    js_path = os.path.join(PROJECT_DIR, "script.js")
    with open(js_path, 'r', encoding='utf-8') as f:
        js_content = f.read()

    required_functions = [
        "initEventListeners",
        "handleDragOver",
        "handleDragLeave",
        "handleDrop",
        "handleFileSelect",
        "loadPDF",
        "clearFile",
        "renderPage",
        "extractTables",
        "renderTables",
        "exportToExcel",
        "startOCR",
        "convertToImages"
    ]

    for func_name in required_functions:
        exists = f"function {func_name}" in js_content or f"{func_name} =" in js_content
        log_test(f"函数存在: {func_name}", "PASS" if exists else "FAIL")

def test_table_extractor():
    """测试表格提取器"""
    print("\n" + "=" * 80)
    print("测试6: 表格提取器检查")
    print("=" * 80)

    extractor_path = os.path.join(PROJECT_DIR, "table-extractor.js")
    with open(extractor_path, 'r', encoding='utf-8') as f:
        extractor_content = f.read()

    required_methods = [
        "extractTables",
        "_preprocessTextItems",
        "_detectColumns",
        "_detectRows",
        "_clusterCoordinates",
        "_buildGrid",
        "_extractTableRegions",
        "_convertToTableStructure"
    ]

    for method in required_methods:
        exists = method in extractor_content
        log_test(f"方法存在: {method}", "PASS" if exists else "FAIL")

    # 检查是否有默认配置
    has_config = "defaultConfig" in extractor_content
    log_test("默认配置存在", "PASS" if has_config else "FAIL")

def test_simple_extractor():
    """测试简单提取器"""
    print("\n" + "=" * 80)
    print("测试7: 简单提取器检查")
    print("=" * 80)

    simple_path = os.path.join(PROJECT_DIR, "simple-table-extractor.js")
    with open(simple_path, 'r', encoding='utf-8') as f:
        simple_content = f.read()

    has_function = "extractSimpleTables" in simple_content
    log_test("函数存在: extractSimpleTables", "PASS" if has_function else "FAIL")

    has_export = "window.extractSimpleTables" in simple_content
    log_test("导出为全局函数", "PASS" if has_export else "FAIL")

def test_debug_script():
    """测试调试脚本"""
    print("\n" + "=" * 80)
    print("测试8: 调试脚本检查")
    print("=" * 80)

    debug_path = os.path.join(PROJECT_DIR, "debug.js")
    with open(debug_path, 'r', encoding='utf-8') as f:
        debug_content = f.read()

    required_checks = [
        ("PDF.js", "检查PDF.js加载"),
        ("Tesseract.js", "检查Tesseract.js加载"),
        ("XLSX", "检查XLSX加载"),
        ("EnhancedTableExtractor", "检查表格提取器加载")
    ]

    for item, description in required_checks:
        exists = item in debug_content
        log_test(f"调试检查: {description}", "PASS" if exists else "FAIL")

    has_header = "PDF识别工具调试信息" in debug_content
    log_test("调试信息头部", "PASS" if has_header else "FAIL")

def test_documentation():
    """测试文档完整性"""
    print("\n" + "=" * 80)
    print("测试9: 文档检查")
    print("=" * 80)

    docs = [
        ("README.md", ["使用方法", "功能特性", "技术栈"]),
        ("TESTING.md", ["测试步骤", "测试检查清单"]),
        ("TROUBLESHOOTING.md", ["常见问题", "调试步骤"])
    ]

    for doc_name, required_sections in docs:
        doc_path = os.path.join(PROJECT_DIR, doc_name)
        exists = os.path.exists(doc_path)
        log_test(f"文档存在: {doc_name}", "PASS" if exists else "FAIL")

        if exists:
            with open(doc_path, 'r', encoding='utf-8') as f:
                doc_content = f.read()

            for section in required_sections:
                has_section = section in doc_content
                log_test(f"文档{doc_name}包含: {section}", "PASS" if has_section else "FAIL")

def test_git_repository():
    """测试Git仓库"""
    print("\n" + "=" * 80)
    print("测试10: Git仓库检查")
    print("=" * 80)

    git_dir = os.path.join(PROJECT_DIR, ".git")
    exists = os.path.exists(git_dir)
    log_test("Git仓库已初始化", "PASS" if exists else "FAIL")

    if exists:
        # 检查是否有提交
        git_head = os.path.join(git_dir, "HEAD")
        has_commit = os.path.exists(git_head)
        log_test("已有Git提交", "PASS" if has_commit else "FAIL")

        # 检查.gitignore
        gitignore_path = os.path.join(PROJECT_DIR, ".gitignore")
        has_gitignore = os.path.exists(gitignore_path)
        log_test(".gitignore存在", "PASS" if has_gitignore else "FAIL", "建议添加")

def generate_report():
    """生成测试报告"""
    print("\n" + "=" * 80)
    print("测试总结")
    print("=" * 80)

    passed = sum(1 for r in test_results if r["status"] == "PASS")
    failed = sum(1 for r in test_results if r["status"] == "FAIL")
    total = len(test_results)

    print(f"\n总测试数: {total}")
    print(f"[PASS] 通过: {passed}")
    print(f"[FAIL] 失败: {failed}")
    print(f"通过率: {passed/total*100:.1f}%")

    if failed > 0:
        print("\n失败的测试:")
        for result in test_results:
            if result["status"] == "FAIL":
                print(f"  [FAIL] {result['test']}: {result['message']}")

    # 保存报告
    report_path = os.path.join(PROJECT_DIR, "test-report.json")
    report_data = {
        "timestamp": __import__('time').strftime('%Y-%m-%d %H:%M:%S'),
        "total": total,
        "passed": passed,
        "failed": failed,
        "pass_rate": f"{passed/total*100:.1f}%",
        "results": test_results
    }

    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)

    print(f"\nJSON测试报告已保存到: {report_path}")

    # 生成文本报告
    text_report_path = os.path.join(PROJECT_DIR, "test-report.txt")
    with open(text_report_path, 'w', encoding='utf-8') as f:
        f.write("PDF识别工具 - 自动化测试报告\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"测试时间: {report_data['timestamp']}\n")
        f.write(f"总测试数: {total}\n")
        f.write(f"通过: {passed}\n")
        f.write(f"失败: {failed}\n")
        f.write(f"通过率: {report_data['pass_rate']}\n\n")
        f.write("=" * 80 + "\n")
        f.write("详细测试结果:\n")
        f.write("=" * 80 + "\n\n")

        for result in test_results:
            status_symbol = "[PASS]" if result["status"] == "PASS" else "[FAIL]"
            f.write(f"{status_symbol} {result['test']}: {result['message']}\n")

    print(f"文本测试报告已保存到: {text_report_path}")

    return failed == 0

def main():
    """主测试函数"""
    print("=" * 80)
    print("PDF识别工具 - 简化自动化测试")
    print("=" * 80)
    print(f"测试目录: {PROJECT_DIR}")
    print()

    try:
        test_file_structure()
        test_html_structure()
        test_script_loading()
        test_css_classes()
        test_javascript_functions()
        test_table_extractor()
        test_simple_extractor()
        test_debug_script()
        test_documentation()
        test_git_repository()

        return generate_report()

    except Exception as e:
        print(f"\n[ERROR] 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
