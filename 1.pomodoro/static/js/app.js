let timerStartTime = null;
let timerDuration = 25 * 60;
let remainingSeconds = timerDuration;
let currentMode = "work";
let isRunning = false;
let timerHandle = null;
let completedCount = 0;
let focusSeconds = 0;

const timerText = document.getElementById("timerText");
const modeLabel = document.getElementById("modeLabel");
const progressRing = document.getElementById("progressRing");
const completedCountEl = document.getElementById("completedCount");
const focusTimeEl = document.getElementById("focusTime");
const startBtn = document.getElementById("startBtn");
const pauseBtn = document.getElementById("pauseBtn");
const resetBtn = document.getElementById("resetBtn");

function modeToLabel(mode) {
  return mode === "work" ? "作業中" : "休憩中";
}

function updateProgress() {
  const ratio = timerDuration === 0 ? 0 : remainingSeconds / timerDuration;
  const degrees = Math.floor(360 * ratio);
  progressRing.style.background = `conic-gradient(var(--accent) ${degrees}deg, var(--ring-track) ${degrees}deg 360deg)`;
}

function updateSummary() {
  completedCountEl.textContent = String(completedCount);
  const totalMinutes = Math.floor(focusSeconds / 60);
  const hours = Math.floor(totalMinutes / 60);
  const minutes = totalMinutes % 60;
  focusTimeEl.textContent = `${hours}時間${minutes}分`;
}

function render() {
  timerText.textContent = formatTime(remainingSeconds);
  modeLabel.textContent = modeToLabel(currentMode);
  updateProgress();
}

function stopTicking() {
  if (timerHandle) {
    clearInterval(timerHandle);
    timerHandle = null;
  }
}

function startTicking() {
  stopTicking();
  timerHandle = setInterval(() => {
    const now = Date.now();
    remainingSeconds = calculateRemainingSeconds(timerStartTime, now, timerDuration);
    render();

    if (remainingSeconds === 0) {
      stopTicking();
      isRunning = false;
      if (currentMode === "work") {
        completedCount += 1;
        focusSeconds += timerDuration;
        updateSummary();
      }
      currentMode = getNextMode(currentMode);
      timerDuration = currentMode === "work" ? 25 * 60 : 5 * 60;
      remainingSeconds = timerDuration;
      render();
    }
  }, 200);
}

async function postJson(url) {
  const response = await fetch(url, { method: "POST" });
  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }
  return response.json();
}

startBtn.addEventListener("click", async () => {
  if (isRunning) {
    return;
  }
  const data = await postJson("/api/start");
  currentMode = data.mode;
  timerDuration = data.remaining_seconds;
  remainingSeconds = data.remaining_seconds;
  timerStartTime = Date.now();
  isRunning = true;
  render();
  startTicking();
});

pauseBtn.addEventListener("click", async () => {
  if (!isRunning) {
    return;
  }
  await postJson("/api/pause");
  remainingSeconds = calculateRemainingSeconds(timerStartTime, Date.now(), timerDuration);
  isRunning = false;
  stopTicking();
  render();
});

resetBtn.addEventListener("click", async () => {
  const data = await postJson("/api/reset");
  currentMode = data.mode;
  timerDuration = data.remaining_seconds;
  remainingSeconds = data.remaining_seconds;
  isRunning = false;
  stopTicking();
  render();
});

render();
updateSummary();
