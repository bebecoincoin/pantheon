window.PANTHEON_RELEASE = {
  version: 'v1.0.0',
  repo: 'https://github.com/bebecoincoin/Pantheon',
  site: 'https://pantheon-cyber.pages.dev',
  assets: {
    appimage: 'https://github.com/bebecoincoin/Pantheon/releases/download/v1.0.0/Pantheon-1.0.0.AppImage',
    windowsZip: 'https://github.com/bebecoincoin/Pantheon/releases/download/v1.0.0/Pantheon-Windows-1.0.0.zip',
    sourceZip: 'https://github.com/bebecoincoin/Pantheon/archive/refs/tags/v1.0.0.zip',
  },
};

document.addEventListener('DOMContentLoaded', () => {
  const cfg = window.PANTHEON_RELEASE;
  document.querySelectorAll('[data-dl]').forEach((el) => {
    el.addEventListener('click', (e) => {
      e.preventDefault();
      const kind = el.getAttribute('data-dl');
      const url = kind === 'appimage' ? cfg.assets.appimage
        : kind === 'windows' ? cfg.assets.windowsZip
        : cfg.assets.sourceZip;
      window.open(url, '_blank');
    });
  });
  document.querySelectorAll('[data-repo]').forEach((el) => {
    el.setAttribute('href', cfg.repo);
  });
  document.querySelectorAll('[data-version]').forEach((el) => {
    el.textContent = cfg.version.replace('v', '');
  });
});
