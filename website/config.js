window.PANTHEON_RELEASE = {
  version: 'v1.0.0',
  site: 'https://pantheon-d58.pages.dev',
  repo: 'https://github.com/bebecoincoin/pantheon',
  releases: 'https://github.com/bebecoincoin/pantheon/releases',
  assets: {
    appimage: 'https://github.com/bebecoincoin/pantheon/releases/download/v1.0.0/Pantheon-1.0.0.AppImage',
    sourceZip: 'https://github.com/bebecoincoin/pantheon/archive/refs/tags/v1.0.0.zip',
  },
};

document.addEventListener('DOMContentLoaded', () => {
  const cfg = window.PANTHEON_RELEASE;

  document.querySelectorAll('[data-dl="appimage"]').forEach((el) => {
    el.href = cfg.assets.appimage;
    el.setAttribute('download', 'Pantheon-1.0.0.AppImage');
  });

  document.querySelectorAll('[data-dl="source"]').forEach((el) => {
    el.href = cfg.assets.sourceZip;
    el.setAttribute('download', '');
  });

  document.querySelectorAll('[data-repo]').forEach((el) => {
    el.href = cfg.repo;
  });

  document.querySelectorAll('[data-releases]').forEach((el) => {
    el.href = cfg.releases;
  });

  document.querySelectorAll('[data-site]').forEach((el) => {
    el.href = cfg.site;
  });

  document.querySelectorAll('[data-version]').forEach((el) => {
    el.textContent = cfg.version.replace('v', '');
  });

  const cmd = document.getElementById('cmd-appimage');
  if (cmd) {
    cmd.textContent =
      'wget -O Pantheon-1.0.0.AppImage \\\n  ' + cfg.assets.appimage + '\n' +
      'chmod +x Pantheon-1.0.0.AppImage\n./Pantheon-1.0.0.AppImage';
  }

  const navDl = document.getElementById('nav-dl');
  if (navDl) navDl.href = '#download';
})();
