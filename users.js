// 用户管理页面JavaScript

let selectedUsername = null;

// 页面加载时获取数据
document.addEventListener('DOMContentLoaded', function() {
    loadUsers();
});

// 加载用户列表
async function loadUsers() {
    const tbody = document.getElementById('usersTableBody');
    tbody.innerHTML = '<tr><td colspan="3" class="loading">加载中...</td></tr>';

    try {
        const response = await fetch('/api/users');
        const data = await response.json();

        if (data.success) {
            displayUsers(data.data);
        } else {
            tbody.innerHTML = `<tr><td colspan="3" class="loading">${data.message || '加载失败'}</td></tr>`;
        }
    } catch (error) {
        tbody.innerHTML = '<tr><td colspan="3" class="loading">网络错误，请稍后重试</td></tr>';
    }
}

// 显示用户列表
function displayUsers(users) {
    const tbody = document.getElementById('usersTableBody');

    if (users.length === 0) {
        tbody.innerHTML = '<tr><td colspan="3" class="loading">暂无用户</td></tr>';
        return;
    }

    tbody.innerHTML = users.map(user => `
        <tr onclick="selectUser('${user.username}')" data-username="${user.username}">
            <td>${user.id}</td>
            <td>${escapeHtml(user.username)}</td>
            <td>${user.created_at || ''}</td>
        </tr>
    `).join('');
}

// HTML转义
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 选择用户
function selectUser(username) {
    // 移除之前的选中状态
    document.querySelectorAll('#usersTableBody tr').forEach(tr => {
        tr.classList.remove('selected');
    });

    // 添加选中状态
    const row = document.querySelector(`tr[data-username="${username}"]`);
    if (row) {
        row.classList.add('selected');
        selectedUsername = username;
    }
}

// 显示添加用户模态框
function showAddUserModal() {
    selectedUsername = null;
    document.getElementById('userForm').reset();
    document.getElementById('modalErrorMessage').textContent = '';
    document.getElementById('userModal').style.display = 'block';
}

// 关闭模态框
function closeUserModal() {
    document.getElementById('userModal').style.display = 'none';
    document.getElementById('userForm').reset();
    selectedUsername = null;
}

// 删除选中的用户
async function deleteSelectedUser() {
    if (!selectedUsername) {
        showToast('请先选择要删除的用户！', 'error');
        return;
    }

    if (selectedUsername === 'admin') {
        showToast('不能删除admin用户！', 'error');
        return;
    }

    if (!confirm(`确定要删除用户 "${selectedUsername}" 吗？`)) {
        return;
    }

    try {
        const response = await fetch(`/api/users/${selectedUsername}`, {
            method: 'DELETE'
        });
        const data = await response.json();

        if (data.success) {
            showToast('删除成功！', 'success');
            selectedUsername = null;
            loadUsers();
        } else {
            showToast(data.message || '删除失败！', 'error');
        }
    } catch (error) {
        showToast('网络错误，请稍后重试！', 'error');
    }
}

// 表单提交
document.getElementById('userForm').addEventListener('submit', async function(e) {
    e.preventDefault();

    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value.trim();

    if (!username || !password) {
        document.getElementById('modalErrorMessage').textContent = '用户名和密码不能为空！';
        return;
    }

    const submitBtn = this.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    submitBtn.textContent = '保存中...';

    try {
        const response = await fetch('/api/users', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password })
        });

        const data = await response.json();

        if (data.success) {
            showToast('用户添加成功！', 'success');
            closeUserModal();
            loadUsers();
        } else {
            document.getElementById('modalErrorMessage').textContent = data.message || '添加失败！';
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
    const modal = document.getElementById('userModal');
    if (event.target == modal) {
        closeUserModal();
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

