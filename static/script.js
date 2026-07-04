const startBtn = document.getElementById("startBtn");
const userInput = document.getElementById("userInput");
const loading = document.getElementById("loading");
const errorBox = document.getElementById("errorBox");
const results = document.getElementById("results");

startBtn.addEventListener("click", async () => {
  const text = userInput.value.trim();
  if (!text) {
    alert("Please type what you need first.");
    return;
  }

  // Reset UI state
  errorBox.classList.add("hidden");
  results.classList.add("hidden");
  loading.classList.remove("hidden");
  startBtn.disabled = true;

  try {
    // Get the user's current location from the browser
    const origin = await getUserLocation();

    const response = await fetch("/api/smart-plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, origin }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Something went wrong");
    }

    renderResults(data);
  } catch (err) {
    errorBox.textContent = err.message;
    errorBox.classList.remove("hidden");
  } finally {
    loading.classList.add("hidden");
    startBtn.disabled = false;
  }
});

function getUserLocation() {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      // Fallback: default to Colombo if browser doesn't support geolocation
      resolve({ lat: 6.9271, lng: 79.8612 });
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => resolve({ lat: pos.coords.latitude, lng: pos.coords.longitude }),
      () => resolve({ lat: 6.9271, lng: 79.8612 }) // fallback if user denies permission
    );
  });
}

function renderResults(data) {
  document.getElementById("destinationTitle").textContent =
    `Route to ${data.destination_resolved}`;

  const km = (data.total_distance_m / 1000).toFixed(1);
  const mins = Math.round(data.total_duration_s / 60);
  document.getElementById("tripStats").textContent =
    `${km} km · ~${mins} minutes`;

  // Weather
  const weatherBox = document.getElementById("weatherBox");
  if (data.weather) {
    document.getElementById("weatherText").textContent =
      `${data.weather.temperature_c}°C, feels like ${data.weather.feels_like_c}°C — ${data.weather.description} (humidity ${data.weather.humidity}%)`;
    weatherBox.classList.remove("hidden");
  } else {
    weatherBox.classList.add("hidden");
  }

  // Stops
  const stopsList = document.getElementById("stopsList");
  stopsList.innerHTML = "";
  data.stops.forEach((stop) => {
    const div = document.createElement("div");
    div.className = "stop-card";
    div.innerHTML = `
      <div>
        <div class="stop-category">${stop.category}</div>
        <div>${stop.name}</div>
      </div>
      <div class="stop-rating">⭐ ${stop.rating || "N/A"}</div>
    `;
    stopsList.appendChild(div);
  });

  // Steps
  const stepsList = document.getElementById("stepsList");
  stepsList.innerHTML = "";
  data.steps.forEach((step) => {
    const li = document.createElement("li");
    li.textContent = step;
    stepsList.appendChild(li);
  });

  results.classList.remove("hidden");
}