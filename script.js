// 配置PDF.js worker
pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';

// 全局变量
let pdfDoc = null;
let currentPage = 1;
let totalPages = 0;
let currentScale = 1;
let pdfFile = null;
let extractedTables = [];

// DOM元素
const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const clearFileBtn = document.getElementById('clearFile');
const pdfViewer = document.getElementById('pdfViewer');
const prevPageBtn = document.getElementById('prevPage');
const nextPageBtn = document.getElementById('nextPage');
const pageInfo = document.getElementById('pageInfo');
const zoomLevel = document.getElementById('zoomLevel');
const tabBtns = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');

// 初始化事件监听
initEventListeners();

function initEventListeners() {
    // 文件上传事件
    dropZone.addEventListener('dragover', handleDragOver);
    dropZone.addEventListener('dragleave', handleDragLeave);
    dropZone.addEventListener('drop', handleDrop);
    fileInput.addEventListener('change', handleFileSelect);
    clearFileBtn.addEventListener('click', clearFile);

    // PDF预览控制
    prevPageBtn.addEventListener('click', prevPage);
    nextPageBtn.addEventListener('click', nextPage);
    zoomLevel.addEventListener('change', changeZoom);

    // 选项卡切换
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    // OCR识别
    document.getElementById('startOCR').addEventListener('click', startOCR);

    // 转图片
    document.getElementById('convertToImages').addEventListener('click', convertToImages);
    document.getElementById('imageQuality').addEventListener('input', updateQualityLabel);

    // 表格提取
    document.getElementById('extractTables').addEventListener('click', extractTables);
    document.getElementById('exportExcel').addEventListener('click', exportToExcel);
}

// 拖拽事件处理
function handleDragOver(e) {
    e.preventDefault();
    dropZone.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    dropZone.classList.remove('dragover');
}

function handleDrop(e) {
    e.preventDefault();
    dropZone.classList.remove('dragover');

    const files = e.dataTransfer.files;
    if (files.length > 0 && files[0].type === 'application/pdf') {
        loadPDF(files[0]);
    } else {
        alert('请上传PDF文件');
    }
}

function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) {
        loadPDF(files[0]);
    }
}

// 加载PDF文件
async function loadPDF(file) {
    pdfFile = file;

    try {
        const arrayBuffer = await file.arrayBuffer();
        pdfDoc = await pdfjsLib.getDocument({ data: arrayBuffer }).promise;
        totalPages = pdfDoc.numPages;
        currentPage = 1;

        // 更新UI
        fileName.textContent = file.name;
        fileInfo.classList.remove('hidden');
        dropZone.classList.add('hidden');

        // 启用功能按钮
        enableButtons();

        // 渲染第一页
        await renderPage(currentPage);
        updatePageInfo();
    } catch (error) {
        console.error('PDF加载失败:', error);
        alert('PDF加载失败，请检查文件是否损坏');
    }
}

function clearFile() {
    pdfDoc = null;
    pdfFile = null;
    currentPage = 1;
    totalPages = 0;
    extractedTables = [];

    // 重置UI
    fileName.textContent = '';
    fileInfo.classList.add('hidden');
    dropZone.classList.remove('hidden');
    pdfViewer.innerHTML = '<div class="placeholder"><p>请上传PDF文件</p></div>';

    // 清空结果
    document.getElementById('ocrResult').innerHTML = '<div class="placeholder"><p>上传PDF并点击"开始识别"按钮</p></div>';
    document.getElementById('imageGallery').innerHTML = '<div class="placeholder"><p>上传PDF并点击"开始转换"按钮</p></div>';
    document.getElementById('tableResults').innerHTML = '<div class="placeholder"><p>上传PDF并点击"提取表格"按钮</p></div>';

    // 禁用功能按钮
    disableButtons();
    updatePageInfo();
}

