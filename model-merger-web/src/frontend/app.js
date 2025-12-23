// 全局变量
let selectedModels = [];
let taskId = null;
let evaluationChart = null;

// DOM 加载完成后执行
document.addEventListener('DOMContentLoaded', () => {
    // 初始化页面
    loadModels();
    initDropzone();
    setupEventListeners();
});

// 加载本地模型列表
async function loadModels() {
    const modelsContainer = document.getElementById('models-container');
    
    try {
        // 调用后端API获取模型列表
        const response = await fetch('http://localhost:8000/api/local-models');
        if (!response.ok) throw new Error('Failed to load models');
        
        const models = await response.json();
        
        // 清空容器
        modelsContainer.innerHTML = '';
        
        // 添加模型卡片
        models.forEach(model => {
            const card = document.createElement('div');
            card.className = 'model-card';
            card.dataset.path = model.path;
            
            card.innerHTML = `
                <h4>${model.name}</h4>
                <p>${model.path}</p>
            `;
            
            // 添加点击事件
            card.addEventListener('click', () => toggleModelSelection(model));
            
            modelsContainer.appendChild(card);
        });
    } catch (error) {
        console.error('Error loading models:', error);
        modelsContainer.innerHTML = `<div class="error">加载模型失败: ${error.message}</div>`;
        
        // 为了演示，添加一些模拟模型
        addMockModels(modelsContainer);
    }
}

// 添加模拟模型（用于演示）
function addMockModels(container) {
    const mockModels = [
        { name: "LLaMA-3-8B", path: "/models/llama3-8b" },
        { name: "Mistral-7B", path: "/models/mistral-7b" },
        { name: "Phi-3-mini", path: "/models/phi3-mini" },
        { name: "Gemma-7B", path: "/models/gemma-7b" },
        { name: "Falcon-7B", path: "/models/falcon-7b" },
        { name: "CodeLlama-7B", path: "/models/codellama-7b" }
    ];
    
    container.innerHTML = '';
    
    mockModels.forEach(model => {
        const card = document.createElement('div');
        card.className = 'model-card';
        card.dataset.path = model.path;
        
        card.innerHTML = `
            <h4>${model.name}</h4>
            <p>${model.path}</p>
        `;
        
        card.addEventListener('click', () => toggleModelSelection(model));
        
        container.appendChild(card);
    });
}

// 切换模型选择状态
function toggleModelSelection(model) {
    const index = selectedModels.findIndex(m => m.path === model.path);
    const card = document.querySelector(`.model-card[data-path="${model.path}"]`);
    
    if (index === -1) {
        // 添加模型
        if (selectedModels.length < 5) { // 限制最多选择5个模型
            selectedModels.push(model);
            if (card) card.classList.add('selected');
            updateSelectedModelsDisplay();
            updateWeightsSliders();
            updateMergeButtonState();
        } else {
            alert('最多只能选择5个模型进行融合');
        }
    } else {
        // 移除模型
        selectedModels.splice(index, 1);
        if (card) card.classList.remove('selected');
        updateSelectedModelsDisplay();
        updateWeightsSliders();
        updateMergeButtonState();
    }
}

// 更新选中模型的显示
function updateSelectedModelsDisplay() {
    const selectedModelsContainer = document.getElementById('selected-models');
    selectedModelsContainer.innerHTML = '';
    
    if (selectedModels.length === 0) {
        selectedModelsContainer.innerHTML = '<p class="no-models">暂无选中的模型</p>';
        return;
    }
    
    selectedModels.forEach((model, index) => {
        const item = document.createElement('div');
        item.className = 'selected-model-item';
        
        item.innerHTML = `
            <div>
                <span class="model-name">${model.name}</span>
                <span class="model-path">${model.path}</span>
            </div>
            <button class="remove-btn" data-index="${index}">×</button>
        `;
        
        // 添加移除按钮事件
        const removeBtn = item.querySelector('.remove-btn');
        removeBtn.addEventListener('click', (e) => {
            const index = parseInt(e.currentTarget.dataset.index);
            removeSelectedModel(index);
        });
        
        selectedModelsContainer.appendChild(item);
    });
}

// 移除选中的模型
function removeSelectedModel(index) {
    const model = selectedModels[index];
    selectedModels.splice(index, 1);
    
    // 更新模型卡片状态
    const card = document.querySelector(`.model-card[data-path="${model.path}"]`);
    if (card) card.classList.remove('selected');
    
    updateSelectedModelsDisplay();
    updateWeightsSliders();
    updateMergeButtonState();
}

