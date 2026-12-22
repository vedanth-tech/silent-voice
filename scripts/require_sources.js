// Placeholder guard: the real build scripts and frontend sources were never
// committed. This fails the build loudly instead of shipping an empty site.
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');

const REQUIRED_SOURCES = {
  web: [
    'templates/portal.html',
    'templates/index.html',
    'static',
    'static/js/vendor/firebase.js',
    'static/manifest.webmanifest',
    'static/sw.js',
    'static/robots.txt',
    'static/sitemap.xml',
    'model/sign_model.json',
    'scripts/firebase_entry.js',
  ],
  mobile: [
    'templates/portal.html',
    'templates/index.html',
    'static',
    'model/sign_model.json',
  ],
};

function requireSources(scriptName, target) {
  const missing = REQUIRED_SOURCES[target].filter(
    (relativePath) => !fs.existsSync(path.join(ROOT, relativePath))
  );

  const lines = [`\n[silentvoice] ${scriptName} cannot run.`];

  if (missing.length > 0) {
    lines.push(
      '',
      'These frontend sources are missing from the repository:',
      ...missing.map((p) => `  - ${p}`),
      '',
      'They exist only on the machine the project was created on and were never pushed.',
      'Commit and push the templates/, static/, model/ and scripts/ folders, then redeploy.'
    );
  } else {
    lines.push(
      '',
      'The frontend sources are present, but this is a placeholder script.',
      `Commit and push the original scripts/${scriptName} from the machine the project was created on.`
    );
  }

  console.error(lines.join('\n') + '\n');
  process.exit(1);
}

module.exports = { requireSources };
