declare const process: { argv: string[] };

const routes: Record<string, string> = {
  "/": "Home",
  "/inbox": "Messages",
  "/help": "Support",
};

function resolveRoute(path: string): string {
  const handler = routes[path.trim().toLowerCase()];
  return handler.toUpperCase();
}

for (const path of process.argv.slice(2)) {
  console.log(resolveRoute(path));
}
