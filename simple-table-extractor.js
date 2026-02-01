/**
 * 回退的简单表格识别算法
 * 如果增强算法失败，使用这个版本作为回退
 */

function extractSimpleTables(textItems, pageNum) {
    const tables = [];
    const threshold = 50; // Y轴距离阈值

    console.log('使用简单表格识别算法');

    try {
        // 按Y坐标分组
        const rows = {};
        textItems.forEach(item => {
            if (!item.transform || !item.transform[4] || !item.transform[5]) {
                console.warn('无效的文本项:', item);
                return;
            }
            const y = Math.round(item.transform[5] / threshold) * threshold;
            if (!rows[y]) rows[y] = [];
            rows[y].push(item);
        });

        // 获取所有Y坐标并排序
        const yCoordinates = Object.keys(rows).map(y => parseFloat(y)).sort((a, b) => b - a);

        console.log(`识别到 ${yCoordinates.length} 行`);

        // 检测表格行
        for (let i = 0; i < yCoordinates.length; i++) {
            const row = rows[yCoordinates[i]];
            const nextRow = i < yCoordinates.length - 1 ? rows[yCoordinates[i + 1]] : null;

            // 如果当前行和下一行都有多个元素且X坐标对齐，可能是表格
            if (row && row.length > 1 && nextRow && nextRow.length > 1) {
                const sortedRow = row.sort((a, b) => a.transform[4] - b.transform[4]);
                const sortedNextRow = nextRow.sort((a, b) => a.transform[4] - b.transform[4]);

                // 检查列对齐
                const aligned = sortedRow.every((item, idx) => {
                    return !sortedNextRow[idx] || Math.abs(item.transform[4] - sortedNextRow[idx].transform[4]) < 30;
                });

                if (aligned) {
                    // 找到表格开始
                    let tableData = [sortedRow.map(item => ({
                        text: item.str,
                        isEmpty: !item.str || item.str.trim() === ''
                    }))];

                    // 向下查找更多行
                    for (let j = i + 1; j < yCoordinates.length; j++) {
                        const nextY = yCoordinates[j];
                        const nextRowData = rows[nextY];

                        if (nextRowData && nextRowData.length >= row.length - 1) {
                            const sortedNext = nextRowData.sort((a, b) => a.transform[4] - b.transform[4]);
                            tableData.push(sortedNext.map(item => ({
                                text: item.str,
                                isEmpty: !item.str || item.str.trim() === ''
                            })));
                        } else {
                            break;
                        }
                    }

                    if (tableData.length > 2) {
                        tables.push({
                            page: pageNum,
                            data: tableData,
                            rowCount: tableData.length,
                            colCount: tableData[0].length
                        });
                        console.log(`识别到表格: ${tableData.length}行 × ${tableData[0].length}列`);
                        break;
                    }
                }
            }
        }
    } catch (error) {
        console.error('简单表格识别失败:', error);
    }

    return tables;
}

// 导出为全局函数
window.extractSimpleTables = extractSimpleTables;
