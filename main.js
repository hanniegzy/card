// 主页面JavaScript

let selectedCardTag = null;
let isEditMode = false;

// 页面加载时获取数据
document.addEventListener('DOMContentLoaded', function() {
    loadCards();
});

// 加载卡片列表
async function loadCards(keyword = '') {
    const tbody = document.getElementById('cardsTableBody');
    tbody.innerHTML = '<tr><td colspan="9" class="loading">加载中...</td></tr>';

    try {
        const url = keyword ? `/api/cards?keyword=${encodeURIComponent(keyword)}` : '/api/cards';
        const response = await fetch(url);
        const data = await response.json();

        if (data.success) {
            displayCards(data.data);
        } else {
            tbody.innerHTML = `<tr><td colspan="9" class="loading">${data.message || '加载失败'}</td></tr>`;
        }
    } catch (error) {
        tbody.innerHTML = '<tr><td colspan="9" class="loading">网络错误，请稍后重试</td></tr>';
    }
}

// 显示卡片列表
function displayCards(cards) {
    const tbody = document.getElementById('cardsTableBody');

    if (cards.length === 0) {
        tbody.innerHTML = '<tr><td colspan="9" class="loading">暂无数据</td></tr>';
        return;
    }

    tbody.innerHTML = cards.map(card => `
        <tr onclick="selectCard('${card.tag_number}')" data-tag="${card.tag_number}">
            <td>${escapeHtml(card.tag_number || '')}</td>
            <td>${escapeHtml(card.name || '')}</td>
            <td>${escapeHtml(card.unit || '')}</td>
            <td>${formatValue(card.normal_value)}</td>
            <td>${formatValue(card.upper_limit)}</td>
            <td>${formatValue(card.lower_limit)}</td>
            <td>${formatValue(card.alarm_upper_limit)}</td>
            <td>${formatValue(card.alarm_lower_limit)}</td>
            <td>${escapeHtml(card.remarks || '')}</td>
        </tr>
    `).join('');
}

// 格式化数值
function formatValue(value) {
    if (value === null || value === undefined || value === '') {
        return '';
    }
    return parseFloat(value).toFixed(2);
}

// HTML转义
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 选择卡片
function selectCard(tagNumber) {
    // 移除之前的选中状态
    document.querySelectorAll('#cardsTableBody tr').forEach(tr => {
        tr.classList.remove('selected');
    });

    // 添加选中状态
    const row = document.querySelector(`tr[data-tag="${tagNumber}"]`);
    if (row) {
        row.classList.add('selected');
        selectedCardTag = tagNumber;
    }
}

// 搜索处理
function handleSearch() {
    const keyword = document.getElementById('searchInput').value.trim();
    loadCards(keyword);
}

// 显示添加卡片模态框
function showAddCardModal() {
    isEditMode = false;
    selectedCardTag = null;
    document.getElementById('modalTitle').textContent = '新建工艺卡片';
    document.getElementById('cardForm').reset();
    document.getElementById('tag_number').disabled = false;
    document.getElementById('modalErrorMessage').textContent = '';
    document.getElementById('cardModal').style.display = 'block';
}

// 编辑选中的卡片
async function editSelectedCard() {
    if (!selectedCardTag) {
        showToast('请先选择要修改的卡片！', 'error');
        return;
    }

    try {
        const response = await fetch(`/api/cards/${selectedCardTag}`);
        const data = await response.json();

        if (data.success) {
            isEditMode = true;
            document.getElementById('modalTitle').textContent = '修改工艺卡片';
            document.getElementById('tag_number').value = data.data.tag_number;
            document.getElementById('tag_number').disabled = true;
            document.getElementById('name').value = data.data.name || '';
            document.getElementById('unit').value = data.data.unit || '';
            document.getElementById('normal_value').value = data.data.normal_value || '';
            document.getElementById('upper_limit').value = data.data.upper_limit || '';
            document.getElementById('lower_limit').value = data.data.lower_limit || '';
            document.getElementById('alarm_upper_limit').value = data.data.alarm_upper_limit || '';
            document.getElementById('alarm_lower_limit').value = data.data.alarm_lower_limit || '';
            document.getElementById('remarks').value = data.data.remarks || '';
            document.getElementById('modalErrorMessage').textContent = '';
            document.getElementById('cardModal').style.display = 'block';
        } else {
            showToast(data.message || '获取卡片信息失败！', 'error');
        }
    } catch (error) {
        showToast('网络错误，请稍后重试！', 'error');
    }
}

// 关闭模态框
function closeCardModal() {
    document.getElementById('cardModal').style.display = 'none';
    document.getElementById('cardForm').reset();
    selectedCardTag = null;
    isEditMode = false;
}

// 删除选中的卡片
async function deleteSelectedCard() {
    if (!selectedCardTag) {
        showToast('请先选择要删除的卡片！', 'error');
        return;
    }

    if (!confirm(`确定要删除位号为 "${selectedCardTag}" 的工艺卡片吗？`)) {
        return;
    }

    try {
        const response = await fetch(`/api/cards/${selectedCardTag}`, {
            method: 'DELETE'
        });
        const data = await response.json();

        if (data.success) {
            showToast('删除成功！', 'success');
            selectedCardTag = null;
            loadCards();
        } else {
            showToast(data.message || '删除失败！', 'error');
        }
    } catch (error) {
        showToast('网络错误，请稍后重试！', 'error');
    }
}

// 表单提交
// 表单提交（修改后的完整代码）
document.getElementById('cardForm').addEventListener('submit', async function(e) {
    e.preventDefault();

    const formData = {
        tag_number: document.getElementById('tag_number').value.trim(),
        name: document.getElementById('name').value.trim(),
        unit: document.getElementById('unit').value.trim(),
        normal_value: document.getElementById('normal_value').value.trim(),
        upper_limit: document.getElementById('upper_limit').value.trim(),
        lower_limit: document.getElementById('lower_limit').value.trim(),
        alarm_upper_limit: document.getElementById('alarm_upper_limit').value.trim(),
        alarm_lower_limit: document.getElementById('alarm_lower_limit').value.trim(),
        remarks: document.getElementById('remarks').value.trim()
    };

    if (!formData.tag_number || !formData.name) {
        document.getElementById('modalErrorMessage').textContent = '位号和名称为必填项！';
        return;
    }

    const submitBtn = this.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    submitBtn.textContent = '保存中...';

    try {
        let url, method;
        if (isEditMode) {
            url = `/api/cards/${selectedCardTag}`;
            method = 'PUT';
        } else {
            url = '/api/cards';
            method = 'POST';
        }

        const response = await fetch(url, {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        const data = await response.json();

        if (data.success) {
            showToast(data.message || '保存成功！', 'success');
            // 【关键修改1】：成功时先还原按钮状态，再关闭弹窗
            submitBtn.disabled = false;
            submitBtn.textContent = '保存';
            closeCardModal();
            loadCards();
        } else {
            document.getElementById('modalErrorMessage').textContent = data.message || '保存失败！';
            submitBtn.disabled = false;
            submitBtn.textContent = '保存';
        }
    } catch (error) {
        document.getElementById('modalErrorMessage').textContent = '网络错误，请稍后重试！';
        submitBtn.disabled = false;
        submitBtn.textContent = '保存';
    }
});

// 点击模态框外部关闭
window.onclick = function(event) {
    const modal = document.getElementById('cardModal');
    if (event.target == modal) {
        closeCardModal();
    }
}

// 显示消息提示
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type} show`;

    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

