(() => {
  const form = document.getElementById('marks-form');
  if (!form) return;
  const fields = ['python', 'c', 'dsa'].map(id => document.getElementById(id));
  const totalNode = document.getElementById('live-total');
  const averageNode = document.getElementById('live-average');
  const meter = document.getElementById('live-meter-fill');
  const meterTrack = document.querySelector('.live-meter');
  const rows = [...document.querySelectorAll('.subject-row')];
  const name = document.getElementById('name');
  const maxMark = Number(form.dataset.maxMark);
  const passMark = Number(form.dataset.passMark);
  const subjectCount = Number(form.dataset.subjectCount);

  function readMark(field) {
    const raw = field.value.trim();
    if (!/^[0-9]+$/.test(raw)) return null;
    const value = Number(raw);
    return value <= maxMark ? value : null;
  }

  function update() {
    const values = fields.map(readMark);
    values.forEach((value, index) => {
      const row = rows[index];
      const track = row.querySelector('.row-track span');
      const valid = value !== null;
      track.style.width = valid ? `${value / maxMark * 100}%` : '0%';
      track.style.background = valid && value < passMark ? 'var(--red)' : 'var(--acid)';
      row.classList.toggle('invalid-mark', fieldInvalid(fields[index]));
      fields[index].setAttribute('aria-invalid', String(fieldInvalid(fields[index])));
    });
    const complete = values.every(value => value !== null);
    if (!complete) {
      totalNode.textContent = '—';
      averageNode.textContent = '—';
      meter.style.width = '0%';
      meterTrack.setAttribute('aria-valuenow', '0');
      return;
    }
    const total = values.reduce((sum, value) => sum + value, 0);
    const average = total / subjectCount;
    totalNode.textContent = String(total);
    averageNode.textContent = average.toFixed(1);
    meter.style.width = `${average / maxMark * 100}%`;
    meterTrack.setAttribute('aria-valuenow', average.toFixed(1));
  }

  function fieldInvalid(field) {
    const raw = field.value.trim();
    return raw !== '' && readMark(field) === null;
  }

  fields.forEach(field => field.addEventListener('input', update));
  form.addEventListener('submit', event => {
    const nameError = !name.value.trim()
      ? "Please enter the student's name."
      : name.value.length > name.maxLength
        ? `Student name must be ${name.maxLength} characters or fewer.`
        : '';
    name.setCustomValidity(nameError);
    fields.forEach(field => {
      const valid = field.value.trim() !== '' && readMark(field) !== null;
      field.setCustomValidity(valid || field.value.trim() === ''
        ? ''
        : `Enter a whole number from 0 to ${maxMark}.`);
    });
    const firstInvalid = fields.find(field => field.value.trim() === '' || readMark(field) === null);
    if (nameError || firstInvalid) {
      event.preventDefault();
      if (nameError) name.focus();
      else firstInvalid.focus();
      form.reportValidity();
    }
  });
  name.addEventListener('input', () => name.setCustomValidity(''));
  fields.forEach(field => field.addEventListener('input', () => field.setCustomValidity('')));
  document.querySelector('[data-print-report]')?.addEventListener('click', () => window.print());
  update();
})();
