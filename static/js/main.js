const regForm = document.getElementById('registerForm');
if (regForm) {
    regForm.addEventListener('submit', function(e) {
        let isValid = true;
        const login = document.getElementById('regLogin').value;
        if (!/^[a-zA-Z0-9]{6,}$/.test(login)) {
            document.getElementById('errLogin').textContent = 'Логин должен содержать только латиницу и цифры (от 6 символов)';
            isValid = false;
        } else { document.getElementById('errLogin').textContent = ''; }

        const pass = document.getElementById('regPass').value;
        if (pass.length < 8) {
            document.getElementById('errPass').textContent = 'Пароль должен быть не менее 8 символов';
            isValid = false;
        } else { document.getElementById('errPass').textContent = ''; }

        const fio = document.getElementById('regFio').value;
        if (!/^[А-Яа-яЁё\s]+$/.test(fio)) {
            document.getElementById('errFio').textContent = 'ФИО должно содержать только кириллицу и пробелы';
            isValid = false;
        } else { document.getElementById('errFio').textContent = ''; }

        const phone = document.getElementById('regPhone').value;
        if (!/^8\(\d{3}\)\d{3}-\d{2}-\d{2}$/.test(phone)) {
            document.getElementById('errPhone').textContent = 'Формат телефона: 8(XXX)XXX-XX-XX';
            isValid = false;
        } else { document.getElementById('errPhone').textContent = ''; }

        const email = document.getElementById('regEmail').value;
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
            document.getElementById('errEmail').textContent = 'Введите корректный email';
            isValid = false;
        } else { document.getElementById('errEmail').textContent = ''; }

        if (!isValid) e.preventDefault();
    });
}

const roomSelect = document.getElementById('roomSelect');
const roomImage = document.getElementById('roomImage');
if (roomSelect && roomImage) {
    roomSelect.addEventListener('change', function() {
        const selectedOption = this.options[this.selectedIndex];
        const newImageSrc = selectedOption.getAttribute('data-img');
        if (newImageSrc) roomImage.src = newImageSrc;
    });
}

const statusFilter = document.getElementById('statusFilter');
if (statusFilter) {
    statusFilter.addEventListener('change', function() {
        const selectedStatus = this.value;
        const cards = document.querySelectorAll('.req-item');
        cards.forEach(card => {
            const cardStatus = card.getAttribute('data-status');
            if (selectedStatus === 'all' || cardStatus === selectedStatus) {
                card.style.display = '';
            } else {
                card.style.display = 'none';
            }
        });
    });
}
// Задание 3: Микроанимации и фильтрация карточек