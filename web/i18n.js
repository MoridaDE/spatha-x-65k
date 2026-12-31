const I18N = {
  catalog: null,
  choice: "system",
  lang: "de",
};

function t(key, vars = {}) {
  const table = (I18N.catalog && I18N.catalog.strings) || {};
  const text = (table[I18N.lang] && table[I18N.lang][key])
    || (table.en && table.en[key])
    || (table.de && table.de[key])
    || key;
  return String(text).replace(/\{(\w+)\}/g, (_, name) => (vars[name] == null ? "" : String(vars[name])));
}

function applyStaticI18n() {
  document.documentElement.lang = I18N.lang;
  document.documentElement.dir = (I18N.lang === "ar" || I18N.lang === "he") ? "rtl" : "ltr";
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-title]").forEach((el) => {
    el.title = t(el.dataset.i18nTitle);
  });
  document.querySelectorAll("[data-i18n-aria]").forEach((el) => {
    el.setAttribute("aria-label", t(el.dataset.i18nAria));
  });
  document.querySelectorAll("[data-i18n-alt]").forEach((el) => {
    el.alt = t(el.dataset.i18nAlt);
  });
  const select = document.getElementById("language");
  if (select && I18N.catalog) {
    const current = I18N.choice;
    select.innerHTML = "";
    const system = document.createElement("option");
    system.value = "system";
    system.textContent = t("language_system");
    select.appendChild(system);
    for (const item of I18N.catalog.languages || []) {
      const opt = document.createElement("option");
      opt.value = item.id;
      opt.textContent = item.name;
      select.appendChild(opt);
    }
    select.value = current;
  }
}

async function loadLanguage() {
  const [catalog, status] = await Promise.all([
    fetch("/locales.json").then((res) => res.json()),
    fetch("/api/language").then((res) => res.json()),
  ]);
  I18N.catalog = catalog;
  I18N.choice = status.choice || "system";
  I18N.lang = status.resolved || "en";
  applyStaticI18n();
}

async function setLanguage(choice) {
  const res = await fetch("/api/language", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ choice }),
  });
  const status = await res.json();
  I18N.choice = status.choice || "system";
  I18N.lang = status.resolved || "en";
  applyStaticI18n();
  if (typeof render === "function" && state) render();
  if (typeof showPage === "function") showPage(page);
}

async function syncLanguage() {
  try {
    const status = await fetch("/api/language").then((res) => res.json());
    if (status.choice !== I18N.choice || status.resolved !== I18N.lang) {
      I18N.choice = status.choice || "system";
      I18N.lang = status.resolved || "en";
      applyStaticI18n();
      if (typeof render === "function" && state) render();
      if (typeof showPage === "function") showPage(page);
    }
  } catch (_err) {
    /* keep the current language if the local server is briefly unavailable */
  }
}
