/**
 * 增强的表格识别模块
 * 使用更先进的算法来检测和提取PDF中的表格结构
 */

class EnhancedTableExtractor {
    constructor() {
        // 默认参数
        this.defaultConfig = {
            // 列检测参数
            columnThreshold: 20,          // 列对齐容差（像素）
            minColumnCount: 2,            // 最小列数
            maxColumnGap: 150,            // 最大列间距（超过则认为是不同表格）

            // 行检测参数
            rowThreshold: 15,             // 行对齐容差（像素）
            minRowCount: 2,               // 最小行数

            // 表格参数
            minTableSize: 6,              // 最小单元格数量（行数 × 列数）
            maxEmptyCellRatio: 0.5,       // 最大空单元格比例

            // 单元格参数
            minCellWidth: 30,             // 最小单元格宽度
            minCellHeight: 15             // 最小单元格高度
        };

        this.config = { ...this.defaultConfig };
    }

    /**
     * 设置配置参数
     */
    setConfig(config) {
        this.config = { ...this.config, ...config };
    }

    /**
     * 从PDF文本内容提取表格
     * @param {Array} textItems - PDF.js返回的文本项数组
     * @param {Number} pageNum - 页码
     * @returns {Array} 提取的表格数组
     */
    extractTables(textItems, pageNum) {
        // 预处理：提取文本元素的坐标信息
        const elements = this._preprocessTextItems(textItems);

        // 检测列
        const columns = this._detectColumns(elements);
        if (columns.length < this.config.minColumnCount) {
            return []; // 列数太少，不是表格
        }

        // 检测行
        const rows = this._detectRows(elements);
        if (rows.length < this.config.minRowCount) {
            return []; // 行数太少，不是表格
        }

        // 构建网格
        const grid = this._buildGrid(elements, rows, columns);

        // 提取表格区域
        const tables = this._extractTableRegions(grid, rows, columns);

        // 转换为表格数据结构
        return tables.map(table => this._convertToTableStructure(table, pageNum));
    }

    /**
     * 预处理文本项，提取坐标信息
     */
    _preprocessTextItems(textItems) {
        return textItems.map(item => {
            const transform = item.transform;
            const width = item.width || 0;
            const height = item.height || (item.transform[0] || 0);
            const fontSize = item.transform[0] || 12;

            return {
                text: item.str,
                x: transform[4],                    // 左边X坐标
                y: transform[5],                    // 底边Y坐标（PDF坐标系）
                width: width || (item.str.length * fontSize * 0.6),
                height: height || fontSize,
                fontSize: fontSize,
                // 转换为顶部Y坐标（更直观）
                yTop: transform[5] - height
            };
        });
    }

    /**
     * 检测列边界
     * 使用K-means聚类算法检测列
     */
    _detectColumns(elements) {
        if (elements.length === 0) return [];

        // 收集所有文本元素的X坐标
        const xCoords = elements.map(e => e.x).sort((a, b) => a - b);

        // 使用聚类算法检测列
        const clusters = this._clusterCoordinates(xCoords, this.config.columnThreshold);

        // 计算每个列的中心点
        return clusters.map(cluster => {
            const sum = cluster.reduce((acc, val) => acc + val, 0);
            return sum / cluster.length;
        }).sort((a, b) => a - b);
    }

    /**
     * 检测行边界
     * 使用Y坐标聚类
     */
    _detectRows(elements) {
        if (elements.length === 0) return [];

        // 使用顶部Y坐标（更稳定）
        const yCoords = elements.map(e => e.yTop).sort((a, b) => b - a);

        // 聚类检测行
        const clusters = this._clusterCoordinates(yCoords, this.config.rowThreshold);

        // 计算每行的中心点
        return clusters.map(cluster => {
            const sum = cluster.reduce((acc, val) => acc + val, 0);
            return sum / cluster.length;
        }).sort((a, b) => b - a); // 从上到下排序
    }

    /**
     * 坐标聚类算法
     * 将相近的坐标归为一类
     */
    _clusterCoordinates(coords, threshold) {
        if (coords.length === 0) return [];

        const clusters = [];
        let currentCluster = [coords[0]];

        for (let i = 1; i < coords.length; i++) {
            if (Math.abs(coords[i] - coords[i - 1]) <= threshold) {
                currentCluster.push(coords[i]);
            } else {
                clusters.push(currentCluster);
                currentCluster = [coords[i]];
            }
        }

        if (currentCluster.length > 0) {
            clusters.push(currentCluster);
        }

        return clusters;
    }

    /**
     * 构建网格结构
     */
    _buildGrid(elements, rows, columns) {
        const grid = [];

        // 初始化网格
        for (let row = 0; row < rows.length; row++) {
            grid[row] = [];
            for (let col = 0; col < columns.length; col++) {
                grid[row][col] = {
                    text: '',
                    elements: [],
                    isEmpty: true
                };
            }
        }

        // 将文本元素分配到网格单元
        elements.forEach(element => {
            // 找到对应的行和列
            const rowIndex = this._findClosestIndex(element.yTop, rows);
            const colIndex = this._findClosestIndex(element.x, columns);

            if (rowIndex >= 0 && colIndex >= 0) {
                grid[rowIndex][colIndex].elements.push(element);
                grid[rowIndex][colIndex].text += (grid[rowIndex][colIndex].text ? ' ' : '') + element.text;
                grid[rowIndex][colIndex].isEmpty = false;
            }
        });

        return grid;
    }

