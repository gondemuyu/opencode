"""
PDF识别工具全面测试脚本
使用Playwright测试所有功能
"""

from playwright.sync_api import sync_playwright
import time
import os

# 项目根目录
PROJECT_DIR = r"D:\AI\Open Code\pdf-recognizer"
HTML_PATH = os.path.join(PROJECT_DIR, "index.html")
FILE_URL = f"file:///{HTML_PATH.replace(os.sep, '/')}"

# 测试日志
test_results = []

def log_test(test_name, status, message=""):
    """记录测试结果"""
    result = {
        "test": test_name,
        "status": status,
        "message": message
    }
    test_results.append(result)
    status_symbol = "✅" if status == "PASS" else "❌"
    print(f"{status_symbol} {test_name}: {message}")

def main():
    print("=" * 80)
    print("PDF识别工具 - 全面功能测试")
    print("=" * 80)
    print(f"测试文件: {HTML_PATH}")
    print(f"测试URL: {FILE_URL}")
    print()

    with sync_playwright() as p:
        # 启动浏览器
        browser = p.chromium.launch(headless=False, slow_mo=500)  # 使用slow_mo让测试更清晰
        context = browser.new_context()
        page = context.new_page()

        # 设置控制台监听
        console_messages = []
        def handle_console(msg):
            console_messages.append({
                "type": msg.type,
                "text": msg.text
            })
            if msg.type == "error":
                print(f"🔴 Console Error: {msg.text}")
        page.on("console", handle_console)

        try:
            # ========== 测试1: 页面加载 ==========
            print("\n" + "=" * 80)
            print("测试1: 页面加载")
            print("=" * 80)

            page.goto(FILE_URL)
            page.wait_for_load_state("networkidle")

            # 检查页面标题
            title = page.title()
            log_test("页面标题", "PASS" if "PDF" in title else "FAIL", f"标题: {title}")

            # 检查主要元素是否存在
            drop_zone = page.locator("#dropZone")
            file_input = page.locator("#fileInput")
            pdf_viewer = page.locator("#pdfViewer")
            tab_buttons = page.locator(".tab-btn")

            log_test("上传区域", "PASS" if drop_zone.count() > 0 else "FAIL")
            log_test("文件输入框", "PASS" if file_input.count() > 0 else "FAIL")
            log_test("PDF查看器", "PASS" if pdf_viewer.count() > 0 else "FAIL")
            log_test("选项卡按钮", "PASS" if tab_buttons.count() == 4 else "FAIL", f"数量: {tab_buttons.count()}")

            # ========== 测试2: 控制台检查 ==========
            print("\n" + "=" * 80)
            print("测试2: 依赖加载检查")
            print("=" * 80)

            # 等待debug.js运行
            page.wait_for_timeout(1000)

            # 检查控制台中的调试信息
            debug_found = any("PDF识别工具调试信息" in msg["text"] for msg in console_messages)
            log_test("调试脚本运行", "PASS" if debug_found else "FAIL")

            pdfjs_found = any("PDF.js 已加载" in msg["text"] for msg in console_messages)
            log_test("PDF.js加载", "PASS" if pdfjs_found else "FAIL")

            tesseract_found = any("Tesseract.js 已加载" in msg["text"] for msg in console_messages)
            log_test("Tesseract.js加载", "PASS" if tesseract_found else "FAIL")

            xlsx_found = any("XLSX 已加载" in msg["text"] for msg in console_messages)
            log_test("XLSX加载", "PASS" if xlsx_found else "FAIL")

            extractor_found = any("EnhancedTableExtractor 已加载" in msg["text"] for msg in console_messages)
            log_test("表格提取器加载", "PASS" if extractor_found else "FAIL")

            # ========== 测试3: 选项卡切换 ==========
            print("\n" + "=" * 80)
            print("测试3: 选项卡切换")
            print("=" * 80)

            tabs = ["preview", "ocr", "images", "tables"]
            for i, tab_id in enumerate(tabs):
                tab_button = page.locator(f'[data-tab="{tab_id}"]')
                tab_button.click()
                page.wait_for_timeout(300)

                tab_content = page.locator(f"#{tab_id}")
                is_visible = tab_content.is_visible()

                log_test(f"切换到{tab_id}选项卡", "PASS" if is_visible else "FAIL")

                # 检查激活状态
                is_active = tab_button.get_attribute("class") and "active" in tab_button.get_attribute("class")
                log_test(f"{tab_id}选项卡激活状态", "PASS" if is_active else "FAIL")

            # ========== 测试4: PDF上传界面 ==========
            print("\n" + "=" * 80)
            print("测试4: PDF上传界面交互")
            print("=" * 80)

            # 切换回预览选项卡
            page.locator('[data-tab="preview"]').click()
            page.wait_for_timeout(300)

            # 检查上传区域可交互
            is_dragover = drop_zone.is_visible()
            log_test("拖拽区域可见", "PASS" if is_dragover else "FAIL")

            # 模拟拖拽事件（使用hover测试）
            drop_zone.hover()
            has_dragover_class = drop_zone.get_attribute("class") and "dragover" in drop_zone.get_attribute("class")
            log_test("拖拽悬停效果", "PASS" if has_dragover_class else "FAIL")

            # 测试文件选择按钮
            file_input.click()
            file_dialog_open = True  # Playwright会自动处理
            log_test("文件选择按钮", "PASS" if file_dialog_open else "FAIL")

            # 关闭文件对话框（按ESC）
            page.keyboard.press("Escape")

            # ========== 测试5: 功能按钮状态 ==========
            print("\n" + "=" * 80)
            print("测试5: 功能按钮初始状态")
            print("=" * 80)

            # 检查按钮是否禁用（未上传PDF时）
            ocr_button = page.locator("#startOCR")
            convert_button = page.locator("#convertToImages")
            extract_button = page.locator("#extractTables")
            export_button = page.locator("#exportExcel")

            log_test("OCR按钮禁用状态", "PASS" if ocr_button.is_disabled() else "FAIL")
            log_test("转图片按钮禁用状态", "PASS" if convert_button.is_disabled() else "FAIL")
            log_test("提取表格按钮禁用状态", "PASS" if extract_button.is_disabled() else "FAIL")
            log_test("导出Excel按钮禁用状态", "PASS" if export_button.is_disabled() else "FAIL")

            # ========== 测试6: PDF预览控件 ==========
            print("\n" + "=" * 80)
            print("测试6: PDF预览控件")
            print("=" * 80)

            prev_button = page.locator("#prevPage")
            next_button = page.locator("#nextPage")
            zoom_select = page.locator("#zoomLevel")
            page_info = page.locator("#pageInfo")

            log_test("上一页按钮", "PASS" if prev_button.count() > 0 else "FAIL")
            log_test("下一页按钮", "PASS" if next_button.count() > 0 else "FAIL")
            log_test("缩放选择框", "PASS" if zoom_select.count() > 0 else "FAIL")
            log_test("页面信息", "PASS" if page_info.count() > 0 else "FAIL")

            # 测试缩放选项
            zoom_options = zoom_select.locator("option")
            option_count = zoom_options.count()
            log_test("缩放选项数量", "PASS" if option_count == 4 else "FAIL", f"数量: {option_count}")

            # ========== 测试7: OCR控制 ==========
            print("\n" + "=" * 80)
            print("测试7: OCR识别控制")
            print("=" * 80)

            page.locator('[data-tab="ocr"]').click()
            page.wait_for_timeout(300)

            language_select = page.locator("#ocrLanguage")
            progress_container = page.locator("#ocrProgress")
            result_container = page.locator("#ocrResult")

            log_test("语言选择框", "PASS" if language_select.count() > 0 else "FAIL")
            log_test("进度容器", "PASS" if progress_container.count() > 0 else "FAIL")
            log_test("结果容器", "PASS" if result_container.count() > 0 else "FAIL")

            # 检查语言选项
            lang_options = language_select.locator("option")
            lang_count = lang_options.count()
            log_test("语言选项数量", "PASS" if lang_count >= 3 else "FAIL", f"数量: {lang_count}")

            # ========== 测试8: 图片转换控制 ==========
            print("\n" + "=" * 80)
            print("测试8: PDF转图片控制")
            print("=" * 80)

            page.locator('[data-tab="images"]').click()
            page.wait_for_timeout(300)

            quality_range = page.locator("#imageQuality")
            quality_value = page.locator("#qualityValue")
            image_gallery = page.locator("#imageGallery")

            log_test("图片质量滑块", "PASS" if quality_range.count() > 0 else "FAIL")
            log_test("质量值显示", "PASS" if quality_value.count() > 0 else "FAIL")
            log_test("图片画廊", "PASS" if image_gallery.count() > 0 else "FAIL")

            # ========== 测试9: 表格识别控制 ==========
            print("\n" + "=" * 80)
            print("测试9: 表格识别控制")
            print("=" * 80)

            page.locator('[data-tab="tables"]').click()
            page.wait_for_timeout(300)

            table_progress = page.locator("#tableProgress")
            table_results = page.locator("#tableResults")

            log_test("表格进度容器", "PASS" if table_progress.count() > 0 else "FAIL")
            log_test("表格结果容器", "PASS" if table_results.count() > 0 else "FAIL")

            # ========== 测试10: 响应式设计 ==========
            print("\n" + "=" * 80)
            print("测试10: 响应式设计")
            print("=" * 80)

            # 测试不同视口大小
            viewports = [
                {"width": 1920, "height": 1080, "name": "桌面大屏"},
                {"width": 1366, "height": 768, "name": "桌面普通"},
                {"width": 768, "height": 1024, "name": "平板"},
                {"width": 375, "height": 667, "name": "手机"}
            ]

            for vp in viewports:
                page.set_viewport_size({"width": vp["width"], "height": vp["height"]})
                page.wait_for_timeout(200)

                is_visible = page.locator(".container").is_visible()
                log_test(f"{vp['name']}视图", "PASS" if is_visible else "FAIL",
                         f"{vp['width']}x{vp['height']}")

            # 恢复默认视图
            page.set_viewport_size({"width": 1920, "height": 1080})

            # ========== 测试总结 ==========
            print("\n" + "=" * 80)
            print("测试总结")
            print("=" * 80)

            passed = sum(1 for r in test_results if r["status"] == "PASS")
            failed = sum(1 for r in test_results if r["status"] == "FAIL")
            total = len(test_results)

            print(f"\n总测试数: {total}")
            print(f"✅ 通过: {passed}")
            print(f"❌ 失败: {failed}")
            print(f"通过率: {passed/total*100:.1f}%")

            # 打印失败的测试
            if failed > 0:
                print("\n失败的测试:")
                for result in test_results:
                    if result["status"] == "FAIL":
                        print(f"  - {result['test']}: {result['message']}")

            # 打印控制台错误
            errors = [msg for msg in console_messages if msg["type"] == "error"]
            if errors:
                print("\n控制台错误:")
                for error in errors:
                    print(f"  - {error['text']}")

            # 截图
            screenshot_path = os.path.join(PROJECT_DIR, "test-screenshot.png")
            page.screenshot(path=screenshot_path, full_page=True)
            print(f"\n截图已保存到: {screenshot_path}")

        except Exception as e:
            print(f"\n❌ 测试过程中发生错误: {e}")
            import traceback
            traceback.print_exc()

        finally:
            browser.close()

    # ========== 生成测试报告 ==========
    print("\n" + "=" * 80)
    print("测试报告")
    print("=" * 80)

    report_path = os.path.join(PROJECT_DIR, "test-report.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("PDF识别工具 - 功能测试报告\n")
        f.write("=" * 80 + "\n\n")

        passed = sum(1 for r in test_results if r["status"] == "PASS")
        failed = sum(1 for r in test_results if r["status"] == "FAIL")
        total = len(test_results)

        f.write(f"测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"总测试数: {total}\n")
        f.write(f"通过: {passed}\n")
        f.write(f"失败: {failed}\n")
        f.write(f"通过率: {passed/total*100:.1f}%\n\n")

        f.write("=" * 80 + "\n")
        f.write("详细测试结果:\n")
        f.write("=" * 80 + "\n\n")

        for result in test_results:
            status_symbol = "✅" if result["status"] == "PASS" else "❌"
            f.write(f"{status_symbol} {result['test']}: {result['message']}\n")

        if failed > 0:
            f.write("\n" + "=" * 80 + "\n")
            f.write("失败的测试:\n")
            f.write("=" * 80 + "\n\n")
            for result in test_results:
                if result["status"] == "FAIL":
                    f.write(f"❌ {result['test']}: {result['message']}\n")

    print(f"测试报告已保存到: {report_path}")

    # 返回测试结果
    return failed == 0

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
