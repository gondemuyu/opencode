// 错误检测和调试脚本
console.log('===== PDF识别工具调试信息 =====');
console.log('1. 检查必要的库是否加载');

if (typeof pdfjsLib === 'undefined') {
    console.error('❌ PDF.js 未加载');
} else {
    console.log('✅ PDF.js 已加载');
}

if (typeof Tesseract === 'undefined') {
    console.error('❌ Tesseract.js 未加载');
} else {
    console.log('✅ Tesseract.js 已加载');
}

if (typeof XLSX === 'undefined') {
    console.error('❌ XLSX (SheetJS) 未加载');
} else {
    console.log('✅ XLSX (SheetJS) 已加载');
}

if (typeof EnhancedTableExtractor === 'undefined') {
    console.error('❌ EnhancedTableExtractor 未加载');
} else {
    console.log('✅ EnhancedTableExtractor 已加载');
}

console.log('2. 检查DOM元素');
const requiredElements = [
    'dropZone',
    'fileInput',
    'pdfViewer',
    'extractTables',
    'exportExcel',
    'tableResults'
];

requiredElements.forEach(id => {
    const el = document.getElementById(id);
    if (!el) {
        console.error(`❌ 找不到元素: ${id}`);
    } else {
        console.log(`✅ 找到元素: ${id}`);
    }
});

console.log('===== 调试信息结束 =====');
