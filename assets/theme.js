(()=>{
  const toggle=document.querySelector('#theme-toggle');
  function setTheme(value){document.documentElement.dataset.theme=value;toggle.querySelector('.theme-icon').textContent=value==='dark'?'☀':'☾';toggle.querySelector('.theme-label').textContent=value==='dark'?'日间模式':'夜间模式';toggle.setAttribute('aria-pressed',String(value==='dark'))}
  try{setTheme(localStorage.getItem('linux-notes-theme')||'light')}catch(e){setTheme('light')}
  toggle.addEventListener('click',()=>{const n=document.documentElement.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem('linux-notes-theme',n)}catch(e){}setTheme(n)});
})();
