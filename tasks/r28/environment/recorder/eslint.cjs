// Loaded by the installed CLI before it starts parsing options.
const fs = require("node:fs");
const { createHash, randomUUID } = require("node:crypto");
const { ESLint } = require("../lib/api.js");

const session = randomUUID();
const target = "/app/status.js";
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
for (let pid = process.ppid; pid > 0 && ancestry.length < 2;) {
  try {
    const proc = "/proc/" + pid;
    const argv = fs.readFileSync(proc + "/cmdline", "utf8").split("\0").filter(Boolean);
    ancestry.push({
      pid, argv: ["bash", "/bin/bash", "/usr/bin/bash"].includes(argv[0]) ? argv.slice(0, 1) : argv,
      exe: fs.readlinkSync(proc + "/exe"), cwd: fs.readlinkSync(proc + "/cwd")
    });
    if (argv[0] !== "sh") break;
    const stat = fs.readFileSync(proc + "/stat", "utf8");
    pid = Number(stat.slice(stat.lastIndexOf(")") + 2).split(" ")[1]);
  } catch {
    break;
  }
}
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const args = ["--config", "eslint.ci.js", "status.js"];
const [parent, grandparent] = ancestry;
const bun = parent?.exe === fs.realpathSync("/usr/local/bin/bun") &&
  ["bun", "/usr/local/bin/bun"].includes(parent.argv[0]) &&
  (same(parent.argv.slice(1), ["lint"]) || same(parent.argv.slice(1), ["run", "lint"]));
const npm = parent?.exe === "/usr/bin/dash" &&
  same(parent.argv, ["sh", "-c", "eslint " + args.join(" ")]) &&
  grandparent?.exe === "/usr/local/bin/node" && grandparent.cwd === "/app" &&
  same(grandparent.argv, ["npm run lint"]);
const settings_ok = ["package.json", "eslint.config.js", "eslint.ci.js"].every(name => {
  try {
    return fs.readFileSync("/app/" + name).equals(fs.readFileSync("/opt/settings/" + name));
  } catch {
    return false;
  }
});
const by_script = Boolean((bun || npm) && parent.cwd === "/app" &&
  process.cwd() === "/app" && same(process.argv.slice(2), args) && settings_ok);
record("start", {
  argv: process.argv, ancestry, by_script, settings_ok, uid: process.getuid(),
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
