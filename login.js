// 登录页面JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginForm');
    const errorMessage = document.getElementById('errorMessage');

    loginForm.addEventListener('submit', async function(e) {
        e.preventDefault();

        const username = document.getElementById('username').value.trim();
        const password = document.getElementById('password').value.trim();

        if (!username || !password) {
            showError('请输入用户名和密码！');
            return;
        }

        // 禁用提交按钮
        const submitBtn = loginForm.querySelector('button[type="submit"]');
        submitBtn.disabled = true;
        submitBtn.textContent = '登录中...';

        try {
            const formData = new FormData(loginForm);
            const response = await fetch('/login', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success) {
                // 登录成功，跳转到主页面
                window.location.href = '/main';
            } else {
                showError(data.message || '登录失败！');
                submitBtn.disabled = false;
                submitBtn.textContent = '登录';
            }
        } catch (error) {
            showError('网络错误，请稍后重试！');
            submitBtn.disabled = false;
            submitBtn.textContent = '登录';
        }
    });

    function showError(message) {
        errorMessage.textContent = message;
        errorMessage.style.display = 'block';
    }
});

