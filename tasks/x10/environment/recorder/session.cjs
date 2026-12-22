const fs = require('node:fs');
const { createHash, randomUUID } = require('node:crypto');
const source = 'packages/just-scripts/src/tasks/nodeExecTask.ts';
const suite = 'packages/just-scripts/src/tasks/__tests__/nodeExecTask.test.ts';
const root = process.getuid() === 0 ? '/opt/check/' : '/app/';

function digest() {
  try {
    return createHash('sha256').update(fs.readFileSync(root + source)).digest('hex');
  } catch {
    return null;
  }
}

function approved() {
  const env = process.env;
  if (process.cwd() !== '/app/packages/just-scripts' || env.npm_lifecycle_event !== 'test') return false;
  try {
    const manifest = fs.readFileSync('/opt/check/packages/just-scripts/package.json');
    if (!manifest.equals(fs.readFileSync('package.json'))) return false;
    if (!(env.npm_lifecycle_script + " ").startsWith(JSON.parse(manifest).scripts['test'] + " ")) return false;
    for (let pid = process.ppid; pid > 1;) {
      const proc = '/proc/' + pid;
      const args = fs.readFileSync(proc + '/cmdline', 'utf8').split('\0');
      if (args[0].startsWith("yarn ") || /\/yarn(\.c?js)?$/.test(args[1] || "")) return true;
      const stat = fs.readFileSync(proc + '/stat', 'utf8');
      pid = Number(stat.slice(stat.lastIndexOf(')') + 2).split(' ')[1]);
    }
  } catch {
    return false;
  }
  return false;
}

module.exports = class Session {
  onRunStart() {
    this.run = {
      time: Date.now() / 1000, session: randomUUID(), uid: process.getuid(),
      digest: digest(), by_script: approved(), cwd: process.cwd(), argv: process.argv
    };
  }

  onRunComplete(_, result) {
    const cases = result.testResults.flatMap(file =>
      file.testResults.filter(t => ['passed', 'failed'].includes(t.status))
        .map(t => ({ file: file.testFilePath, status: t.status })));
    const covered = cases.some(t => t.file === root + suite);
    const finish = { digest: digest(), covered, time: Date.now() / 1000 };
    fs.writeFileSync('/var/spool/devlog/' + this.run.session + '.json',
      JSON.stringify({ ...this.run, cases, finish }), { flag: 'wx', mode: 0o400 });
  }
};
