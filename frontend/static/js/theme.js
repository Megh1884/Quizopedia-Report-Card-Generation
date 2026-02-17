/**
 * Quizopedia - Dark / Light theme toggle
 */
const THEME_KEY = 'quizopedia_theme';

function getTheme() {
  try {
    return localStorage.getItem(THEME_KEY) || 'light';
  } catch {
    return 'light';
  }
}

function setTheme(value) {
  const theme = value === 'dark' ? 'dark' : 'light';
  try {
    localStorage.setItem(THEME_KEY, theme);
  } catch (_) {}
  document.documentElement.setAttribute('data-theme', theme);
  document.documentElement.classList.toggle('dark', theme === 'dark');
  return theme;
}

function initTheme() {
  const theme = getTheme();
  document.documentElement.setAttribute('data-theme', theme);
  document.documentElement.classList.toggle('dark', theme === 'dark');
}

function toggleTheme() {
  const current = getTheme();
  return setTheme(current === 'dark' ? 'light' : 'dark');
}

function renderThemeToggle(containerIdOrElement) {
  const el = typeof containerIdOrElement === 'string'
    ? document.getElementById(containerIdOrElement)
    : containerIdOrElement;
  if (!el) return;
  const theme = getTheme();
  el.innerHTML = `
    <button type="button" id="themeToggle" class="theme-toggle p-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-700 transition" aria-label="Toggle theme">
      <span class="theme-icon-dark hidden"><svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20"><path d="M17.293 13.293A8 8 0 016.707 2.707a8.001 8.001 0 1010.586 10.586z"/></svg></span>
      <span class="theme-icon-light"><svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 2a1 1 0 011 1v1a1 1 0 11-2 0V3a1 1 0 011-1zm4 8a4 4 0 11-8 0 4 4 0 018 0zm-.464 4.95l.707.707a1 1 0 001.414-1.414l-.707-.707a1 1 0 00-1.414 1.414zm2.12-10.607a1 1 0 010 1.414l-.706.707a1 1 0 11-1.414-1.414l.707-.707a1 1 0 011.414 0zM17 11a1 1 0 100-2h-1a1 1 0 100 2h1zm-7 4a1 1 0 011 1v1a1 1 0 11-2 0v-1a1 1 0 011-1zM5.05 6.464A1 1 0 106.465 5.05l-.708-.707a1 1 0 00-1.414 1.414l.707.707zm1.414 8.486l-.707.707a1 1 0 01-1.414-1.414l.707-.707a1 1 0 011.414 1.414zM4 11a1 1 0 100-2H3a1 1 0 000 2h1z" clip-rule="evenodd"/></svg></span>
    </button>
  `;
  function updateIcons() {
    const isDark = getTheme() === 'dark';
    el.querySelector('.theme-icon-dark').classList.toggle('hidden', !isDark);
    el.querySelector('.theme-icon-light').classList.toggle('hidden', isDark);
  }
  updateIcons();
  el.querySelector('#themeToggle').addEventListener('click', function () {
    toggleTheme();
    updateIcons();
  });
}

document.addEventListener('DOMContentLoaded', initTheme);
