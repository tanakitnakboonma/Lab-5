(() => {
  "use strict";

  const form = document.getElementById("input-form");
  const result = document.getElementById("result");
  const caseInput = document.getElementById("case-input");
  const deviceSel = document.getElementById("device");
  const biasSel = document.getElementById("bias");
  const sweepSel = document.getElementById("sweep");

  const cases = JSON.parse(document.getElementById("cases-data").textContent);
  const supported = JSON.parse(document.getElementById("supported-data").textContent);
  const defaults = JSON.parse(document.getElementById("defaults-data").textContent);

  let timer = null;
  let activeCase = caseInput.value;
  // Sweep options returned by the server belong to one device/bias pair.
  // When the pair changes (new case, device or bias), the next request omits
  // `sweep` so the server picks that circuit's default parameter.
  let sweepContext = `${deviceSel.value}|${biasSel.value}`;
  let resetSweep = false;

  const esc = (value) =>
    String(value).replace(/[&<>"']/g, (ch) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[ch]));

  function setValue(name, value) {
    const field = form.elements[name];
    if (field) field.value = value;
  }

  function markActive(caseId) {
    document.querySelectorAll(".case-chip").forEach((chip) => {
      chip.classList.toggle("active", chip.dataset.case === caseId);
    });
  }

  function syncBiasOptions() {
    const allowed = supported[deviceSel.value] || [];
    Array.from(biasSel.options).forEach((option) => {
      const ok = allowed.includes(option.value);
      option.disabled = !ok;
      option.hidden = !ok;
    });
    if (!allowed.includes(biasSel.value) && allowed.length) {
      biasSel.value = allowed[0];
    }
  }

  function syncVisibility() {
    const device = deviceSel.value;
    const method = biasSel.value;

    document.querySelectorAll("[data-devices]").forEach((field) => {
      const allowed = field.dataset.devices.split(/\s+/);
      field.style.display = allowed.includes(device) ? "" : "none";
    });
    document.querySelectorAll("[data-biases]").forEach((field) => {
      const allowed = field.dataset.biases.split(/\s+/);
      field.style.display = allowed.includes(method) ? "" : "none";
    });

    if (method === "fixed" || method === "feedback") {
      setValue("rs", 0);
    }
    if (method === "self" && Number(form.elements.rs.value) <= 0) {
      setValue("rs", 1);
    }
    if (method === "divider") {
      if (Number(form.elements.r1.value) <= 0) setValue("r1", 400);
      if (Number(form.elements.r2.value) <= 0) setValue("r2", 100);
    }
  }

  function fillCase(caseId) {
    const item = cases.find((entry) => entry.id === caseId);
    if (!item) return;

    caseInput.value = item.id;
    activeCase = item.id;
    setValue("device", item.device);
    setValue("bias", item.bias);

    Object.entries(defaults).forEach(([key, value]) => setValue(key, value));
    Object.entries(item.values).forEach(([key, value]) => setValue(key, value));

    syncBiasOptions();
    syncVisibility();
    markActive(item.id);
    resetSweep = true;
    update();
  }

  function collectParams() {
    const params = new URLSearchParams();
    new FormData(form).forEach((value, key) => params.set(key, value));
    params.set("case", caseInput.value);
    const context = `${deviceSel.value}|${biasSel.value}`;
    if (resetSweep || context !== sweepContext) {
      params.delete("sweep");
    }
    return params;
  }

  function updateSweepOptions(data) {
    if (!data.sweep_options || !data.sweep_options.length) return;
    const selected = data.sweep_selected || sweepSel.value;
    sweepSel.innerHTML = data.sweep_options
      .map((option) => `<option value="${esc(option.key)}">${esc(option.label)}</option>`)
      .join("");
    sweepSel.value = selected;
  }

  async function update() {
    window.clearTimeout(timer);
    timer = window.setTimeout(async () => {
      const params = collectParams();
      try {
        const response = await fetch(`/api/solve?${params.toString()}`, {
          headers: { Accept: "application/json" },
        });
        const data = await response.json();
        if (data.ok) {
          result.innerHTML = data.html;
          updateSweepOptions(data);
          sweepContext = `${deviceSel.value}|${biasSel.value}`;
          resetSweep = false;
        } else {
          result.innerHTML = `
            <div class="error-box">
              <p class="kicker">MODEL LIMIT / INPUT CHECK</p>
              <h2>ผลนี้ยังไม่รับรองว่าเป็น Q-point</h2>
              <p class="error-text">${esc(data.error || "Unknown error")}</p>
              <p class="soft">แก้ค่า Input แล้วคำนวณใหม่ ระบบจะไม่แสดงค่าเดิมซ้ำเป็นผลใหม่ (ER-02)</p>
            </div>`;
        }
        try {
          window.history.replaceState(null, "", `?${params.toString()}`);
        } catch (error) {
          /* file:// or a locked history entry: the form still works */
        }
      } catch (error) {
        result.innerHTML = `
          <div class="error-box">
            <h2>เชื่อมต่อเซิร์ฟเวอร์ไม่ได้</h2>
            <p class="error-text">${esc(error.message)}</p>
            <p class="soft">ตรวจว่า Flask ยังรันอยู่ที่ http://127.0.0.1:5000</p>
          </div>`;
      }
    }, 220);
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    update();
  });

  form.addEventListener("input", (event) => {
    if (event.target === deviceSel) {
      syncBiasOptions();
    }
    if (event.target === deviceSel || event.target === biasSel) {
      syncVisibility();
    }
    if (event.target !== sweepSel) {
      markActive(null);
    }
    update();
  });

  document.querySelectorAll(".case-chip").forEach((chip) => {
    chip.addEventListener("click", () => fillCase(chip.dataset.case));
  });

  document.getElementById("reset-case").addEventListener("click", () => {
    fillCase(activeCase || caseInput.value);
  });

  document.querySelectorAll("[data-demo]").forEach((button) => {
    button.addEventListener("click", () => {
      if (button.dataset.demo === "cutoff") {
        fillCase("EE07");
        setValue("vg", 1);
      } else {
        fillCase("EE02");
        setValue("vdd", 6);
      }
      syncVisibility();
      markActive(null);
      update();
    });
  });

  syncBiasOptions();
  syncVisibility();
})();
