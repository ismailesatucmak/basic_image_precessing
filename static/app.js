// ── Durum ──────────────────────────────────────────────
let operations = [];
let selectedOp = null;
let img2Loaded = false;

// ── DOM referansları ───────────────────────────────────
const opList        = document.getElementById('op-list');
const paramsArea    = document.getElementById('params-area');
const img2Slot      = document.getElementById('img2-slot');
const applyBtn      = document.getElementById('apply-btn');
const downloadBtn   = document.getElementById('download-btn');
const continueBtn   = document.getElementById('continue-btn');
const resetBtn      = document.getElementById('reset-btn');
const originalImg   = document.getElementById('original-img');
const dropZone      = document.getElementById('drop-zone');
const resultImg     = document.getElementById('result-img');
const resultZone    = document.getElementById('result-zone');
const resultHolder  = document.getElementById('result-placeholder');
const fileInput     = document.getElementById('file-input');
const file2Input    = document.getElementById('file2-input');
const histRow       = document.getElementById('histogram-row');
const histImg       = document.getElementById('histogram-img');
const noisyRow      = document.getElementById('noisy-row');
const noisyImg      = document.getElementById('noisy-img');
const img2Preview   = document.getElementById('img2-preview');
const toast         = document.getElementById('toast');

// ── Debounce ───────────────────────────────────────────
function debounce(fn, ms) {
  let t;
  return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), ms); };
}

const liveApply = debounce(() => applyOperation(false), 280);

// ── Görüntü yükleme ────────────────────────────────────
async function uploadImage(file, slot) {
  const fd = new FormData();
  fd.append('file', file);
  fd.append('slot', slot);
  const res = await fetch('/api/upload', { method: 'POST', body: fd });
  return res.json();
}

fileInput.addEventListener('change', async () => {
  const file = fileInput.files[0];
  if (!file) return;
  const data = await uploadImage(file, 1);
  if (!data.ok) return showToast(data.error, 'error');
  showOriginal(data.preview);
  fileInput.value = '';
});

file2Input.addEventListener('change', async () => {
  const file = file2Input.files[0];
  if (!file) return;
  const data = await uploadImage(file, 2);
  if (!data.ok) return showToast(data.error, 'error');
  img2Preview.src = data.preview;
  img2Preview.hidden = false;
  img2Loaded = true;
  file2Input.value = '';
  liveApply();
});

// Drag & drop — görüntü 1
dropZone.addEventListener('dragover', e => {
  e.preventDefault();
  dropZone.classList.add('drag-over');
});
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('drag-over'));
dropZone.addEventListener('drop', async e => {
  e.preventDefault();
  dropZone.classList.remove('drag-over');
  const file = e.dataTransfer.files[0];
  if (!file) return;
  const data = await uploadImage(file, 1);
  if (!data.ok) return showToast(data.error, 'error');
  showOriginal(data.preview);
});

dropZone.addEventListener('click', () => fileInput.click());

function showOriginal(src) {
  originalImg.src = src;
  originalImg.hidden = false;
  const hint = dropZone.querySelector('span');
  if (hint) hint.hidden = true;
  resultImg.hidden = true;
  resultHolder.hidden = false;
  downloadBtn.hidden = true;
  histRow.hidden = true;
  noisyRow.hidden = true;
}

// ── İşlem uygula (ortak) ───────────────────────────────
async function applyOperation(withFeedback = true) {
  if (originalImg.hidden) {
    if (withFeedback) showToast('Önce bir görüntü yükleyin!', 'error');
    return;
  }
  if (selectedOp && selectedOp.requires_img2 && !img2Loaded) {
    if (withFeedback) showToast('Bu işlem için Görüntü 2 yükleyin!', 'error');
    return;
  }

  let spinner = null;
  if (withFeedback) {
    spinner = document.createElement('div');
    spinner.className = 'spinner-overlay';
    spinner.innerHTML = '<div class="spinner"></div>';
    resultZone.appendChild(spinner);
  }

  const params = collectParams();
  let data;
  try {
    const res = await fetch('/api/process', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ operation: selectedOp.key, params }),
    });
    data = await res.json();
  } catch (err) {
    if (spinner) spinner.remove();
    if (withFeedback) showToast('Sunucuya bağlanılamadı', 'error');
    return;
  }
  if (spinner) spinner.remove();

  if (!data.ok) {
    if (withFeedback) showToast(data.error, 'error');
    return;
  }

  if (selectedOp.key === 'histogram') {
    if (data.original) showOriginal(data.original);
    showResult(data.result);
    histImg.src = data.histogram;
    histRow.hidden = false;
    noisyRow.hidden = true;
    return;
  }

  if (data.noisy) {
    noisyImg.src = data.noisy;
    noisyRow.hidden = false;
    showResult(data.result);
    histRow.hidden = true;
    return;
  }

  showResult(data.result);
  histRow.hidden = true;
  noisyRow.hidden = true;
}