    /**
     * 找到最接近的坐标索引
     */
    _findClosestIndex(value, array) {
        let minDiff = Infinity;
        let minIndex = -1;

        array.forEach((item, index) => {
            const diff = Math.abs(value - item);
            if (diff < minDiff) {
                minDiff = diff;
                minIndex = index;
            }
        });

        return minIndex;
    }

    /**
     * 提取表格区域
     * 从网格中识别连续的表格区域
     */
    _extractTableRegions(grid, rows, columns) {
        if (grid.length === 0 || grid[0].length === 0) return [];

        const tables = [];
        const visited = new Set();

        for (let startRow = 0; startRow < grid.length; startRow++) {
            for (let startCol = 0; startCol < grid[0].length; startCol++) {
                const key = `${startRow},${startCol}`;

                if (!visited.has(key) && !grid[startRow][startCol].isEmpty) {
                    // 尝试从这个单元格开始扩展表格
                    const tableRegion = this._expandTableRegion(grid, startRow, startCol, visited);

                    if (this._isValidTable(tableRegion)) {
                        tables.push(tableRegion);
                    }
                }
            }
        }

        // 合并重叠的表格
        return this._mergeOverlappingTables(tables);
    }

    /**
     * 从起始单元格扩展表格区域
     */
    _expandTableRegion(grid, startRow, startCol, visited) {
        let endRow = startRow;
        let endCol = startCol;

        // 向下扩展
        while (endRow + 1 < grid.length && this._hasContentInRow(grid, endRow + 1, startCol, grid[0].length)) {
            endRow++;
        }

        // 向右扩展
        while (endCol + 1 < grid[0].length && this._hasContentInColumn(grid, endCol + 1, startRow, endRow)) {
            endCol++;
        }

        // 标记已访问的单元格
        for (let row = startRow; row <= endRow; row++) {
            for (let col = startCol; col <= endCol; col++) {
                visited.add(`${row},${col}`);
            }
        }

        return {
            startRow,
            endRow,
            startCol,
            endCol,
            grid: grid
        };
    }

    /**
     * 检查指定行是否有内容
     */
    _hasContentInRow(grid, row, startCol, endCol) {
        for (let col = startCol; col <= endCol; col++) {
            if (!grid[row][col].isEmpty) {
                return true;
            }
        }
        return false;
    }

    /**
     * 检查指定列是否有内容
     */
    _hasContentInColumn(grid, col, startRow, endRow) {
        for (let row = startRow; row <= endRow; row++) {
            if (!grid[row][col].isEmpty) {
                return true;
            }
        }
        return false;
    }

    /**
     * 验证是否为有效表格
     */
    _isValidTable(tableRegion) {
        const { startRow, endRow, startCol, endCol } = tableRegion;
        const rowCount = endRow - startRow + 1;
        const colCount = endCol - startCol + 1;
        const size = rowCount * colCount;

        // 检查最小大小
        if (size < this.config.minTableSize) {
            return false;
        }

        // 计算空单元格比例
        let emptyCount = 0;
        for (let row = startRow; row <= endRow; row++) {
            for (let col = startCol; col <= endCol; col++) {
                if (tableRegion.grid[row][col].isEmpty) {
                    emptyCount++;
                }
            }
        }

        const emptyRatio = emptyCount / size;
        return emptyRatio <= this.config.maxEmptyCellRatio;
    }

    /**
     * 合并重叠的表格
     */
    _mergeOverlappingTables(tables) {
        if (tables.length === 0) return [];

        // 按起始位置排序
        tables.sort((a, b) => {
            if (a.startRow !== b.startRow) return a.startRow - b.startRow;
            return a.startCol - b.startCol;
        });

        const merged = [];
        let current = tables[0];

        for (let i = 1; i < tables.length; i++) {
            const next = tables[i];

            // 检查是否重叠
            if (this._isOverlapping(current, next)) {
                // 合并
                current = this._mergeTableRegions(current, next);
            } else {
                merged.push(current);
                current = next;
            }
        }

        merged.push(current);
        return merged;
    }

    /**
     * 检查两个表格区域是否重叠
     */
    _isOverlapping(table1, table2) {
        return !(table1.endRow < table2.startRow ||
                 table2.endRow < table1.startRow ||
                 table1.endCol < table2.startCol ||
                 table2.endCol < table1.startCol);
    }

    /**
     * 合并两个表格区域
     */
    _mergeTableRegions(table1, table2) {
        return {
            startRow: Math.min(table1.startRow, table2.startRow),
            endRow: Math.max(table1.endRow, table2.endRow),
            startCol: Math.min(table1.startCol, table2.startCol),
            endCol: Math.max(table1.endCol, table2.endCol),
            grid: table1.grid
        };
    }

    /**
     * 将表格区域转换为数据结构
     */
    _convertToTableStructure(tableRegion, pageNum) {
        const { startRow, endRow, startCol, endCol, grid } = tableRegion;
        const tableData = [];

        for (let row = startRow; row <= endRow; row++) {
            const rowData = [];
            for (let col = startCol; col <= endCol; col++) {
                const cell = grid[row][col];
                rowData.push({
                    text: cell.text,
                    isEmpty: cell.isEmpty,
                    // 可以添加更多属性，如合并单元格信息等
                    rowSpan: 1,
                    colSpan: 1
                });
            }
            tableData.push(rowData);
        }

        return {
            page: pageNum,
            data: tableData,
            rowCount: endRow - startRow + 1,
            colCount: endCol - startCol + 1
        };
    }
}

// 导出为全局变量
window.EnhancedTableExtractor = EnhancedTableExtractor;
