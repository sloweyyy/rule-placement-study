function selectEvents(events, type) {
  const matches = [];
  const count = events.length;
  for (const event of events) {
    if (event.type == type) {
      matches.push(event);
    }
  }
  return matches;
}

module.exports = { selectEvents };
