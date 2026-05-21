function renderChart(canvasId, labelField, valueField, chartType) {
  const canvas = document.getElementById(canvasId);
  if (!canvas || !window.Chart) return;
  const rows = JSON.parse(canvas.dataset.chart || "[]");
  new Chart(canvas, {
    type: chartType,
    data: {
      labels: rows.map((row) => String(row[labelField]).replace("_", " ")),
      datasets: [{
        data: rows.map((row) => row[valueField]),
        backgroundColor: ["#1d4ed8", "#15803d", "#b45309", "#6d28d9", "#b91c1c", "#0891b2"],
      }],
    },
    options: { responsive: true, plugins: { legend: { position: "bottom" } } },
  });
}

document.addEventListener("DOMContentLoaded", () => {
  renderChart("statusChart", "status", "total", "doughnut");
  renderChart("categoryChart", "name", "total", "bar");
});
