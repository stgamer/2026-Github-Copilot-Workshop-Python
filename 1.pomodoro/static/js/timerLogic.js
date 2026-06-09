function calculateRemainingSeconds(startTimeMs, currentTimeMs, initialDuration) {
  const elapsed = Math.floor((currentTimeMs - startTimeMs) / 1000);
  return Math.max(0, initialDuration - elapsed);
}

function formatTime(seconds) {
  const safe = Math.max(0, Number(seconds) || 0);
  const minutes = Math.floor(safe / 60);
  const remain = safe % 60;
  return `${String(minutes).padStart(2, "0")}:${String(remain).padStart(2, "0")}`;
}

function getNextMode(currentMode) {
  return currentMode === "work" ? "short_break" : "work";
}