applyBtn.addEventListener('click', () => applyOperation(true));

function showResult(src) {
  resultImg.src = src;
  resultImg.hidden = false;
  resultHolder.hidden = true;
  downloadBtn.hidden = false;
  downloadBtn.dataset.src = src;
  continueBtn.hidden = false;
  resetBtn.hidden = false;
}

// ── İndir ──────────────────────────────────────────────
downloadBtn.addEventListener('click', () => {
  const a = document.createElement('a');
  a.href = downloadBtn.dataset.src;
  a.download = 'sonuc.png';
  a.click();
});

// ── İşlenmiş ile devam et ──────────────────────────────
continueBtn.addEventListener('click', async () => {
  const res = await fetch('/api/use_result', { method: 'POST' });
  const data = await res.json();
  if (!data.ok) return showToast(data.error, 'error');
  showOriginal(data.preview);
  showToast('İşlenmiş görüntü aktif görüntü olarak ayarlandı');
});

// ── Orijinale dön ──────────────────────────────────────
resetBtn.addEventListener('click', async () => {
  const res = await fetch('/api/reset', { method: 'POST' });
  const data = await res.json();
  if (!data.ok) return showToast(data.error, 'error');
  showOriginal(data.preview);
  continueBtn.hidden = true;
  resetBtn.hidden = true;
  showToast('Orijinal görüntüye dönüldü');
});

// ── Toast bildirimi ────────────────────────────────────
let toastTimer = null;
function showToast(msg, type = 'success') {
  toast.textContent = msg;
  toast.className = `toast ${type}`;
  toast.hidden = false;
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.hidden = true; }, 3500);
}

// ── Parametre toplama ──────────────────────────────────
function collectParams() {
  const params = {};
  paramsArea.querySelectorAll('[data-name]').forEach(el => {
    params[el.dataset.name] = (el.type === 'range' || el.type === 'number')
      ? parseFloat(el.value) : el.value;
  });
  return params;
}

// ── Parametre paneli render ────────────────────────────
function renderParams(op) {
  paramsArea.innerHTML = '';
  if (op.params.length === 0) {
    paramsArea.innerHTML = '<p style="color:var(--muted);font-size:12px;padding:4px 0">Parametre yok</p>';
    return;
  }
  op.params.forEach(param => {
    const row = document.createElement('div');
    row.className = 'param-row';

    const lbl = document.createElement('label');
    lbl.textContent = param.name;

    if (param.type === 'slider') {
      const valSpan = document.createElement('span');
      valSpan.className = 'param-value';
      valSpan.textContent = param.default;

      const input = document.createElement('input');
      input.type = 'range';
      input.min = param.min;
      input.max = param.max;
      input.step = param.step ?? 1;
      input.value = param.default;
      input.dataset.name = param.name;
      input.addEventListener('input', () => {
        valSpan.textContent = parseFloat(input.value).toFixed(
          String(param.step).includes('.') ? String(param.step).split('.')[1].length : 0
        );
        liveApply();
      });

      row.appendChild(lbl);
      row.appendChild(input);
      row.appendChild(valSpan);

    } else if (param.type === 'number') {
      const input = document.createElement('input');
      input.type = 'number';
      input.min = param.min;
      input.max = param.max;
      input.value = param.default;
      input.dataset.name = param.name;
      input.addEventListener('change', liveApply);
      row.appendChild(lbl);
      row.appendChild(input);

    } else if (param.type === 'select') {
      const sel = document.createElement('select');
      sel.dataset.name = param.name;
      param.options.forEach(opt => {
        const o = document.createElement('option');
        o.value = o.textContent = opt;
        if (opt === param.default) o.selected = true;
        sel.appendChild(o);
      });
      sel.addEventListener('change', liveApply);
      row.appendChild(lbl);
      row.appendChild(sel);
    }

    paramsArea.appendChild(row);
  });
}

// ── İşlem seçimi ──────────────────────────────────────
function selectOp(index) {
  selectedOp = operations[index];

  [...opList.children].forEach((li, i) =>
    li.classList.toggle('active', i === index));

  renderParams(selectedOp);

  img2Slot.hidden = !selectedOp.requires_img2;
  if (!selectedOp.requires_img2) {
    img2Loaded = false;
    img2Preview.hidden = true;
  }

  histRow.hidden = true;
  noisyRow.hidden = true;

  liveApply();
}

// ── Başlangıç ─────────────────────────────────────────
async function init() {
  const res = await fetch('/api/operations');
  operations = await res.json();

  operations.forEach((op, i) => {
    const li = document.createElement('li');
    li.textContent = op.label;
    li.dataset.key = op.key;
    li.addEventListener('click', () => selectOp(i));
    opList.appendChild(li);
  });

  selectOp(0);
}

init();