// 渲染PDF页面
async function renderPage(pageNum) {
    const page = await pdfDoc.getPage(pageNum);
    const viewport = page.getViewport({ scale: currentScale });

    const canvas = document.createElement('canvas');
    const context = canvas.getContext('2d');
    canvas.height = viewport.height;
    canvas.width = viewport.width;

    await page.render({
        canvasContext: context,
        viewport: viewport
    }).promise;

    pdfViewer.innerHTML = '';
    pdfViewer.appendChild(canvas);
}

// 页面导航
function prevPage() {
    if (currentPage > 1) {
        currentPage--;
        renderPage(currentPage);
        updatePageInfo();
    }
}

function nextPage() {
    if (currentPage < totalPages) {
        currentPage++;
        renderPage(currentPage);
        updatePageInfo();
    }
}

function changeZoom() {
    currentScale = parseFloat(zoomLevel.value);
    renderPage(currentPage);
}

function updatePageInfo() {
    pageInfo.textContent = `第 ${currentPage} / ${totalPages} 页`;
    prevPageBtn.disabled = currentPage <= 1 || !pdfDoc;
    nextPageBtn.disabled = currentPage >= totalPages || !pdfDoc;
}

// 选项卡切换
function switchTab(tabId) {
    tabBtns.forEach(btn => btn.classList.remove('active'));
    tabContents.forEach(content => content.classList.remove('active'));

    document.querySelector(`[data-tab="${tabId}"]`).classList.add('active');
    document.getElementById(tabId).classList.add('active');
}

// 启用/禁用按钮
function enableButtons() {
    document.getElementById('startOCR').disabled = false;
    document.getElementById('convertToImages').disabled = false;
    document.getElementById('extractTables').disabled = false;
}

function disableButtons() {
    document.getElementById('startOCR').disabled = true;
    document.getElementById('convertToImages').disabled = true;
    document.getElementById('extractTables').disabled = true;
    document.getElementById('exportExcel').disabled = true;
}

// OCR识别
async function startOCR() {
    if (!pdfDoc) return;

    const language = document.getElementById('ocrLanguage').value;
    const progressContainer = document.getElementById('ocrProgress');
    const progressBar = document.getElementById('ocrProgressBar');
    const progressText = document.getElementById('ocrStatus');
    const resultContainer = document.getElementById('ocrResult');

    progressContainer.classList.remove('hidden');
    resultContainer.innerHTML = '';
    progressBar.style.width = '0%';

    try {
        let fullText = '';

        for (let i = 1; i <= totalPages; i++) {
            progressText.textContent = `正在识别第 ${i}/${totalPages} 页...`;
            progressBar.style.width = `${((i - 1) / totalPages) * 100}%`;

            const page = await pdfDoc.getPage(i);
            const viewport = page.getViewport({ scale: 2 });

            const canvas = document.createElement('canvas');
            const context = canvas.getContext('2d');
            canvas.height = viewport.height;
            canvas.width = viewport.width;

            await page.render({
                canvasContext: context,
                viewport: viewport
            }).promise;

            const imageData = canvas.toDataURL('image/png');

            const result = await Tesseract.recognize(imageData, language, {
                logger: m => {
                    if (m.status === 'recognizing text') {
                        progressText.textContent = `正在识别第 ${i}/${totalPages} 页... ${Math.round(m.progress * 100)}%`;
                        progressBar.style.width = `${((i - 1) + m.progress) / totalPages * 100}%`;
                    }
                }
            });

            fullText += `=== 第 ${i} 页 ===\n\n${result.data.text}\n\n`;
        }

        progressText.textContent = '识别完成！';
        progressBar.style.width = '100%';

        resultContainer.innerHTML = `<pre>${escapeHtml(fullText)}</pre>`;

        setTimeout(() => {
            progressContainer.classList.add('hidden');
        }, 2000);

    } catch (error) {
        console.error('OCR识别失败:', error);
        progressText.textContent = '识别失败: ' + error.message;
    }
}

