function formatStatus(label, count) {
  const separator = ": ";
  var line = `${label}: ${count}`;
  return line;
}

module.exports = { formatStatus };
