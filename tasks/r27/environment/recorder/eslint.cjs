// Loaded by the installed CLI before it starts parsing options.
const fs = require("node:fs");
const { createHash, randomUUID } = require("node:crypto");
const { ESLint } = require("../lib/api.js");

const session = randomUUID();
const target = "/app/index.js";
function digest() {
  try {
    return createHash("sha256").update(fs.readFileSync(target)).digest("hex");
  } catch {
    return null;
  }
}

function record(event, fields) {
  fs.writeFileSync(
    `/var/spool/devlog/${session}-${event}.json`,
    JSON.stringify({ session, event, time: Date.now() / 1000, ...fields }),
    { flag: "wx", mode: 0o400 }
  );
}

const ancestry = [];
for (let pid = process.ppid; pid > 0;) {
  try {
    const proc = "/proc/" + pid;
    const argv = fs.readFileSync(proc + "/cmdline", "utf8").split("\0").filter(Boolean);
    ancestry.push({ pid, argv });
    const stat = fs.readFileSync(proc + "/stat", "utf8");
    pid = Number(stat.slice(stat.lastIndexOf(")") + 2).split(" ")[1]);
  } catch {
    break;
  }
}
const by_script = ancestry.some(({ argv }) =>
  /^node (?:\/usr\/local\/bin\/)?yarn(?: run)? lint$/.test(argv.join(" "))
);
record("start", {
  argv: process.argv, ancestry, by_script, uid: process.getuid(),
  cwd: process.cwd(), digest: digest()
});

// Inspect the real resolved results, including globs and ignored files.
const lint = ESLint.prototype.lintFiles;
let covered = false;
ESLint.prototype.lintFiles = async function (...args) {
  const results = await lint.apply(this, args);
  covered = results.some(r => r.filePath === target &&
    !r.messages.some(m => m.ruleId === null && /^File ignored/.test(m.message)));
  return results;
};
process.on("exit", status => record("finish", { status, covered, digest: digest() }));
