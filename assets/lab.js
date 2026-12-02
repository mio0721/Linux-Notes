const permissionLab = document.querySelector('[data-perms]');
if (permissionLab) {
  permissionLab.addEventListener('change', event => {
    permissionLab.querySelector('output').textContent = event.target.checked ? '744　-rwxr--r--' : '644　-rw-r--r--';
  });
}
const processLab = document.querySelector('[data-process]');
if (processLab) {
  const states = ['Shell 等待命令，尚无后台任务', 'sleep 300 &　启动子进程，示例 PID 4120', 'ps 查询 4120　状态 S，正在等待计时结束', 'kill -TERM 4120　Shell 发出终止信号', 'wait 4120　Shell 已回收子进程，ps 查询无记录'];
  let step = 0;
  processLab.querySelector('button').addEventListener('click', event => {
    step = (step + 1) % states.length;
    processLab.querySelector('output').textContent = states[step];
    event.target.textContent = step === states.length - 1 ? '重新开始' : '下一步';
  });
}

const copyLab = document.querySelector('[data-copy-lab]');
if (copyLab) {
  copyLab.addEventListener('click', async () => {
    const code = copyLab.parentElement.querySelector('code');
    try {
      await navigator.clipboard.writeText(code.textContent);
      copyLab.textContent = '✓';
      copyLab.setAttribute('aria-label', '已复制实验命令');
    } catch {
      const range = document.createRange();
      range.selectNodeContents(code);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      copyLab.title = '命令已选中，请手动复制';
    }
  });
}


document.querySelectorAll('.command-explanations').forEach(section => {
  const heading = section.querySelector('h2');
  if (!heading || heading.textContent.trim() !== '逐条读懂命令和输出') return;

  section.querySelectorAll('h3 > code').forEach(code => {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'copy-command';
    button.textContent = '复制';
    button.setAttribute('aria-label', `复制命令：${code.textContent}`);
    button.addEventListener('click', async () => {
      let copied = false;
      try {
        if (navigator.clipboard && window.isSecureContext) {
          await navigator.clipboard.writeText(code.textContent);
          copied = true;
        }
      } catch {
        // Continue with the selection-based fallback.
      }
      if (!copied) {
        const field = document.createElement('textarea');
        field.value = code.textContent;
        field.setAttribute('readonly', '');
        field.style.position = 'fixed';
        field.style.left = '-9999px';
        document.body.append(field);
        field.select();
        try {
          copied = document.execCommand('copy');
        } catch {
          copied = false;
        }
        field.remove();
      }
      button.textContent = copied ? '已复制' : '复制失败';
      window.setTimeout(() => { button.textContent = '复制'; }, 2000);
    });
    code.parentElement.append(' ', button);
  });
});

document.querySelectorAll('[data-explain]').forEach(button => {
  button.addEventListener('click', () => {
    const dialog = document.getElementById(button.dataset.explain);
    if (dialog && !dialog.open) {
      dialog.showModal();
      document.documentElement.classList.add('command-dialog-open');
    }
  });
});

document.querySelectorAll('.command-dialog').forEach(dialog => {
  dialog.addEventListener('close', () => {
    if (!document.querySelector('.command-dialog[open]')) {
      document.documentElement.classList.remove('command-dialog-open');
    }
  });
  dialog.querySelector('.command-dialog-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const bounds = dialog.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right ||
        event.clientY < bounds.top || event.clientY > bounds.bottom) dialog.close();
  });
});

document.querySelectorAll('.explanation-hint').forEach(hint => {
  const button = hint.querySelector('button');
  if (button.hasAttribute('data-explain')) return;
  button.addEventListener('click', () => {
    const isOpen = hint.classList.contains('is-open');
    document.querySelectorAll('.explanation-hint.is-open').forEach(item => item.classList.remove('is-open'));
    if (!isOpen) hint.classList.add('is-open');
  });
});
document.addEventListener('click', event => {
  if (!event.target.closest('.explanation-hint')) {
    document.querySelectorAll('.explanation-hint.is-open').forEach(item => item.classList.remove('is-open'));
  }
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape') {
    document.querySelectorAll('.explanation-hint.is-open').forEach(item => item.classList.remove('is-open'));
    if (document.activeElement.closest('.explanation-hint')) document.activeElement.blur();
  }
});
