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

// Off-peak from 0:00 to 6:00. Each hour the home buys 1 kWh, except at 12:00
// and 13:00 (solar). The heat pump: 2 kWh an hour off-peak, 0.5 at peak.
const DAILY = (hour) => ({
  "sensor.grid_hc": hour < 6 ? 1 : 0,
  "sensor.grid_hp": hour >= 6 && hour !== 12 && hour !== 13 ? 1 : 0,
  "sensor.pac_energy": hour < 6 ? 2 : 0.5,
  "sensor.heat": 2,
  "sensor.heat_dhw": 0.5,
  "sensor.no_heat": 0,
});
// The grid counters' statistics start here (0: they always were there)
let gridSince = 0;
// The heat sensor's statistics start here (0: they always were there)
let heatSince = 0;
const STEP = { "5minute": 300000, hour: 3600000 };
const state = (value, unit) => ({ state: String(value), attributes: unit ? { unit_of_measurement: unit } : {} });
const hass = {
  config: { currency: "EUR" },
  locale: { language: "en" },
  states: {
    "sensor.price_hp": state(0.3),
    "sensor.price_hc": state(0.1),
    "sensor.price_now": state(0.3),
    "sensor.my_cost_today": state(1.23, "€"),
    "sensor.my_cost_month": state(45.6),
    "sensor.estimate": state(10, "kWh"),
    "sensor.tariff": state("HEURE <PLEINE>"),
    "sensor.lost": state("unavailable"),
  },
  async callWS(msg) {
    if (msg.type === "energy/get_prefs") {
      const flow = (tariff) => ({ stat_energy_from: `sensor.grid_${tariff}`, entity_energy_price: `sensor.price_${tariff}` });
      return { energy_sources: [{ type: "grid", flow_from: [flow("hp"), flow("hc")] }] };
    }
    if (msg.type !== "recorder/statistics_during_period") return {};
    const out = {};
    const add = (id, start, values) => (out[id] ||= []).push({ start, ...values });
    const [from, to] = [Date.parse(msg.start_time), Math.min(Date.parse(msg.end_time), NOW)];
    const step = STEP[msg.period];
    if (step) {
      for (let at = from; at < to; at += step) {
        const hour = new Date(at).getHours();
        for (const id of msg.statistic_ids) {
          if (id.startsWith("sensor.grid_") && at < gridSince) continue;
          if (id === "sensor.heat" && at < heatSince) continue;
          if (id in DAILY(0)) add(id, at, { change: (DAILY(hour)[id] * step) / 3600000 });
          if (id === "sensor.cop") add(id, at, { mean: 3 });
          // a price that follows the tariff, with its history
          if (id === "sensor.price_now") add(id, at, { mean: hour < 6 ? 0.1 : 0.3 });
        }
      }
      return out;
    }
    for (const d = new Date(from); d.getTime() < to; d.setDate(d.getDate() + 1)) {
      const hours = d.getTime() === today ? 15 : 24;
      for (const id of msg.statistic_ids) {
        if (id === "sensor.heat" && d.getTime() < heatSince) continue;
        if (!(id in DAILY(0))) continue;
        const change = [...Array(hours).keys()].reduce((sum, h) => sum + DAILY(h)[id], 0);
        const start = msg.period === "month" ? new Date(d.getFullYear(), d.getMonth(), 1).getTime() : d.getTime();
        const last = out[id]?.at(-1);
        if (last?.start === start) last.change += change;
        else add(id, start, { change });
      }
    }
    return out;
  },
};

async function heatPump(config, unit = { meter_energy: "sensor.pac_energy" }) {
  const card = new cards["csnet-heat-pump-card"]();
  card._config = config;
  card._roles = { unit, circuits: [] };
  card._hass = hass;
  card._data = await card.fetchData(hass);
  const html = card.content(hass);
  const stat = (label) => {
    const m = html.match(new RegExp(`data-entity="([^"]*)"><div class="label">${label}</div><div class="value"[^>]*>([^<]*)<span class="unit">([^<]*)<`));
    return m ? { entity: m[1], value: m[2], unit: m[3] } : null;
  };
  return { today: stat("Cost today"), month: stat("Cost this month"), price: (html.match(/price ([\d.]+)/) || [])[1] || null, tariff: (html.match(/<div class="tariff"[^]*?<\/div>/) || [])[0] || null };
}

async function loadedPrice(config) {
  const card = new cards["csnet-heat-pump-card"]();
  card._config = config;
  card._roles = { unit: { meter_energy: "sensor.pac_energy" }, circuits: [] };
  card._hass = hass;
  const { price, monthPrice } = await card.fetchData(hass);
  return [price, monthPrice];
}

/** How the KPI card shares out 18 November's 21 kWh: 48 kWh of heat at a COP of 3 are 16 kWh, the rest is standby. */
async function kpiSplit(unit, others, period = "week") {
  const card = new cards["csnet-energy-kpi-card"]();
  card._config = { period };
  card._roles = { unit: { meter_energy: "sensor.pac_energy", ...unit }, circuits: [], ...others };
  card._hass = hass;
  const { byDay } = await card.fetchData(hass);
  const day = byDay[period === "year" ? "2026-11" : "2026-11-18"];
  return Object.fromEntries(["elec_heat", "elec_dhw", "elec_stby", "elec_unknown", "heat_heat", "heat_dhw"].map((k) => [k, day[k]]));
}

