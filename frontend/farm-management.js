const FARM_API = "/api/farms";
let farms = [];
let selectedFarmId = null;

const $ = (id) => document.getElementById(id);
const messageBox = $("message");

function showMessage(message, type = "success") {
  messageBox.textContent = message;
  messageBox.className = `farm-message ${type}`;
  messageBox.hidden = false;
  window.scrollTo({ top: 0, behavior: "smooth" });
  if (type === "success") setTimeout(() => { messageBox.hidden = true; }, 4000);
}

async function request(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
  });
  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      detail = body.detail || detail;
    } catch (_) {}
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  if (response.status === 204) return null;
  return response.json();
}

function resetFarmForm() {
  $("farmForm").reset();
  $("farmId").value = "";
  $("farmState").value = "Maharashtra";
  $("farmFormTitle").textContent = "Register a farm";
  $("farmFormPanel").hidden = true;
}

function resetPlotForm() {
  $("plotForm").reset();
  $("plotFormPanel").hidden = true;
}

function openFarmForm(farm = null) {
  $("farmForm").reset();
  $("farmId").value = farm ? farm.id : "";
  $("farmName").value = farm?.name || "";
  $("farmVillage").value = farm?.village || "";
  $("farmTaluka").value = farm?.taluka || "";
  $("farmDistrict").value = farm?.district || "";
  $("farmState").value = farm?.state || "Maharashtra";
  $("farmNotes").value = farm?.notes || "";
  $("farmFormTitle").textContent = farm ? "Edit farm" : "Register a farm";
  $("farmFormPanel").hidden = false;
  $("farmFormPanel").scrollIntoView({ behavior: "smooth", block: "start" });
}

function renderFarmSelect() {
  const select = $("farmSelect");
  select.replaceChildren();
  if (!farms.length) {
    select.add(new Option("No farms registered", ""));
    selectedFarmId = null;
    $("farmCount").textContent = "0";
    $("plotCount").textContent = "0";
    $("areaCount").textContent = "0.00";
    $("farmDetails").hidden = true;
    $("openPlotForm").disabled = true;
    $("plotsBody").innerHTML = '<tr><td colspan="6" class="empty">Add a farm to start adding plots.</td></tr>';
    return;
  }
  farms.forEach((farm) => select.add(new Option(farm.name, String(farm.id))));
  if (!farms.some((farm) => String(farm.id) === String(selectedFarmId))) {
    selectedFarmId = String(farms[0].id);
  }
  select.value = String(selectedFarmId);
  $("farmCount").textContent = String(farms.length);
  renderSelectedFarm();
}

function renderSelectedFarm() {
  const farm = farms.find((item) => String(item.id) === String(selectedFarmId));
  if (!farm) return;
  $("farmDetails").hidden = false;
  $("selectedFarmName").textContent = farm.name;
  $("selectedFarmLocation").textContent =
    [farm.village, farm.taluka, farm.district, farm.state].filter(Boolean).join(", ") || "Location not provided";
  $("selectedFarmNotes").textContent = farm.notes || "";
  $("openPlotForm").disabled = false;
  const plots = farm.plots || [];
  $("plotCount").textContent = String(plots.length);
  const areaAcres = plots.reduce((sum, plot) => sum + (plot.area_unit === "acre" ? Number(plot.area) : 0), 0);
  $("areaCount").textContent = areaAcres.toFixed(2);
  renderPlots(plots);
}

function renderPlots(plots) {
  const tbody = $("plotsBody");
  tbody.replaceChildren();
  if (!plots.length) {
    tbody.innerHTML = '<tr><td colspan="6" class="empty">No plots yet. Use “Add Plot” to register the first one.</td></tr>';
    return;
  }
  plots.forEach((plot) => {
    const row = document.createElement("tr");
    const values = [
      plot.name + (plot.notes ? `\n${plot.notes}` : ""),
      `${Number(plot.area).toLocaleString(undefined, { maximumFractionDigits: 3 })} ${plot.area_unit}`,
      plot.soil_type || "—",
      (plot.irrigation_method || "—").replace("_", " "),
      plot.is_active ? "Active" : "Inactive",
    ];
    values.forEach((value, index) => {
      const cell = document.createElement("td");
      cell.textContent = value;
      if (index === 0 && plot.notes) cell.className = "farm-plot-name";
      row.appendChild(cell);
    });
    const actionCell = document.createElement("td");
    const edit = document.createElement("button");
    edit.className = "farm-link-button";
    edit.textContent = "Edit";
    edit.addEventListener("click", () => openPlotEdit(plot));
    const remove = document.createElement("button");
    remove.className = "farm-link-button danger";
    remove.textContent = "Delete";
    remove.addEventListener("click", () => deletePlot(plot));
    actionCell.append(edit, remove);
    row.appendChild(actionCell);
    tbody.appendChild(row);
  });
}