// 初始化拖放区域
function initDropzone() {
    const dropzone = document.getElementById('dropzone');
    
    // 拖拽事件
    dropzone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropzone.classList.add('active');
    });
    
    dropzone.addEventListener('dragleave', () => {
        dropzone.classList.remove('active');
    });
    
    dropzone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropzone.classList.remove('active');
        
        // 这里可以处理文件拖放上传
        console.log('Files dropped:', e.dataTransfer.files);
        alert('文件上传功能开发中');
    });
}

// 设置事件监听器
function setupEventListeners() {
    // 开始融合按钮
    document.getElementById('start-merge').addEventListener('click', startMerge);
    
    // 清除选择按钮
    document.getElementById('clear-selection').addEventListener('click', clearSelection);
    
    // 权重滑块变化事件将在updateWeightsSliders中动态添加
}

// 更新权重滑块
function updateWeightsSliders() {
    const weightsContainer = document.getElementById('weights-container');
    
    if (selectedModels.length === 0) {
        weightsContainer.innerHTML = '<p class="no-models">请先选择模型</p>';
        return;
    }
    
    weightsContainer.innerHTML = '<h3>模型权重</h3>';
    
    // 初始化权重，使所有权重相等
    const initialWeight = 1 / selectedModels.length;
    const weights = new Array(selectedModels.length).fill(initialWeight);
    
    selectedModels.forEach((model, index) => {
        const weightItem = document.createElement('div');
        weightItem.className = 'weight-item';
        
        weightItem.innerHTML = `
            <label>
                <span>${model.name}</span>
                <span class="weight-value">${(initialWeight * 100).toFixed(1)}%</span>
            </label>
            <input type="range" class="weight-slider" min="0" max="1" step="0.02 value="${initialWeight}" data-index="${index}">
        `;
        
        weightsContainer.appendChild(weightItem);
    });
    
    // 添加滑块事件监听
    document.querySelectorAll('.weight-slider').forEach(slider => {
        slider.addEventListener('input', updateWeightValues);
    });
}

// 更新权重值显示
function updateWeightValues() {
    const sliders = document.querySelectorAll('.weight-slider');
    const values = Array.from(sliders).map(s => parseFloat(s.value));
    const total = values.reduce((sum, val) => sum + val, 0);
    
    // 归一化权重，使其总和为1
    sliders.forEach((slider, index) => {
        const normalizedWeight = values[index] / Math.max(total, 0.001);
        const valueDisplay = slider.parentElement.querySelector('.weight-value');
        valueDisplay.textContent = `${(normalizedWeight * 100).toFixed(1)}%`;
        
        // 存储归一化后的权重
        slider.dataset.normalizedWeight = normalizedWeight;
    });
}

// 更新融合按钮状态
function updateMergeButtonState() {
    const mergeButton = document.getElementById('start-merge');
    const clearButton = document.getElementById('clear-selection');
    
    if (selectedModels.length >= 2) {
        mergeButton.disabled = false;
    } else {
        mergeButton.disabled = true;
    }
    
    clearButton.disabled = selectedModels.length === 0;
}

// 清除所有选择
function clearSelection() {
    selectedModels.forEach(model => {
        const card = document.querySelector(`.model-card[data-path="${model.path}"]`);
        if (card) card.classList.remove('selected');
    });
    
    selectedModels = [];
    updateSelectedModelsDisplay();
    updateWeightsSliders();
    updateMergeButtonState();
}

// 开始模型融合
async function startMerge() {
    // 获取参数
    const mergeMethod = document.getElementById('merge-method').value;
    const dtype = document.getElementById('dtype').value;
    
    // 获取归一化的权重
    const weights = [];
    document.querySelectorAll('.weight-slider').forEach(slider => {
        weights.push(parseFloat(slider.dataset.normalizedWeight || slider.value));
    });
    
    // 构建请求数据
    const requestData = {
        model_paths: selectedModels.map(m => m.path),
        weights: weights,
        merge_method: mergeMethod,
        dtype: dtype
    };
    
    // 更新UI状态
    updateTaskStatus('running', 0);
    
    try {
        // 调用后端API开始融合
        const response = await fetch('http://localhost:8000/api/merge-models', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestData)
        });
        
        if (!response.ok) throw new Error('Failed to start merge task');
        
        const result = await response.json();

        console.log(result);
        taskId = result.task_id;
        
        // 开始轮询任务状态
        pollTaskStatus();
    } catch (error) {
        console.error('Error starting merge:', error);
        updateTaskStatus('error', 0, `融合任务启动失败: ${error.message}`);
    }
}