/** The COP the KPI card shows for a period, when the heat is only recorded since `since`. */
async function kpiCop(period, since) {
  heatSince = since;
  const card = new cards["csnet-energy-kpi-card"]();
  card._config = { period };
  card._roles = { unit: { meter_energy: "sensor.pac_energy", server_heat_today: "sensor.heat" }, circuits: [{ circuit: 1 }] };
  card._hass = hass;
  card._data = await card.fetchData(hass);
  const { totals, items } = card._buildSeries(hass, card._range(hass));
  heatSince = 0;
  const { curE, curH, curCop, freeH, copDays, copPartial } = totals;
  return { curE, curH, curCop, freeH, copDays, copPartial, cops: items.map((x) => x.cur.cop) };
}

async function kpiPrices(config) {
  const card = new cards["csnet-energy-kpi-card"]();
  card._config = { period: "week", ...config };
  card._roles = { unit: { meter_energy: "sensor.pac_energy" }, circuits: [] };
  card._hass = hass;
  const { byDay, todayPrice } = await card.fetchData(hass);
  card._data = { byDay, todayPrice };
  return { before: byDay["2026-11-18"]?.price ?? null, today: card._livePrice(hass) };
}

/** Run with changes to the prices or to the grid counters' first hour, then put them back. */
async function given({ states = {}, since = 0 }, run) {
  const before = { ...hass.states };
  Object.assign(hass.states, states);
  gridSince = since;
  try {
    return await run();
  } finally {
    hass.states = before;
    gridSince = 0;
  }
}

/** The KPI card's 18 November, before and after a change of the states, with the same card. */
async function kpiAfter(first, then) {
  const card = new cards["csnet-energy-kpi-card"]();
  card._config = { period: "week" };
  card._roles = { unit: { meter_energy: "sensor.pac_energy" }, circuits: [] };
  card._hass = hass;
  const read = async () => (await card.fetchData(hass)).byDay["2026-11-18"]?.price ?? null;
  return [await given({ states: first }, read), await given({ states: then }, read)];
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
      no_meter: await heatPump({}, { energy_today: "sensor.estimate", server_electricity_month: "sensor.estimate" }),
      price_entity: await heatPump({ price_entity: "sensor.price_now" }),
      own_price: await heatPump({ price: 0.2 }),
      own_costs: await heatPump({ cost_today_entity: "sensor.my_cost_today", cost_month_entity: "sensor.my_cost_month" }),
      own_month_only: await heatPump({ cost_month_entity: "sensor.my_cost_month" }),
      lost_cost: await heatPump({ cost_today_entity: "sensor.lost" }),
      tariff: (await heatPump({ tariff_entity: "sensor.tariff" })).tariff,
      lost_tariff: (await heatPump({ tariff_entity: "sensor.lost" })).tariff,
      kpi: await kpiPrices({}),
      kpi_price_entity: await kpiPrices({ price_entity: "sensor.price_now" }),
      kpi_legacy: await kpiPrices({ legacy_price: 0.25 }),
      late_counters: await given({ since: new Date(2026, 10, 18, 10).getTime() }, () => heatPump({})),
      lost_price: await given({ states: { "sensor.price_hp": state("unavailable") } }, () => heatPump({})),
      kpi_price_back: await kpiAfter({ "sensor.price_hp": state("unavailable") }, {}),
      kpi_price_corrected: await kpiAfter({}, { "sensor.price_hp": state(0.5) }),
      price_without_history: await loadedPrice({ price_entity: "sensor.price_hp" }),
      cop_year: await kpiCop("year", new Date(2026, 10, 16).getTime()),
      cop_week: await kpiCop("week", new Date(2026, 10, 18).getTime()),
      cop_week_full: await kpiCop("week", 0),
      split_heating: await kpiSplit({ server_heat_today: "sensor.heat", daily_cop_hvac: "sensor.cop" }, { circuits: [{ circuit: 1 }] }),
      split_heating_year: await kpiSplit({ server_heat_today: "sensor.heat", daily_cop_hvac: "sensor.cop" }, { circuits: [{ circuit: 1 }] }, "year"),
      split_hot_water: await kpiSplit({ server_heat_today: "sensor.heat", daily_cop_dhw: "sensor.cop" }, { dhw: "water_heater.tank" }),
      split_no_heat_yet: await kpiSplit({ server_heat_today: "sensor.new_heat", daily_cop_hvac: "sensor.cop" }, { circuits: [{ circuit: 1 }] }),
      split_idle: await kpiSplit({ server_heat_today: "sensor.no_heat", daily_cop_hvac: "sensor.cop" }, { circuits: [{ circuit: 1 }] }),
      split_by_use: await kpiSplit(
        { server_heat_today: "sensor.heat", server_heat_today_dhw: "sensor.heat_dhw", daily_cop_hvac: "sensor.cop", daily_cop_dhw: "sensor.cop" },
        { circuits: [{ circuit: 1 }] },
      ),
      signature_price: signature.price(hass),
    }),
  );
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
