// Runs the cards' own code outside a browser, with a Home Assistant whose
// statistics are known, and prints the costs they show. Called by
// tests/test_card_costs.py with the path of the cards' file.
const fs = require("fs");

const cards = {};
globalThis.HTMLElement = class {
  attachShadow() {
    this.shadowRoot = { addEventListener() {}, querySelector: () => ({}), innerHTML: "" };
    return this.shadowRoot;
  }
};
globalThis.customElements = { get: (tag) => cards[tag], define: (tag, cls) => (cards[tag] = cls) };
globalThis.window = globalThis;
console.info = () => {};

// Friday 20 November 2026, 15:00 local time
const NOW = new Date(2026, 10, 20, 15).getTime();
const RealDate = Date;
globalThis.Date = class extends RealDate {
  constructor(...args) {
    super(...(args.length ? args : [NOW]));
  }
  static now() {
    return NOW;
  }
};
const today = new Date(2026, 10, 20).getTime();

// eslint-disable-next-line no-new-func
new Function(fs.readFileSync(process.argv[2], "utf8"))();

// The house: 1 kWh peak and 9 off-peak each day before today, only peak today.
// The heat pump: 10 kWh a day, 4 so far today.
const DAILY = { "sensor.grid_hp": [1, 5], "sensor.grid_hc": [9, 0], "sensor.pac_energy": [10, 4] };
const state = (value, unit) => ({ state: String(value), attributes: unit ? { unit_of_measurement: unit } : {} });
const hass = {
  config: { currency: "EUR" },
  locale: { language: "en" },
  states: {
    "sensor.price_hp": state(0.3),
    "sensor.price_hc": state(0.1),
    "sensor.my_cost_today": state(1.23, "€"),
    "sensor.my_cost_month": state(45.6),
    "sensor.lost": state("unavailable"),
  },
  async callWS(msg) {
    if (msg.type === "energy/get_prefs") {
      const flow = (tariff) => ({ stat_energy_from: `sensor.grid_${tariff}`, entity_energy_price: `sensor.price_${tariff}` });
      return { energy_sources: [{ type: "grid", flow_from: [flow("hp"), flow("hc")] }] };
    }
    if (msg.type !== "recorder/statistics_during_period") return {};
    const out = {};
    for (const id of msg.statistic_ids) {
      if (!DAILY[id]) continue;
      out[id] = [];
      for (const d = new Date(Date.parse(msg.start_time)); d.getTime() < Date.parse(msg.end_time); d.setDate(d.getDate() + 1)) {
        out[id].push({ start: d.getTime(), change: DAILY[id][d.getTime() === today ? 1 : 0] });
      }
    }
    return out;
  },
};

async function heatPump(config) {
  const card = new cards["csnet-heat-pump-card"]();
  card._config = config;
  card._roles = { unit: { meter_energy: "sensor.pac_energy" }, circuits: [] };
  card._hass = hass;
  card._data = await card.fetchData(hass);
  const html = card.content(hass);
  const stat = (label) => {
    const m = html.match(new RegExp(`data-entity="([^"]*)"><div class="label">${label}</div><div class="value"[^>]*>([^<]*)<span class="unit">([^<]*)<`));
    return m ? { entity: m[1], value: m[2], unit: m[3] } : null;
  };
  return { today: stat("Cost today"), month: stat("Cost this month"), price: (html.match(/price ([\d.]+)/) || [])[1] || null };
}

async function kpiPrices(config) {
  const card = new cards["csnet-energy-kpi-card"]();
  card._config = { period: "week", ...config };
  card._roles = { unit: { meter_energy: "sensor.pac_energy" }, circuits: [] };
  card._hass = hass;
  const { byDay } = await card.fetchData(hass);
  return { before: byDay["2026-11-18"]?.price ?? null, today: byDay["2026-11-20"]?.price ?? null };
}

(async () => {
  const signature = new cards["csnet-energy-signature-card"]();
  signature._config = {};
  signature._roles = { unit: { meter_energy: "sensor.pac_energy", outdoor: "sensor.outdoor" }, circuits: [] };
  signature._hass = hass;
  signature._data = await signature.fetchData(hass);
  console.log(
    JSON.stringify({
      tariffs: await heatPump({}),
      own_price: await heatPump({ price: 0.2 }),
      own_costs: await heatPump({ cost_today_entity: "sensor.my_cost_today", cost_month_entity: "sensor.my_cost_month" }),
      own_month_only: await heatPump({ cost_month_entity: "sensor.my_cost_month" }),
      lost_cost: await heatPump({ cost_today_entity: "sensor.lost" }),
      kpi: await kpiPrices({}),
      kpi_legacy: await kpiPrices({ legacy_price: 0.25 }),
      signature_price: signature.price(hass),
    }),
  );
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
