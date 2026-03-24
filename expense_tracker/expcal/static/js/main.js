function toggleForm(showSignup) {
    const signup = document.getElementById('signup-panel');
    const signin = document.getElementById('signin-panel');
    const switchText = document.getElementById('switch-text');
    if (showSignup) {
        signup.classList.remove('hidden');
        signin.classList.add('hidden');
        switchText.textContent = 'Already have an account?';
    } else {
        signin.classList.remove('hidden');
        signup.classList.add('hidden');
        switchText.textContent = 'Need an account?';
    }
}

function openEditModal(id, title, amount, category, date, note) {
    document.getElementById('edit-modal').style.display = 'block';
    document.getElementById('edit-title').value = title;
    document.getElementById('edit-amount').value = amount;
    document.getElementById('edit-category').value = category;
    document.getElementById('edit-date').value = date;
    document.getElementById('edit-note').value = note;
    document.getElementById('edit-form').action = `/edit-expense/${id}/`;
}

function closeEditModal() {
    document.getElementById('edit-modal').style.display = 'none';
}

// Password strength indicator
document.getElementById('signup-password')?.addEventListener('input', function() {
    const password = this.value;
    const bar = document.getElementById('strength-bar');
    const text = document.getElementById('strength-text');
    let strength = 0;
    if (password.length >= 8) strength++;
    if (/[a-z]/.test(password)) strength++;
    if (/[A-Z]/.test(password)) strength++;
    if (/[0-9]/.test(password)) strength++;
    if (/[^A-Za-z0-9]/.test(password)) strength++;
    const width = (strength / 5) * 100;
    bar.style.setProperty('--width', width + '%');
    bar.style.width = width + '%';
    const labels = ['Very Weak', 'Weak', 'Fair', 'Good', 'Strong'];
    text.textContent = labels[strength - 1] || 'Password strength';
});

// Close modal on outside click
window.onclick = function(event) {
    const modal = document.getElementById('edit-modal');
    if (event.target == modal) {
        modal.style.display = 'none';
    }
}

// For tracking page: optional highlight of category summary
if (window.location.pathname.includes('/tracker')) {
    const rows = document.querySelectorAll('.cat-row');
    rows.forEach((row, idx) => {
        row.style.borderLeft = `4px solid hsl(${(idx*60)%360}, 70%, 50%)`;
    });
}