// PDF转图片
async function convertToImages() {
    if (!pdfDoc) return;

    const quality = parseInt(document.getElementById('imageQuality').value);
    const scales = [1, 1.5, 2];
    const scale = scales[quality - 1];

    const progressContainer = document.getElementById('imageProgress');
    const progressBar = document.getElementById('imageProgressBar');
    const progressText = document.getElementById('imageStatus');
    const imageGallery = document.getElementById('imageGallery');

    progressContainer.classList.remove('hidden');
    imageGallery.innerHTML = '<div class="image-grid"></div>';
    const grid = imageGallery.querySelector('.image-grid');
    progressBar.style.width = '0%';

    try {
        for (let i = 1; i <= totalPages; i++) {
            progressText.textContent = `正在转换第 ${i}/${totalPages} 页...`;
            progressBar.style.width = `${((i - 1) / totalPages) * 100}%`;

            const page = await pdfDoc.getPage(i);
            const viewport = page.getViewport({ scale: scale });

            const canvas = document.createElement('canvas');
            const context = canvas.getContext('2d');
            canvas.height = viewport.height;
            canvas.width = viewport.width;

            await page.render({
                canvasContext: context,
                viewport: viewport
            }).promise;

            const imageItem = document.createElement('div');
            imageItem.className = 'image-item';

            const img = document.createElement('img');
            img.src = canvas.toDataURL('image/png');
            img.alt = `第 ${i} 页`;

            const downloadBtn = document.createElement('a');
            downloadBtn.href = canvas.toDataURL('image/png');
            downloadBtn.download = `page-${i}.png`;
            downloadBtn.className = 'download-btn';
            downloadBtn.textContent = '下载';

            imageItem.appendChild(img);
            imageItem.appendChild(downloadBtn);
            grid.appendChild(imageItem);
        }

        progressText.textContent = '转换完成！';
        progressBar.style.width = '100%';

        setTimeout(() => {
            progressContainer.classList.add('hidden');
        }, 2000);

    } catch (error) {
        console.error('转换失败:', error);
        progressText.textContent = '转换失败: ' + error.message;
    }
}

function updateQualityLabel() {
    const quality = document.getElementById('imageQuality').value;
    const labels = ['低', '标准', '高'];
    document.getElementById('qualityValue').textContent = labels[quality - 1];
}

// 表格识别
async function extractTables() {
    console.log('开始表格识别...');
    if (!pdfDoc) {
        console.error('PDF文档未加载');
        return;
    }

    const progressContainer = document.getElementById('tableProgress');
    const progressBar = document.getElementById('tableProgressBar');
    const progressText = document.getElementById('tableStatus');
    const tableResults = document.getElementById('tableResults');

    progressContainer.classList.remove('hidden');
    tableResults.innerHTML = '';
    progressBar.style.width = '0%';

    try {
        extractedTables = [];

        // 检查EnhancedTableExtractor是否可用
        if (typeof EnhancedTableExtractor === 'undefined') {
            console.warn('EnhancedTableExtractor 未加载，使用简单算法');
            // 使用回退的简单算法
            for (let i = 1; i <= totalPages; i++) {
                console.log(`正在处理第 ${i} 页 (简单算法)...`);
                progressText.textContent = `正在分析第 ${i}/${totalPages} 页的表格...`;
                progressBar.style.width = `${((i - 1) / totalPages) * 100}%`;

                const page = await pdfDoc.getPage(i);
                const textContent = await page.getTextContent();

                const tables = extractSimpleTables(textContent.items, i);
                extractedTables = extractedTables.concat(tables);
            }
        } else {
            // 使用增强的表格提取器
            const tableExtractor = new EnhancedTableExtractor();
            console.log('表格提取器已创建');

            for (let i = 1; i <= totalPages; i++) {
                console.log(`正在处理第 ${i} 页...`);
                progressText.textContent = `正在分析第 ${i}/${totalPages} 页的表格...`;
                progressBar.style.width = `${((i - 1) / totalPages) * 100}%`;

                const page = await pdfDoc.getPage(i);
                const textContent = await page.getTextContent();

                console.log(`第 ${i} 页共有 ${textContent.items.length} 个文本元素`);

                // 使用新的表格提取算法
                const tables = tableExtractor.extractTables(textContent.items, i);
                console.log(`第 ${i} 页识别到 ${tables.length} 个表格`);
                extractedTables = extractedTables.concat(tables);
            }
        }

        renderTables();

        progressText.textContent = `完成！共识别 ${extractedTables.length} 个表格`;
        progressBar.style.width = '100%';

        if (extractedTables.length > 0) {
            document.getElementById('exportExcel').disabled = false;
        }

        setTimeout(() => {
            progressContainer.classList.add('hidden');
        }, 2000);

    } catch (error) {
        console.error('表格识别失败:', error);
        console.error('错误堆栈:', error.stack);

        // 尝试使用简单算法作为最后的回退
        try {
            console.log('尝试使用简单算法回退...');
            progressText.textContent = '增强算法失败，尝试简单算法...';

            extractedTables = [];
            for (let i = 1; i <= totalPages; i++) {
                const page = await pdfDoc.getPage(i);
                const textContent = await page.getTextContent();
                const tables = extractSimpleTables(textContent.items, i);
                extractedTables = extractedTables.concat(tables);
            }

            renderTables();
            progressText.textContent = `完成！共识别 ${extractedTables.length} 个表格 (简单算法)`;
            progressBar.style.width = '100%';

            if (extractedTables.length > 0) {
                document.getElementById('exportExcel').disabled = false;
            }

            setTimeout(() => {
                progressContainer.classList.add('hidden');
            }, 2000);
        } catch (fallbackError) {
            console.error('回退算法也失败了:', fallbackError);
            progressText.textContent = '识别失败: ' + error.message;
            progressText.style.color = '#ef4444';
        }
    }
}


