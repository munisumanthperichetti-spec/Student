const form = document.getElementById('studentForm');
const tableBody = document.getElementById('studentTableBody');
const searchInput = document.getElementById('searchInput');
const message = document.getElementById('formMessage');
const submitButton = document.getElementById('submitButton');
const cancelEdit = document.getElementById('cancelEdit');
const formTitle = document.getElementById('formTitle');
let students = [];
let editingId = null;

async function loadStudents() {
  const response = await fetch('/api/students');
  students = await response.json();
  renderTable();
}

function renderTable() {
  const query = searchInput.value.trim().toLowerCase();
  const filtered = students.filter(student =>
    student.name.toLowerCase().includes(query) || student.roll_number.toLowerCase().includes(query)
  );
  tableBody.innerHTML = '';
  document.getElementById('emptyState').hidden = filtered.length !== 0;

  filtered.forEach(student => {
    const pass = student.average >= 40;
    const eligible = student.attendance >= 65;
    const row = document.createElement('tr');
    row.innerHTML = `
      <td class="student-name"><strong>${escapeHtml(student.name)}</strong><span>${escapeHtml(student.roll_number)} · ${escapeHtml(student.email)}</span></td>
      <td>${escapeHtml(student.department)}</td>
      <td><strong>${student.total}</strong> / 500<br><span>${student.average}% avg</span></td>
      <td>${student.attendance}%<br><span class="badge ${eligible ? 'eligible' : 'not-eligible'}">${eligible ? 'Eligible' : 'Not Eligible'}</span></td>
      <td><span class="badge ${pass ? 'pass' : 'fail'}">${pass ? 'Pass' : 'Fail'}</span></td>
      <td><button class="action-btn edit-btn" data-id="${student.id}">Edit</button><button class="action-btn delete-btn" data-id="${student.id}">Delete</button></td>`;
    tableBody.appendChild(row);
  });

  document.getElementById('totalCount').textContent = students.length;
  document.getElementById('passCount').textContent = students.filter(s => s.average >= 40).length;
  document.getElementById('eligibleCount').textContent = students.filter(s => s.attendance >= 65).length;
}

function escapeHtml(value) {
  const element = document.createElement('span');
  element.textContent = value;
  return element.innerHTML;
}

function updateLiveTotals() {
  let total = 0;
  let count = 0;
  for (let i = 1; i <= 5; i++) {
    const value = Number(form.elements[`mark${i}`].value);
    if (value >= 0) { total += value; count++; }
  }
  document.getElementById('liveTotal').textContent = `${total} / 500`;
  document.getElementById('liveAverage').textContent = `${count ? (total / 5).toFixed(2) : 0}%`;
}

form.addEventListener('input', updateLiveTotals);
searchInput.addEventListener('input', renderTable);

form.addEventListener('submit', async event => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(form).entries());
  const url = editingId ? `/api/students/${editingId}` : '/api/students';
  const response = await fetch(url, {
    method: editingId ? 'PUT' : 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(data)
  });
  const result = await response.json();
  message.textContent = result.error || result.message;
  message.className = `message ${response.ok ? 'success' : 'error'}`;
  if (response.ok) {
    resetForm();
    await loadStudents();
  }
});

function resetForm() {
  form.reset();
  editingId = null;
  formTitle.textContent = 'Register Student';
  submitButton.textContent = 'Register Student';
  cancelEdit.hidden = true;
  updateLiveTotals();
}

cancelEdit.addEventListener('click', resetForm);

tableBody.addEventListener('click', async event => {
  const button = event.target.closest('button');
  if (!button) return;
  const id = Number(button.dataset.id);
  if (button.classList.contains('delete-btn')) {
    if (!confirm('Delete this student?')) return;
    const response = await fetch(`/api/students/${id}`, {method: 'DELETE'});
    if (response.ok) await loadStudents();
  } else {
    const student = students.find(item => item.id === id);
    editingId = id;
    form.elements.name.value = student.name;
    form.elements.rollNumber.value = student.roll_number;
    form.elements.email.value = student.email;
    form.elements.phone.value = student.phone;
    form.elements.department.value = student.department;
    for (let i = 1; i <= 5; i++) form.elements[`mark${i}`].value = student[`mark${i}`];
    form.elements.attendance.value = student.attendance;
    formTitle.textContent = 'Edit Student';
    submitButton.textContent = 'Update Student';
    cancelEdit.hidden = false;
    updateLiveTotals();
    window.scrollTo({top: 0, behavior: 'smooth'});
  }
});

loadStudents();