// 轮询任务状态
async function pollTaskStatus() {
    if (!taskId) return;
    
    try {
        const response = await fetch(`http://localhost:8000/api/task-status/${taskId}`);
        if (!response.ok) throw new Error('Failed to get task status');
        
        const status = await response.json();
        
        // 更新进度（模拟）
        let progress = 0;
        if (status.status === 'running') {
            progress = Math.min(90, Math.random() * 80 + 10); // 随机进度，最高90%
        } else if (status.status === 'completed') {
            progress = 100;
        }
        
        updateTaskStatus(status.status, progress, status.status);
        
        // 如果任务未完成，继续轮询
        if (status.status === 'running') {
            setTimeout(pollTaskStatus, 2000); // 2秒后再次查询
        } else if (status.status === 'completed' && status.result.success) {
            // 显示结果
            displayResults(status.result);
        } else if (status.status === 'failed') {
            updateTaskStatus('error', 0, status.result.message);
        }
    } catch (error) {
        console.error('Error polling task status:', error);
        setTimeout(pollTaskStatus, 5000); // 5秒后重试
    }
}

// 更新任务状态显示
function updateTaskStatus(status, progress, message) {
    const statusMessage = document.querySelector('.status-message');
    const progressContainer = document.querySelector('.progress-container');
    const progressFill = document.querySelector('.progress-fill');
    const progressText = document.querySelector('.progress-text');
    
    let statusText = message || status;
    
    switch (status) {
        case 'running':
            statusMessage.textContent = `正在融合中... ${statusText}`;
            progressContainer.style.display = 'block';
            progressFill.style.width = `${progress}%`;
            progressText.textContent = `${progress}%`;
            break;
        case 'completed':
            statusMessage.textContent = '融合完成！';
            progressContainer.style.display = 'block';
            progressFill.style.width = '100%';
            progressText.textContent = '100%';
            break;
        case 'error':
            statusMessage.textContent = `错误: ${statusText}`;
            statusMessage.style.color = '#f72585';
            progressContainer.style.display = 'none';
            break;
        default:
            statusMessage.textContent = statusText;
            progressContainer.style.display = 'none';
    }
}

// 显示融合结果
function displayResults(result) {
    const resultsSection = document.getElementById('results-section');
    
    // 更新结果卡片
    document.getElementById('accuracy').textContent = 
        result.evaluation_result ? (result.evaluation_result.accuracy * 100).toFixed(1) + '%' : 'N/A';
    document.getElementById('f1-score').textContent = 
        result.evaluation_result ? result.evaluation_result.f1_score.toFixed(3) : 'N/A';
    document.getElementById('test-cases').textContent = 
        result.evaluation_result ? result.evaluation_result.test_cases : 'N/A';
    document.getElementById('passed').textContent = 
        result.evaluation_result ? result.evaluation_result.passed : 'N/A';
    
    // 显示结果部分
    resultsSection.style.display = 'block';
    
    // 创建评估图表
    createEvaluationChart(result.evaluation_result);
    
    // 显示详细信息
    alert('模型融合和评估完成！\n\n' +
          `融合方法: ${result.merge_details.method}\n` +
          `融合模型: ${result.merge_details.models.join(', ')}\n` +
          `权重: ${result.merge_details.weights.map(w => (w * 100).toFixed(1) + '%').join(', ')}`);
}

// 创建评估结果图表
function createEvaluationChart(evaluation) {
    if (!evaluation) return;
    
    const ctx = document.getElementById('evaluation-chart').getContext('2d');
    
    // 销毁现有图表
    if (evaluationChart) {
        evaluationChart.destroy();
    }
    
    // 创建新图表
    evaluationChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['准确率', 'F1分数'],
            datasets: [{
                label: '评估指标',
                data: [evaluation.accuracy, evaluation.f1_score],
                backgroundColor: [
                    'rgba(67, 97, 238, 0.7)',
                    'rgba(76, 201, 240, 0.7)'
                ],
                borderColor: [
                    'rgba(67, 97, 238, 1)',
                    'rgba(76, 201, 240, 1)'
                ],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 1
                }
            },
            plugins: {
                title: {
                    display: true,
                    text: '模型评估结果'
                },
                legend: {
                    display: false
                }
            }
        }
    });
}