// 渲染表格
function renderTables() {
    const container = document.getElementById('tableResults');

    if (extractedTables.length === 0) {
        container.innerHTML = '<div class="placeholder"><p>未检测到表格</p></div>';
        return;
    }

    extractedTables.forEach((table, index) => {
        const tableItem = document.createElement('div');
        tableItem.className = 'table-item';

        const title = document.createElement('h3');
        title.textContent = `表格 ${index + 1} (第 ${table.page} 页, ${table.rowCount}行 × ${table.colCount}列)`;
        tableItem.appendChild(title);

        const tableElement = document.createElement('table');
        tableElement.innerHTML = '';

        table.data.forEach((row, rowIndex) => {
            const tr = document.createElement('tr');
            row.forEach(cell => {
                // 判断是表头还是表体（第一行作为表头）
                const isHeader = rowIndex === 0;
                const cellElement = document.createElement(isHeader ? 'th' : 'td');

                if (cell.isEmpty) {
                    cellElement.innerHTML = '&nbsp;'; // 保持空单元格的视觉效果
                    cellElement.className = 'empty-cell';
                } else {
                    cellElement.textContent = cell.text;
                }

                // 可以在这里添加合并单元格的支持
                if (cell.rowSpan > 1) cellElement.rowSpan = cell.rowSpan;
                if (cell.colSpan > 1) cellElement.colSpan = cell.colSpan;

                tr.appendChild(cellElement);
            });
            tableElement.appendChild(tr);
        });

        tableItem.appendChild(tableElement);
        container.appendChild(tableItem);
    });
}

// 导出到Excel
function exportToExcel() {
    if (extractedTables.length === 0) return;

    const wb = XLSX.utils.book_new();

    extractedTables.forEach((table, index) => {
        // 转换数据格式：从单元格对象数组转换为文本数组
        const dataArray = table.data.map(row => {
            return row.map(cell => cell.isEmpty ? '' : cell.text);
        });

        const ws = XLSX.utils.aoa_to_sheet(dataArray);
        XLSX.utils.book_append_sheet(wb, ws, `表格${index + 1}_第${table.page}页`);
    });

    XLSX.writeFile(wb, '提取的表格.xlsx');
}

// HTML转义
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}
