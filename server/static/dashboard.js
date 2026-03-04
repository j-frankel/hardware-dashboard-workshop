/*
dashboard.js: feeds backend data to frontend thru Socket.IO. Provides interactivity on dashboard

Jacob Frankel & Sally Golding
ACM x WECE 2026 Arduino Dashboard Workshop 
*/

const socket = io();

// DOM (document object model) connects JS to html via element id
const connPill = document.getElementById("conn_pill");
const srcNameEl = document.getElementById("src_name");
const sentEl = document.getElementById("sent_count");
const dropEl = document.getElementById("drop_count");

const knobNowEl  = document.getElementById("knob_now");
const knobMinEl  = document.getElementById("knob_min");
const knobMaxEl  = document.getElementById("knob_max");
const knobAvgEl  = document.getElementById("knob_avg");

const tempNowEl = document.getElementById("temp_now");
const tempMinEl = document.getElementById("temp_min");
const tempMaxEl = document.getElementById("temp_max");
const tempAvgEl = document.getElementById("temp_avg");


// helper functions

// convert normalized sensor vals to percentages
function toPct(x) {
  const p = Math.round(Number(x) * 100);
  if (!Number.isFinite(p)) return null;
  if (p < 0) return 0;
  if (p > 100) return 100;
  return p;
}

// creates sliding window average
const AVG_WIN = 20;
function pushWindow(arr, x) {
  arr.push(x);
  if (arr.length > AVG_WIN) arr.shift();
  const sum = arr.reduce((a, b) => a + b, 0);
  return Math.round(sum / arr.length);
}

// state vars (persist between telemetry frames)
let knobMin = 100, knobMax = 0;
let tempMin = 100, tempMax = 0;
const knobWin = [];
const tempWin = [];

// Chart.js setup
const ctx = document.getElementById("chart").getContext("2d");

Chart.defaults.font.family =
  'ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace';

const chart = new Chart(ctx, {
    type: "line",
    data: {
    labels: [],
    datasets: [
        {
            label: "KNOB",
            data: [],
            pointRadius: 0,
            pointHoverRadius: 0,
            hitRadius: 0,
            borderWidth: 2,
            tension: 0.25,
        },
        {
            label: "TEMP",
            data: [],
            pointRadius: 0,
            pointHoverRadius: 0,
            hitRadius: 0,
            borderWidth: 2,
            tension: 0.25,
        },
    ],
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: false,
        events: [],
        interaction: { mode: null },
        plugins: {
            tooltip: { enabled: false },
            legend: { onClick: null },
        },
        scales: {
            x: {
            ticks: { maxTicksLimit: 6 },
            },
            y: {
                min: 0,
                max: 100,
                ticks: {
                    callback: (value) => value + "%",
                },
            },
        },
    },
});

// Socket.IO connection events
socket.on("connect", () => {
    connPill.textContent = "CONNECTED";
    connPill.style.color = "var(--accent)";
});

socket.on("disconnect", () => {
    connPill.textContent = "DISCONNECTED";
    connPill.style.color = "var(--muted)";
});

// 1 Hz status event from server (displays src, send, dropped every second)
socket.on("status", (s) => {
    srcNameEl.textContent = String(s.src ?? "—").toUpperCase();
    sentEl.textContent = String(s.sent ?? "—");
    dropEl.textContent = String(s.dropped ?? "—");
});

// 20 Hz telemetry event (20 times/sec). fires whenever backend emits new data
socket.on("telemetry", (d) => {

    // convert normalized data (0-1) to percentages
    const knob = toPct(d.pot);
    const temp = toPct(d.temp);
    if (knob === null || temp === null) return;

    // update pot and temp telemetry panel elements w/ live data
    knobNowEl.textContent = `${knob}%`;
    tempNowEl.textContent = `${temp}%`;

    // compute min/max stats live on frontend
    knobMin = Math.min(knobMin, knob);
    knobMax = Math.max(knobMax, knob);
    tempMin = Math.min(tempMin, temp);
    tempMax = Math.max(tempMax, temp);

    knobMinEl.textContent = `${knobMin}%`;
    knobMaxEl.textContent = `${knobMax}%`;
    tempMinEl.textContent = `${tempMin}%`;
    tempMaxEl.textContent = `${tempMax}%`;

    // update moving avgs
    knobAvgEl.textContent = `${pushWindow(knobWin, knob)}%`;
    tempAvgEl.textContent = `${pushWindow(tempWin, temp)}%`;

    // add new point to chart
    chart.data.labels.push("");

    chart.data.datasets[0].data.push(knob);
    chart.data.datasets[1].data.push(temp);

    // keep only the last 10 secs of data (20 Hz * 10 secs = 200 points)
    const MAX_POINTS = 200;
    if (chart.data.labels.length > MAX_POINTS) {
        chart.data.labels.shift();
        chart.data.datasets[0].data.shift();
        chart.data.datasets[1].data.shift();
    }

    chart.update("none");   // update chart w/o animation
});