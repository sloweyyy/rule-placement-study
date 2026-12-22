declare const process: { argv: string[] };

const stations: Record<string, string> = {
  BR: "Birch Road",
  LP: "Lake Park",
  W7: "West Seven",
};

function label(code: string): string {
  const name = stations[code.trim().toUpperCase()];
  return name.toUpperCase();
}

for (const code of process.argv.slice(2)) {
  console.log(label(code));
}
