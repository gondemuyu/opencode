"""
PDF识别工具 - JavaScript代码静态分析
查找潜在的JavaScript错误和问题
"""

import re

# 文件路径
SCRIPT_PATH = r"D:\AI\Open Code\pdf-recognizer\script.js"
EXTRACTOR_PATH = r"D:\AI\Open Code\pdf-recognizer\table-extractor.js"
SIMPLE_PATH = r"D:\AI\Open Code\pdf-recognizer\simple-table-extractor.js"

# 问题列表
issues = []

def add_issue(category, file, line, severity, message, code_snippet=""):
    """添加问题到列表"""
    issues.append({
        "category": category,
        "file": file,
        "line": line,
        "severity": severity,
        "message": message,
        "code": code_snippet
    })

def check_file(file_path, file_name):
    """检查单个文件"""
    print(f"\n检查文件: {file_name}")
    print("=" * 80)

    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # 检查每一行
    for i, line in enumerate(lines, 1):
        # 检查未定义的变量访问
        if 'undefined' in line and 'typeof' not in line:
            if line.strip().startswith('//'):
                continue  # 跳过注释
            add_issue("潜在未定义变量", file_name, i, "HIGH",
                    "可能访问未定义的变量", line.strip())

        # 检查null访问
        if '.null.' in line or 'null.' in line:
            if line.strip().startswith('//'):
                continue
            add_issue("Null访问", file_name, i, "MEDIUM",
                    "可能的null访问错误", line.strip())

        # 检查DOM元素查找
        if 'getElementById' in line or 'querySelector' in line:
            # 检查是否有错误处理
            if 'try' not in lines[max(0, i-10):i]:
                if not line.strip().startswith('//'):
                    add_issue("缺少错误处理", file_name, i, "MEDIUM",
                            "DOM查找缺少try-catch", line.strip())

        # 检查可能的拼写错误
        if 'lenght' in line.lower():
            add_issue("拼写错误", file_name, i, "LOW",
                    "可能是length的拼写错误", line.strip())

        # 检查未闭合的括号
        if line.count('(') != line.count(')'):
            if not line.strip().startswith('//'):
                add_issue("括号不匹配", file_name, i, "HIGH",
                        f"开括号: {line.count('(')}, 闭括号: {line.count(')')}", line.strip())

        # 检查未闭合的字符串
        string_quotes = line.count('"') + line.count("'")
        if string_quotes % 2 != 0 and not line.strip().startswith('//'):
            add_issue("字符串未闭合", file_name, i, "HIGH",
                    "奇数个引号", line.strip())

        # 检查缺少分号
        if any(keyword in line for keyword in ['var', 'let', 'const']):
            next_line = lines[i] if i < len(lines) else ""
            if not line.strip().endswith((';', '{', '}')) and not line.strip().startswith('//'):
                if not next_line.strip().startswith(')') and not next_line.strip().startswith('.'):
                    if not line.strip().endswith('=') and not line.strip().endswith('('):
                        add_issue("可能的语法错误", file_name, i, "LOW",
                                "可能缺少分号", line.strip())

def check_function_calls(file_path, file_name):
    """检查函数调用"""
    print(f"\n检查函数调用: {file_name}")
    print("=" * 80)

    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 查找函数定义
    function_pattern = r'function\s+(\w+)\s*\('
    functions = re.findall(function_pattern, content)

    print(f"找到 {len(functions)} 个函数定义")

    # 查找可能的未定义函数调用
    call_pattern = r'(\w+)\s*\('
    calls = re.findall(call_pattern, content)

    undefined_calls = []
    for call in calls:
        if call not in functions and call not in ['if', 'for', 'while', 'catch', 'switch']:
            # 忽略常见的内置函数
            if call not in ['alert', 'console', 'Math', 'JSON', 'Object', 'Array', 'String', 'Number', 'Boolean']:
                if call not in undefined_calls:
                    undefined_calls.append(call)

    if undefined_calls:
        print(f"\n可能未定义的函数调用:")
        for call in undefined_calls[:10]:
            print(f"  - {call}")
            add_issue("未定义函数", file_name, 0, "MEDIUM",
                    f"可能未定义的函数: {call}")
    else:
        print("未发现未定义的函数调用")

def check_dom_access(file_path, file_name):
    """检查DOM访问"""
    print(f"\n检查DOM访问: {file_name}")
    print("=" * 80)

    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # 检查DOM元素ID
    element_ids = set()
    for i, line in enumerate(lines, 1):
        if 'getElementById' in line or 'querySelector' in line or "getElementById('" in line:
            # 提取ID或选择器
            id_match = re.search(r'getElementById\([\'"]([^\'"]+)[\'"]', line)
            query_match = re.search(r'querySelector\([\'"]([^\'"]+)[\'"]', line)

            if id_match:
                element_ids.add(id_match.group(1))
            elif query_match:
                element_ids.add(query_match.group(1))

    print(f"找到 {len(element_ids)} 个DOM元素访问")
    print(f"元素ID: {sorted(list(element_ids))}")