function openPlotEdit(plot) {
  // Edit uses the same form with a hidden plot ID.
  $("plotForm").reset();
  $("plotId")?.remove();
  const hidden = document.createElement("input");
  hidden.type = "hidden";
  hidden.id = "plotId";
  hidden.value = plot.id;
  $("plotForm").prepend(hidden);
  $("plotName").value = plot.name;
  $("plotArea").value = plot.area;
  $("plotAreaUnit").value = plot.area_unit;
  $("plotSoil").value = plot.soil_type || "";
  $("plotIrrigation").value = plot.irrigation_method || "";
  $("plotNotes").value = plot.notes || "";
  $("plotFormPanel").hidden = false;
  $("plotFormPanel").scrollIntoView({ behavior: "smooth", block: "start" });
}

async function loadFarms() {
  try {
    farms = await request(FARM_API);
    renderFarmSelect();
  } catch (error) {
    showMessage(`Could not load farms: ${error.message}`, "error");
  }
}

$("openFarmForm").addEventListener("click", () => openFarmForm());
$("cancelFarmForm").addEventListener("click", resetFarmForm);
$("farmSelect").addEventListener("change", (event) => {
  selectedFarmId = event.target.value || null;
  renderSelectedFarm();
});
$("editFarmBtn").addEventListener("click", () => {
  const farm = farms.find((item) => String(item.id) === String(selectedFarmId));
  if (farm) openFarmForm(farm);
});
$("deleteFarmBtn").addEventListener("click", async () => {
  const farm = farms.find((item) => String(item.id) === String(selectedFarmId));
  if (!farm || !confirm(`Delete "${farm.name}" and all its plots? This cannot be undone.`)) return;
  try {
    await request(`${FARM_API}/${farm.id}`, { method: "DELETE" });
    selectedFarmId = null;
    await loadFarms();
    showMessage("Farm and its plots deleted.");
  } catch (error) { showMessage(error.message, "error"); }
});
$("openPlotForm").addEventListener("click", () => {
  $("plotForm").reset();
  $("plotId")?.remove();
  $("plotFormPanel").hidden = false;
});
$("cancelPlotForm").addEventListener("click", resetPlotForm);

$("farmForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const id = $("farmId").value;
  const payload = {
    name: $("farmName").value.trim(),
    village: $("farmVillage").value.trim() || null,
    taluka: $("farmTaluka").value.trim() || null,
    district: $("farmDistrict").value.trim() || null,
    state: $("farmState").value.trim(),
    notes: $("farmNotes").value.trim() || null,
  };
  try {
    const saved = await request(id ? `${FARM_API}/${id}` : FARM_API, {
      method: id ? "PATCH" : "POST", body: JSON.stringify(payload),
    });
    selectedFarmId = String(saved.id);
    resetFarmForm();
    await loadFarms();
    showMessage(id ? "Farm updated successfully." : "Farm created successfully.");
  } catch (error) { showMessage(error.message, "error"); }
});

$("plotForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!selectedFarmId) return showMessage("Create or select a farm first.", "error");
  const plotId = $("plotId")?.value;
  const payload = {
    name: $("plotName").value.trim(),
    area: Number($("plotArea").value),
    area_unit: $("plotAreaUnit").value,
    soil_type: $("plotSoil").value || null,
    irrigation_method: $("plotIrrigation").value || null,
    notes: $("plotNotes").value.trim() || null,
  };
  try {
    await request(plotId ? `${FARM_API}/plots/${plotId}` : `${FARM_API}/${selectedFarmId}/plots`, {
      method: plotId ? "PATCH" : "POST", body: JSON.stringify(payload),
    });
    resetPlotForm();
    await loadFarms();
    showMessage(plotId ? "Plot updated successfully." : "Plot added successfully.");
  } catch (error) { showMessage(error.message, "error"); }
});

async function deletePlot(plot) {
  if (!confirm(`Delete plot "${plot.name}"? This cannot be undone.`)) return;
  try {
    await request(`${FARM_API}/plots/${plot.id}`, { method: "DELETE" });
    await loadFarms();
    showMessage("Plot deleted.");
  } catch (error) { showMessage(error.message, "error"); }
}

loadFarms();
