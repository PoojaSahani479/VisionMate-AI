const detections = [
  {
    alert: "Warning, chair very close in front of you",
    objects: [
      ["chair", "center", "very close", "82%"],
      ["person", "center", "near", "91%"],
      ["bottle", "left", "far", "76%"],
    ],
  },
  {
    alert: "person in front of you",
    objects: [
      ["person", "center", "near", "88%"],
      ["bag", "right", "far", "71%"],
      ["cup", "left", "far", "66%"],
    ],
  },
  {
    alert: "car on your right",
    objects: [
      ["car", "right", "near", "84%"],
      ["person", "left", "far", "79%"],
      ["dog", "center", "far", "64%"],
    ],
  },
];

const alertText = document.querySelector("#alertText");
const objectList = document.querySelector("#objectList");
const objectCount = document.querySelector("#objectCount");
const voiceState = document.querySelector("#voiceState");
const modeState = document.querySelector("#modeState");
const commandState = document.querySelector("#commandState");
const pauseButton = document.querySelector("#pauseButton");
const pauseIcon = document.querySelector("#pauseIcon");
const voiceButton = document.querySelector("#voiceButton");
const voiceIcon = document.querySelector("#voiceIcon");
const commandButton = document.querySelector("#commandButton");
const commandIcon = document.querySelector("#commandIcon");
const cameraButton = document.querySelector("#cameraButton");
const cameraVideo = document.querySelector("#cameraVideo");
const cameraFrame = document.querySelector(".camera-frame");
const cameraStatus = document.querySelector("#cameraStatus");
const confidenceSlider = document.querySelector("#confidenceSlider");
const confidenceLabel = document.querySelector("#confidenceLabel");
const voiceLabel = document.querySelector("#voiceLabel");

let activeIndex = 0;
let paused = false;
let voiceEnabled = true;
let cameraStream = null;
let commandRecognition = null;
let commandsEnabled = false;

function speak(text, force = false) {
  if (!voiceEnabled && !force) {
    return;
  }

  if (!("speechSynthesis" in window)) {
    return;
  }

  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.rate = 0.86;
  utterance.pitch = 1;
  utterance.volume = 1;
  window.speechSynthesis.speak(utterance);
}

async function connectCamera() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    cameraStatus.textContent = "Camera unsupported";
    speak("Camera is not supported in this browser.", true);
    return;
  }

  try {
    cameraStream = await navigator.mediaDevices.getUserMedia({
      video: {
        width: { ideal: 1280 },
        height: { ideal: 720 },
        facingMode: "environment",
      },
      audio: false,
    });

    cameraVideo.srcObject = cameraStream;
    cameraFrame.classList.add("camera-on");
    cameraButton.textContent = "Camera Connected";
    cameraStatus.textContent = "Camera on";
    modeState.textContent = paused ? "Paused" : "Live";
    speak("Camera connected. VisionMate is ready.", true);
  } catch (error) {
    cameraStatus.textContent = "Permission denied";
    cameraButton.textContent = "Retry Camera";
    speak("Camera permission was denied.", true);
  }
}

function setupVoiceCommands() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

  if (!SpeechRecognition) {
    commandState.textContent = "Unsupported";
    speak("Voice commands are not supported in this browser.", true);
    return;
  }

  commandRecognition = new SpeechRecognition();
  commandRecognition.continuous = true;
  commandRecognition.interimResults = false;
  commandRecognition.lang = "en-US";

  commandRecognition.onresult = (event) => {
    const latest = event.results[event.results.length - 1][0].transcript.toLowerCase().trim();
    handleVoiceCommand(latest);
  };

  commandRecognition.onend = () => {
    if (commandsEnabled) {
      commandRecognition.start();
    }
  };
}

function handleVoiceCommand(command) {
  if (command.includes("pause")) {
    paused = true;
    speak("Detection paused.", true);
  } else if (command.includes("resume") || command.includes("start")) {
    paused = false;
    speak("Detection resumed.", true);
  } else if (command.includes("voice off") || command.includes("mute")) {
    voiceEnabled = false;
  } else if (command.includes("voice on") || command.includes("unmute")) {
    voiceEnabled = true;
    speak("Voice guidance enabled.", true);
  } else if (command.includes("camera")) {
    connectCamera();
  } else if (command.includes("status")) {
    speak(alertText.textContent, true);
  }

  renderDetectionState();
}

function renderDetectionState() {
  const state = detections[activeIndex];
  alertText.textContent = state.alert;
  objectCount.textContent = state.objects.length;
  modeState.textContent = cameraStream ? (paused ? "Paused" : "Live") : "Idle";
  voiceState.textContent = voiceEnabled ? "On" : "Off";
  commandState.textContent = commandsEnabled ? "On" : "Off";
  pauseIcon.textContent = paused ? "PLAY" : "II";
  voiceIcon.textContent = voiceEnabled ? "VOL" : "MUTE";
  commandIcon.textContent = commandsEnabled ? "MIC*" : "MIC";
  voiceLabel.textContent = voiceEnabled ? "Voice active" : "Voice muted";

  objectList.innerHTML = "";
  state.objects.forEach(([name, direction, distance, confidence]) => {
    const item = document.createElement("li");
    item.innerHTML = `
      <strong>${name}</strong>
      <span>${confidence}</span>
      <span>${direction} / ${distance}</span>
      <span>tracked</span>
    `;
    objectList.appendChild(item);
  });
}

pauseButton.addEventListener("click", () => {
  paused = !paused;
  speak(paused ? "Detection paused." : "Detection resumed.", true);
  renderDetectionState();
});

voiceButton.addEventListener("click", () => {
  voiceEnabled = !voiceEnabled;
  if (voiceEnabled) {
    speak("Voice guidance enabled.", true);
  }
  renderDetectionState();
});

commandButton.addEventListener("click", () => {
  if (!commandRecognition) {
    setupVoiceCommands();
  }

  if (!commandRecognition) {
    return;
  }

  commandsEnabled = !commandsEnabled;
  if (commandsEnabled) {
    commandRecognition.start();
    speak("Voice commands enabled.", true);
  } else {
    commandRecognition.stop();
    speak("Voice commands disabled.", true);
  }

  renderDetectionState();
});

cameraButton.addEventListener("click", connectCamera);

confidenceSlider.addEventListener("input", () => {
  const value = Number(confidenceSlider.value) / 100;
  confidenceLabel.textContent = `Confidence ${value.toFixed(2)}`;
});

setInterval(() => {
  if (paused || !cameraStream) {
    return;
  }

  activeIndex = (activeIndex + 1) % detections.length;
  speak(detections[activeIndex].alert);
  renderDetectionState();
}, 3000);

renderDetectionState();
