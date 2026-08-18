document.addEventListener('DOMContentLoaded', function () {
  if (window.lucide) window.lucide.createIcons();
  document.querySelectorAll('[data-tabs]').forEach(function (group) {
    group.querySelectorAll('[data-tab]').forEach(function (button) {
      button.addEventListener('click', function () {
        group.querySelectorAll('[data-tab]').forEach(function (item) { item.classList.toggle('active', item === button); });
        var root = group.parentElement;
        root.querySelectorAll('[data-panel]').forEach(function (panel) { panel.classList.toggle('active', panel.dataset.panel === button.dataset.tab); });
      });
    });
  });
  document.querySelectorAll('[data-options]').forEach(function (box) {
    box.querySelectorAll('.option').forEach(function (option) { option.addEventListener('click', function () { box.querySelectorAll('.option').forEach(function (item) { item.classList.remove('selected'); }); option.classList.add('selected'); }); });
    box.addEventListener('keydown', function (event) { if (event.key === 'Enter' || event.key === ' ') { var option = event.target.closest('.option'); if (option) { event.preventDefault(); option.click(); } } });
  });
  document.querySelectorAll('[data-submit]').forEach(function (button) { button.addEventListener('click', function () {
    var root = button.closest('.phone'); var selected = root.querySelector('.option.selected');
    if (!selected) return showToast(root, '先圈一个答案，教练才能批改');
    root.querySelectorAll('.option').forEach(function (option) { option.classList.toggle('correct', option.dataset.correct === 'true'); });
    if (selected.dataset.correct !== 'true') selected.classList.add('wrong');
    root.querySelector('[data-feedback]')?.classList.remove('hidden'); button.classList.add('hidden'); root.querySelector('[data-next]')?.classList.remove('hidden');
  }); });
  document.querySelectorAll('[data-next]').forEach(function (button) { button.addEventListener('click', function () { var root = button.closest('.phone'); root.querySelector('[data-feedback]')?.classList.add('hidden'); root.querySelector('[data-submit]')?.classList.remove('hidden'); button.classList.add('hidden'); root.querySelectorAll('.option').forEach(function (x) { x.classList.remove('selected','correct','wrong'); }); showToast(root, '下一题已就位，继续保持节奏！'); }); });
  document.querySelectorAll('[data-generate]').forEach(function (button) { button.addEventListener('click', function () { var root = button.closest('.phone'); var input = root.querySelector('textarea'); if (!input?.value.trim()) return showToast(root, '写下一个想学的主题再出发'); button.disabled = true; button.textContent = '生成中...'; var meter = root.querySelector('.meter span'); var n = 0; var timer = setInterval(function () { n += 20; if (meter) meter.style.width = n + '%'; if (n >= 100) { clearInterval(timer); button.disabled = false; button.textContent = '重新生成'; showToast(root, '题库好了，去挑战吧！'); } }, 180); }); });
  document.querySelectorAll('textarea[data-count]').forEach(function (input) { var count = input.closest('.phone').querySelector('[data-count-target]'); var update = function () { if (count) count.textContent = input.value.length + ' / 120'; }; input.addEventListener('input', update); update(); });
  document.querySelectorAll('[data-upload]').forEach(function (input) { input.addEventListener('change', function () { showToast(input.closest('.phone'), (input.files?.[0]?.name || '资料') + ' 已加入解析队列'); }); });
  document.querySelectorAll('[data-modal]').forEach(function (button) { button.addEventListener('click', function () { document.querySelector(button.dataset.modal)?.classList.remove('hidden'); }); });
  document.querySelectorAll('[data-close]').forEach(function (button) { button.addEventListener('click', function () { button.closest('.modal')?.classList.add('hidden'); }); });
  document.querySelectorAll('[data-toast]').forEach(function (button) { button.addEventListener('click', function () { showToast(button.closest('.phone'), button.dataset.toast); }); });
});
function showToast(root, text) { if (!root) return; root.querySelector('.toast')?.remove(); var toast = document.createElement('div'); toast.className = 'toast'; toast.textContent = text; root.appendChild(toast); setTimeout(function () { toast.remove(); }, 2400); }
