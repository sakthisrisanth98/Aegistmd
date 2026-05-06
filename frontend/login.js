const loginForm = document.getElementById('login-form');
const loginError = document.getElementById('login-error');
const loginButton = document.getElementById('login-button');

loginForm?.addEventListener('submit', async (event) => {
    event.preventDefault();
    loginError.textContent = '';
    loginButton.disabled = true;
    loginButton.textContent = 'Signing in...';

    const payload = {
        identity: document.getElementById('identity').value.trim(),
        password: document.getElementById('password').value
    };

    try {
        const res = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
            credentials: 'same-origin'
        });

        const data = await res.json();
        if (!res.ok || !data.success) {
            loginError.textContent = data.error || 'Login failed';
            document.getElementById('password')?.focus();
            return;
        }

        window.location.href = '/enterprise.html';
    } catch (error) {
        loginError.textContent = 'Unable to reach the server';
    } finally {
        loginButton.disabled = false;
        loginButton.textContent = 'Login';
    }
});
