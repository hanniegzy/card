// 备份恢复页面JavaScript

// 页面加载时获取备份列表
document.addEventListener('DOMContentLoaded', function() {
    loadBackups();
});

// 格式化文件大小
function formatFileSize(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// 创建备份
async function createBackup() {
    const backupName = document.getElementById('backupName').value.trim();

    if (!confirm('确定要创建备份吗？')) {
        return;
    }

    try {
        const response = await fetch('/api/backup', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ name: backupName || null })
        });

        const data = await response.json();

        if (data.success) {
            showToast(`备份创建成功！文件名: ${data.filename}`, 'success');
            document.getElementById('backupName').value = '';
            loadBackups();
        } else {
            showToast(data.message || '备份失败！', 'error');
        }
    } catch (error) {
        showToast('网络错误，请稍后重试！', 'error');
    }
}

// 加载备份列表
async function loadBackups() {
    const tbody = document.getElementById('backupsTableBody');
    tbody.innerHTML = '<tr><td colspan="5" class="loading">加载中...</td></tr>';

    try {
        const response = await fetch('/api/backup');
        const data = await response.json();

        if (data.success) {
            displayBackups(data.data);
        } else {
            tbody.innerHTML = `<tr><td colspan="5" class="loading">${data.message || '加载失败'}</td></tr>`;
        }
    } catch (error) {
        tbody.innerHTML = '<tr><td colspan="5" class="loading">网络错误，请稍后重试</td></tr>';
    }
}

// 显示备份列表
function displayBackups(backups) {
    const tbody = document.getElementById('backupsTableBody');

    if (backups.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="loading">暂无备份文件</td></tr>';
        return;
    }

    tbody.innerHTML = backups.map(backup => `
        <tr>
            <td>${escapeHtml(backup.filename)}</td>
            <td>${formatFileSize(backup.size)}</td>
            <td>${backup.created_time || ''}</td>
            <td>${backup.modified_time || ''}</td>
            <td>
                <button class="btn btn-primary btn-sm" onclick="restoreBackup('${escapeHtml(backup.filename)}')">恢复</button>
                <button class="btn btn-danger btn-sm" onclick="deleteBackup('${escapeHtml(backup.filename)}')">删除</button>
            </td>
        </tr>
    `).join('');
}

// HTML转义
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 恢复备份
async function restoreBackup(filename) {
    if (!confirm(`⚠️ 警告：恢复备份 "${filename}" 将覆盖当前所有数据！\n\n确定要继续吗？`)) {
        return;
    }

    if (!confirm('这是最后一次确认，恢复操作不可撤销！\n\n确定要继续吗？')) {
        return;
    }

    try {
        const response = await fetch('/api/backup/restore', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ filename })
        });

        const data = await response.json();

        if (data.success) {
            showToast('备份恢复成功！页面将刷新...', 'success');
            setTimeout(() => {
                window.location.reload();
            }, 2000);
        } else {
            showToast(data.message || '恢复失败！', 'error');
        }
    } catch (error) {
        showToast('网络错误，请稍后重试！', 'error');
    }
}

// 删除备份
async function deleteBackup(filename) {
    if (!confirm(`确定要删除备份文件 "${filename}" 吗？`)) {
        return;
    }

    try {
        const response = await fetch(`/api/backup/${encodeURIComponent(filename)}`, {
            method: 'DELETE'
        });

        const data = await response.json();

        if (data.success) {
            showToast('删除成功！', 'success');
            loadBackups();
        } else {
            showToast(data.message || '删除失败！', 'error');
        }
    } catch (error) {
        showToast('网络错误，请稍后重试！', 'error');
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

