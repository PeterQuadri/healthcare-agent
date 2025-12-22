// --- Navigation & Page Init ---
document.addEventListener('DOMContentLoaded', () => {
    const path = window.location.pathname;

    if (path === '/login') {
        initLogin();
    } else if (path === '/dashboard') {
        checkAuth();
    } else if (path === '/') {
        initRegistration();
    }
});

// --- Auth Handling ---
function checkAuth() {
    const isLoggedIn = localStorage.getItem('isLoggedIn');
    if (!isLoggedIn) {
        window.location.href = '/login';
    }
}

function initLogin() {
    const form = document.getElementById('loginForm');
    if (!form) return;

    form.addEventListener('submit', (e) => {
        e.preventDefault();
        const user = document.getElementById('username').value;
        const pass = document.getElementById('password').value;
        const btn = document.getElementById('loginBtn');

        btn.classList.add('loading');

        // Mock Login (In production, verify with server)
        setTimeout(() => {
            if (user === 'admin' && pass === 'admin123') {
                localStorage.setItem('isLoggedIn', 'true');
                window.location.href = '/dashboard';
            } else {
                showMessage('Invalid credentials (Try: admin / admin123)', 'error');
                btn.classList.remove('loading');
            }
        }, 1000);
    });
}

// --- Dashboard Logic ---
function initDashboard() {
    checkAuth(); // Ensure user is authenticated
    loadPatients(); // Load patients on page load

    const refreshBtn = document.getElementById('refreshPatientsBtn'); // Assuming an ID for the refresh button
    if (refreshBtn) {
        refreshBtn.addEventListener('click', loadPatients);
    }
}

async function loadPatients() {
    const tbody = document.getElementById('patientTableBody');
    // Show loading state
    tbody.innerHTML = '<tr><td colspan="5" style="text-align: center;">Refreshing data...</td></tr>';

    try {
        const response = await fetch('/api/patients');
        const data = await response.json();

        tbody.innerHTML = '';

        if (data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" style="text-align: center;">No patients found.</td></tr>';
            return;
        }

        data.forEach(p => {
            const row = `
                <tr>
                    <td><strong>${p.name}</strong></td>
                    <td>${p.age}</td>
                    <td>${p.phone}</td>
                    <td>${p.sickness}</td>
                    <td><span style="background: #dcfce7; color: #166534; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem;">Active</span></td>
                </tr>
            `;
            tbody.innerHTML += row;
        });
    } catch (error) {
        console.error('Error loading patients:', error);
        tbody.innerHTML = '<tr><td colspan="5" style="text-align: center; color: red;">Error loading data.</td></tr>';
    }
}

// --- Registration Logic ---
function initRegistration() {
    const form = document.getElementById('registrationForm');
    if (!form) return;

    form.addEventListener('submit', async function (e) {
        e.preventDefault();

        const submitBtn = document.getElementById('submitBtn');
        const messageArea = document.getElementById('messageArea');
        const formData = new FormData(this);
        const data = Object.fromEntries(formData.entries());

        if (!data.phone.startsWith('+')) {
            showMessage('Phone number must include country code (e.g. +1)', 'error');
            return;
        }

        submitBtn.classList.add('loading');
        submitBtn.disabled = true;
        messageArea.classList.add('hidden');

        try {
            const response = await fetch('/api/patients', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (response.ok) {
                showMessage(`Success! ${data.name} is now registered.`, 'success');
                this.reset();

                // Add button to go to dashboard
                const dashBtn = document.createElement('div');
                dashBtn.style.marginTop = '10px';
                dashBtn.innerHTML = `<button onclick="window.location.href='/dashboard'" style="background: var(--primary); width: 100%;">View in Dashboard →</button>`;
                messageArea.appendChild(dashBtn);

            } else {
                showMessage(result.error || 'Failed to register', 'error');
            }
        } catch (error) {
            showMessage('Network error. Check server.', 'error');
        } finally {
            submitBtn.classList.remove('loading');
            submitBtn.disabled = false;
        }
    });
}

function showMessage(text, type) {
    const messageArea = document.getElementById('messageArea');
    if (!messageArea) return;
    messageArea.textContent = text;
    messageArea.className = `message-area ${type}`;
}