def check_async_operations(file_path, file_name):
    """检查异步操作"""
    print(f"\n检查异步操作: {file_name}")
    print("=" * 80)

    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 查找async/await
    async_count = content.count('async ')
    await_count = content.count('await ')

    print(f"async函数: {async_count}")
    print(f"await调用: {await_count}")

    # 检查await是否在async函数内
    if await_count > 0:
        # 简单检查：每个await应该有对应的async
        if async_count < await_count / 2:  # 粗略估计
            add_issue("async/await不匹配", file_name, 0, "MEDIUM",
                    "await调用可能不在async函数内")

def main():
    print("=" * 80)
    print("PDF识别工具 - JavaScript代码静态分析")
    print("=" * 80)

    # 检查所有文件
    check_file(SCRIPT_PATH, "script.js")
    check_file(EXTRACTOR_PATH, "table-extractor.js")
    check_file(SIMPLE_PATH, "simple-table-extractor.js")

    # 检查函数调用
    check_function_calls(SCRIPT_PATH, "script.js")

    # 检查DOM访问
    check_dom_access(SCRIPT_PATH, "script.js")

    # 检查异步操作
    check_async_operations(SCRIPT_PATH, "script.js")

    # 检查HTML中的脚本顺序
    print(f"\n检查HTML脚本顺序: index.html")
    print("=" * 80)

    html_path = r"D:\AI\Open Code\pdf-recognizer\index.html"
    with open(html_path, 'r', encoding='utf-8') as f:
        html_content = f.read()

    scripts = []
    for match in re.finditer(r'<script\s+src="([^"]+)"', html_content):
        scripts.append(match.group(1))

    print("脚本加载顺序:")
    for i, script in enumerate(scripts, 1):
        print(f"  {i}. {script}")

    # 检查关键脚本
    has_pdfjs = any('pdf.js' in s for s in scripts)
    has_tesseract = any('tesseract.js' in s for s in scripts)
    has_xlsx = any('xlsx' in s for s in scripts)
    has_extractor = any('table-extractor.js' in s for s in scripts)
    has_simple = any('simple-table-extractor.js' in s for s in scripts)
    has_debug = any('debug.js' in s for s in scripts)
    has_script = any('script.js' in s for s in scripts)

    print(f"\n脚本检查:")
    print(f"  PDF.js: {'✅' if has_pdfjs else '❌'}")
    print(f"  Tesseract.js: {'✅' if has_tesseract else '❌'}")
    print(f"  XLSX: {'✅' if has_xlsx else '❌'}")
    print(f"  table-extractor.js: {'✅' if has_extractor else '❌'}")
    print(f"  simple-table-extractor.js: {'✅' if has_simple else '❌'}")
    print(f"  debug.js: {'✅' if has_debug else '❌'}")
    print(f"  script.js: {'✅' if has_script else '❌'}")

    # 检查顺序（debug.js应该在script.js之前）
    if has_debug and has_script:
        debug_idx = next((i for i, s in enumerate(scripts) if 'debug.js' in s), -1)
        script_idx = next((i for i, s in enumerate(scripts) if 'script.js' in s), -1)
        if debug_idx > script_idx and script_idx != -1 and debug_idx != -1:
            add_issue("脚本顺序", "index.html", 0, "HIGH",
                    "debug.js应该在script.js之前加载")

    # 生成报告
    print("\n" + "=" * 80)
    print("分析结果总结")
    print("=" * 80)

    high_severity = [i for i in issues if i["severity"] == "HIGH"]
    medium_severity = [i for i in issues if i["severity"] == "MEDIUM"]
    low_severity = [i for i in issues if i["severity"] == "LOW"]

    print(f"\n高危问题: {len(high_severity)}")
    for issue in high_severity:
        print(f"  [{issue['file']}] Line {issue['line']}: {issue['message']}")
        if issue['code']:
            print(f"    Code: {issue['code']}")

    print(f"\n中危问题: {len(medium_severity)}")
    for issue in medium_severity:
        print(f"  [{issue['file']}] Line {issue['line']}: {issue['message']}")

    print(f"\n低危问题: {len(low_severity)}")
    for issue in low_severity:
        print(f"  [{issue['file']}] Line {issue['line']}: {issue['message']}")

    print(f"\n总计: {len(issues)} 个问题")

    if len(issues) == 0:
        print("\n✅ 未发现明显的代码问题！")
    else:
        print(f"\n⚠️  建议修复 {len(issues)} 个问题")

if __name__ == "__main__":
    main()
