#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF识别工具 - 浏览器自动化测试
"""

from playwright.sync_api import sync_playwright
import sys
import os
import json
from datetime import datetime

# 项目路径
PROJECT_DIR = r"D:\AI\Open Code\pdf-recognizer"
HTML_PATH = os.path.join(PROJECT_DIR, "index.html")
FILE_URL = f"file:///{HTML_PATH.replace(os.sep, '/')}"

# 测试结果
test_results = []
console_messages = []
errors_found = []
warnings_found = []

def log_test(test_name, status, message=""):
    """记录测试结果"""
    global test_results
    result = {
        "test": test_name,
        "status": status,
        "message": message
    }
    test_results.append(result)
    symbol = "[PASS]" if status == "PASS" else "[FAIL]"
    print(f"{symbol} {test_name}: {message}")

def main():
    print("=" * 80)
    print("PDF识别工具 - 浏览器自动化测试")
    print("=" * 80)
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"测试URL: {FILE_URL}")
    print()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=200)
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()

        # 监听控制台消息
        def handle_console(msg):
            console_messages.append({
                "type": msg.type,
                "text": msg.text,
                "location": msg.location
            })
            if msg.type == "error":
                errors_found.append(msg.text)
                print(f"[ERROR] {msg.text}")
            elif msg.type == "warning":
                warnings_found.append(msg.text)
                print(f"[WARN] {msg.text}")

        page.on("console", handle_console)

        # 监听页面错误
        page_errors = []
        def handle_page_error(error):
            page_errors.append(str(error))
            print(f"[PAGE ERROR] {error}")

        page.on("pageerror", handle_page_error)

        try:
            # ========== 测试1: 页面加载 ==========
            print("\n" + "=" * 80)
            print("测试1: 页面加载")
            print("=" * 80)

            page.goto(FILE_URL, wait_until="networkidle")
            log_test("页面加载", "PASS", "页面已加载")

            # 等待JavaScript执行
            page.wait_for_timeout(2000)

            # 检查标题
            title = page.title()
            has_title = "PDF" in title
            log_test("页面标题", "PASS" if has_title else "FAIL", title)

            # ========== 测试2: DOM元素检查 ==========
            print("\n" + "=" * 80)
            print("测试2: DOM元素检查")
            print("=" * 80)

            required_elements = {
                "dropZone": "#dropZone",
                "fileInput": "#fileInput",
                "pdfViewer": "#pdfViewer",
                "prevPage": "#prevPage",
                "nextPage": "#nextPage",
                "pageInfo": "#pageInfo",
                "startOCR": "#startOCR",
                "convertToImages": "#convertToImages",
                "extractTables": "#extractTables",
                "exportExcel": "#exportExcel"
            }

            for name, selector in required_elements.items():
                try:
                    element = page.locator(selector)
                    exists = element.count() > 0
                    log_test(f"元素存在: {name}", "PASS" if exists else "FAIL")
                except Exception as e:
                    log_test(f"元素存在: {name}", "FAIL", f"异常: {e}")

            # ========== 测试3: 选项卡切换 ==========
            print("\n" + "=" * 80)
            print("测试3: 选项卡切换")
            print("=" * 80)

            tabs = ["preview", "ocr", "images", "tables"]
            for tab in tabs:
                try:
                    # 点击选项卡
                    tab_selector = f'[data-tab="{tab}"]'
                    tab_button = page.locator(tab_selector)
                    tab_button.click()

                    # 等待切换完成
                    page.wait_for_timeout(300)

                    # 检查内容是否显示
                    content_selector = f"#{tab}"
                    content = page.locator(content_selector)
                    is_visible = content.is_visible()
                    is_active = "active" in tab_button.get_attribute("class") or ""

                    log_test(f"选项卡切换: {tab}", "PASS" if is_visible and is_active else "FAIL")

                except Exception as e:
                    log_test(f"选项卡切换: {tab}", "FAIL", f"异常: {e}")

            # ========== 测试4: 拖拽效果 ==========
            print("\n" + "=" * 80)
            print("测试4: 拖拽效果")
            print("=" * 80)

            try:
                drop_zone = page.locator("#dropZone")
                drop_zone.hover()
                page.wait_for_timeout(200)

                class_attr = drop_zone.get_attribute("class") or ""
                has_dragover = "dragover" in class_attr
                log_test("拖拽悬停效果", "PASS" if has_dragover else "FAIL")

            except Exception as e:
                log_test("拖拽悬停效果", "FAIL", f"异常: {e}")

            # ========== 测试5: 按钮状态 ==========
            print("\n" + "=" * 80)
            print("测试5: 按钮状态（未上传PDF）")
            print("=" * 80)

            buttons = {
                "startOCR": "#startOCR",
                "convertToImages": "#convertToImages",
                "extractTables": "#extractTables",
                "exportExcel": "#exportExcel"
            }

            for name, selector in buttons.items():
                try:
                    button = page.locator(selector)
                    is_disabled = button.is_disabled()
                    log_test(f"按钮禁用状态: {name}", "PASS" if is_disabled else "FAIL",
                             "应该禁用" if is_disabled else "不应该禁用")
                except Exception as e:
                    log_test(f"按钮禁用状态: {name}", "FAIL", f"异常: {e}")

            # ========== 测试6: 响应式设计 ==========
            print("\n" + "=" * 80)
            print("测试6: 响应式设计")
            print("=" * 80)

            viewports = [
                {"width": 1920, "height": 1080, "name": "桌面大屏"},
                {"width": 1366, "height": 768, "name": "桌面普通"},
                {"width": 768, "height": 1024, "name": "平板"},
                {"width": 375, "height": 667, "name": "手机"}
            ]

            for vp in viewports:
                try:
                    page.set_viewport_size({"width": vp["width"], "height": vp["height"]})
                    page.wait_for_timeout(200)

                    container = page.locator(".container")
                    is_visible = container.is_visible()
                    log_test(f"响应式: {vp['name']}", "PASS" if is_visible else "FAIL")

                except Exception as e:
                    log_test(f"响应式: {vp['name']}", "FAIL", f"异常: {e}")

            # 恢复默认视图
            page.set_viewport_size({"width": 1920, "height": 1080})

            # ========== 测试7: 控制台日志检查 ==========
            print("\n" + "=" * 80)
            print("测试7: 控制台日志检查")
            print("=" * 80)

            # 检查调试信息
            has_debug_info = any("PDF识别工具调试信息" in msg["text"] for msg in console_messages)
            log_test("调试信息输出", "PASS" if has_debug_info else "FAIL")

            # 检查依赖加载
            dependencies = [
                ("PDF.js", "PDF.js 已加载"),
                ("Tesseract.js", "Tesseract.js 已加载"),
                ("XLSX", "XLSX 已加载"),
                ("表格提取器", "EnhancedTableExtractor 已加载")
            ]

            for name, check_str in dependencies:
                loaded = any(check_str in msg["text"] for msg in console_messages)
                log_test(f"依赖加载: {name}", "PASS" if loaded else "FAIL")

            # ========== 测试8: 截图 ==========
            print("\n" + "=" * 80)
            print("测试8: 截图")
            print("=" * 80)

            screenshot_path = os.path.join(PROJECT_DIR, "browser-test-screenshot.png")
            page.screenshot(path=screenshot_path, full_page=True)
            log_test("截图保存", "PASS", screenshot_path)

            # ========== 测试总结 ==========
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

            print(f"\n控制台错误: {len(errors_found)}")
            if errors_found:
                print("错误列表:")
                for i, error in enumerate(errors_found[:10], 1):
                    print(f"  {i}. {error}")

            print(f"\n控制台警告: {len(warnings_found)}")
            if warnings_found:
                print("警告列表:")
                for i, warning in enumerate(warnings_found[:10], 1):
                    print(f"  {i}. {warning}")

            print(f"\n页面错误: {len(page_errors)}")
            if page_errors:
                print("错误列表:")
                for i, error in enumerate(page_errors[:10], 1):
                    print(f"  {i}. {error}")

            # ========== 生成报告 ==========
            report = {
                "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "total_tests": total,
                "passed": passed,
                "failed": failed,
                "pass_rate": f"{passed/total*100:.1f}%",
                "console_errors": errors_found,
                "console_warnings": warnings_found,
                "page_errors": page_errors,
                "test_results": test_results,
                "screenshot": screenshot_path
            }

            report_path = os.path.join(PROJECT_DIR, "browser-test-report.json")
            with open(report_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)

            print(f"\n测试报告已保存到: {report_path}")

        except Exception as e:
            print(f"\n[ERROR] 测试过程中发生异常: {e}")
            import traceback
            traceback.print_exc()
            return False

        finally:
            browser.close()

    return len(errors_found) == 0 and len(page_errors) == 0

if __name__ == "__main__":
    success = main()
    print("\n" + "=" * 80)
    print("测试完成")
    print("=" * 80)
    sys.exit(0 if success else 1)
