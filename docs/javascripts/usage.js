/* Installation figures: the strip of the landing page and the Installations page (docs/usage.md).
   The usage-stats workflow writes them every day on the usage-data branch. The copy in assets/usage.json, as old as
   the last edit of that file, stands in when the branch cannot be read. */
(function () {
  var LIVE = "https://raw.githubusercontent.com/mmornati/home-assistant-csnet-home/usage-data/usage.json";
  var BUNDLED = new URL("../assets/usage.json", document.currentScript.src).href;
  var MAX_VERSION_ROWS = 10;
  var DAY = 86400000;
  var SVG = "http://www.w3.org/2000/svg";

  var targets = document.querySelectorAll("[data-usage]");
  if (!targets.length) return;

  function load(url) {
    return fetch(url).then(function (r) {
      if (!r.ok) throw new Error(url + ": " + r.status);
      return r.json();
    }).then(function (d) {
      if (!d.total || !d.versions || !Object.keys(d.versions).length || !d.history || !d.history.length) throw new Error(url + ": no figures");
      return d;
    });
  }

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function svg(tag, attrs, parent) {
    var node = document.createElementNS(SVG, tag);
    Object.keys(attrs).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    if (parent) parent.appendChild(node);
    return node;
  }
  function time(date) { return Date.parse(date + "T00:00:00Z"); }
  function format(t, options) {
    options.timeZone = "UTC";
    return new Date(t).toLocaleDateString("en-GB", options);
  }
  function day(date) { return format(time(date), { day: "numeric", month: "short", year: "numeric" }); }
  function month(date) { return format(time(date), { month: "long", year: "numeric" }); }

  /* ---------- versions ---------- */
  function parse(version) { return version.replace(/^v/, "").split(".").map(function (n) { return parseInt(n, 10) || 0; }); }
  function newestFirst(a, b) {
    var x = parse(a), y = parse(b);
    return y[0] - x[0] || (y[1] || 0) - (x[1] || 0) || (y[2] || 0) - (x[2] || 0);
  }
  // One row per minor version (2.26.1 and 2.26.2 together), newest first; the oldest ones share the last row.
  function releases(versions) {
    var rows = [], byName = {};
    Object.keys(versions).sort(newestFirst).forEach(function (version) {
      var name = parse(version).slice(0, 2).join(".");
      if (!byName[name]) rows.push(byName[name] = { name: name, count: 0, parts: [] });
      byName[name].count += versions[version];
      byName[name].parts.push({ name: version, count: versions[version] });
    });
    if (rows.length > MAX_VERSION_ROWS) {
      var older = rows.splice(MAX_VERSION_ROWS - 1);
      rows.push({
        name: "Older",
        count: older.reduce(function (sum, r) { return sum + r.count; }, 0),
        parts: older.reduce(function (all, r) { return all.concat(r.parts); }, [])
      });
    }
    return rows;
  }

  /* ---------- landing page ---------- */
  function strip(root, data) {
    var first = data.history[0], w = 320, h = 72, pad = 5;
    var t0 = time(first.date), span = time(data.updated) - t0 || 1;
    var max = Math.max.apply(null, data.history.map(function (r) { return r.total; }));
    var points = data.history.map(function (r) {
      return [pad + (time(r.date) - t0) / span * (w - 2 * pad), h - pad - r.total / max * (h - 2 * pad)];
    });
    root.querySelector("[data-usage-total]").textContent = data.total;
    root.querySelector("[data-usage-since]").textContent = "Up from " + first.total + " in " + month(first.date) + ".";
    var chart = svg("svg", { viewBox: "0 0 " + w + " " + h, "aria-hidden": "true" }, root.querySelector("[data-usage-spark]"));
    svg("polyline", { points: points.join(" ") }, chart);
    var last = points[points.length - 1];
    svg("circle", { cx: last[0], cy: last[1], r: 4 }, chart);
    root.hidden = false;
  }

  /* ---------- Installations page ---------- */
  function tile(parent, value, label) {
    var box = el("div", "usage__tile");
    box.appendChild(el("dt", "", label));
    box.appendChild(el("dd", "", value));
    parent.appendChild(box);
  }

  function step(max) {
    var raw = max / 4, power = Math.pow(10, Math.floor(Math.log10(raw)));
    return Math.max(1, [1, 2, 5, 10].filter(function (m) { return m * power >= raw; })[0] * power);
  }

  function growth(parent, data) {
    var readings = data.history.map(function (r) { return { t: time(r.date), date: r.date, total: r.total }; });
    var figure = el("div", "usage__plot");
    var tip = el("div", "usage__tip");
    tip.hidden = true;
    figure.tabIndex = 0;
    figure.setAttribute("role", "group");
    figure.setAttribute("aria-label", "Line chart: from " + readings[0].total + " installations on " + day(readings[0].date) + " to " +
      data.total + " on " + day(data.updated) + ". Left and right arrows read each point.");
    parent.appendChild(figure);
    var selected = -1, cursor, dot, x, y, width;

    function draw() {
      width = figure.clientWidth;
      if (!width) return;
      figure.textContent = "";
      var h = 280, left = 34, right = 40, top = 18, bottom = 28;
      var t0 = readings[0].t, t1 = readings[readings.length - 1].t;
      var max = Math.max.apply(null, readings.map(function (r) { return r.total; }));
      var by = step(max), ceiling = Math.ceil(max / by) * by;
      x = function (t) { return left + (t1 > t0 ? (t - t0) / (t1 - t0) : 1) * (width - left - right); };
      y = function (v) { return h - bottom - v / ceiling * (h - top - bottom); };
      var root = svg("svg", { width: width, height: h, "aria-hidden": "true" }, figure);
      for (var v = 0; v <= ceiling; v += by) {
        svg("line", { "class": "usage__grid", x1: left, x2: width - right, y1: y(v), y2: y(v) }, root);
        svg("text", { "class": "usage__axis", x: left - 8, y: y(v) + 4, "text-anchor": "end" }, root).textContent = v;
      }
      // Months under the axis, thinned out so that the labels never touch.
      var start = new Date(t0), marks = [];
      for (var m = 1; ; m++) {
        var t = Date.UTC(start.getUTCFullYear(), start.getUTCMonth() + m, 1);
        if (t > t1) break;
        marks.push(t);
      }
      var every = Math.max(1, Math.ceil(marks.length * 64 / (width - left - right)));
      marks.forEach(function (t, i) {
        if (i % every) return;
        svg("text", { "class": "usage__axis", x: x(t), y: h - 8, "text-anchor": "middle" }, root).textContent =
          format(t, { month: "short", year: "2-digit" });
      });
      var line = readings.map(function (r) { return x(r.t) + "," + y(r.total); });
      svg("polygon", { "class": "usage__area", points: [x(t0) + "," + y(0)].concat(line, x(t1) + "," + y(0)).join(" ") }, root);
      svg("polyline", { "class": "usage__line", points: line.join(" ") }, root);
      var last = readings[readings.length - 1];
      svg("circle", { "class": "usage__dot", cx: x(last.t), cy: y(last.total), r: 5 }, root);
      svg("text", { "class": "usage__end", x: x(last.t) + 10, y: y(last.total) + 5 }, root).textContent = last.total;
      cursor = svg("line", { "class": "usage__cursor", y1: top, y2: h - bottom, visibility: "hidden" }, root);
      dot = svg("circle", { "class": "usage__dot", r: 5, visibility: "hidden" }, root);
      figure.appendChild(tip);
      if (selected >= 0) select(selected);
    }

    function select(i) {
      selected = i;
      var shown = i >= 0;
      tip.hidden = !shown;
      cursor.setAttribute("visibility", shown ? "visible" : "hidden");
      dot.setAttribute("visibility", shown ? "visible" : "hidden");
      if (!shown) return;
      var r = readings[i], px = x(r.t);
      cursor.setAttribute("x1", px);
      cursor.setAttribute("x2", px);
      dot.setAttribute("cx", px);
      dot.setAttribute("cy", y(r.total));
      tip.textContent = "";
      tip.appendChild(el("b", "", r.total + " installations"));
      tip.appendChild(el("span", "", day(r.date)));
      tip.style.left = Math.min(Math.max(px, tip.offsetWidth / 2), width - tip.offsetWidth / 2) + "px";
    }

    figure.addEventListener("pointermove", function (e) {
      if (!x) return;
      var at = e.clientX - figure.getBoundingClientRect().left, best = 0;
      readings.forEach(function (r, i) { if (Math.abs(x(r.t) - at) < Math.abs(x(readings[best].t) - at)) best = i; });
      select(best);
    });
    figure.addEventListener("pointerleave", function () { if (cursor) select(-1); });
    figure.addEventListener("blur", function () { if (cursor) select(-1); });
    figure.addEventListener("keydown", function (e) {
      if (!x || (e.key !== "ArrowLeft" && e.key !== "ArrowRight")) return;
      e.preventDefault();
      var from = selected < 0 ? readings.length : selected;
      select(Math.min(Math.max(from + (e.key === "ArrowLeft" ? -1 : 1), 0), readings.length - 1));
    });
    tip.setAttribute("aria-live", "polite");
    new ResizeObserver(function () { if (figure.clientWidth !== width) draw(); }).observe(figure);
    draw();
  }

  function table(parent, data) {
    var details = el("details", "usage__data"), grid = el("table"), head = el("tr"), body = el("tbody");
    details.appendChild(el("summary", "", "Every reading, as a table"));
    ["Date", "Installations"].forEach(function (name) {
      var th = el("th", "", name);
      th.scope = "col";
      head.appendChild(th);
    });
    grid.appendChild(el("thead")).appendChild(head);
    data.history.slice().reverse().forEach(function (r) {
      var row = el("tr");
      row.appendChild(el("td", "", day(r.date)));
      row.appendChild(el("td", "", r.total));
      body.appendChild(row);
    });
    grid.appendChild(body);
    details.appendChild(grid);
    parent.appendChild(details);
  }

  function versionList(parent, rows, total) {
    var list = el("ol", "usage__versions"), max = Math.max.apply(null, rows.map(function (r) { return r.count; }));
    rows.forEach(function (r, i) {
      var row = el("li", i ? "" : "is-newest"), track = el("span", "usage__track"), bar = el("span", "usage__bar");
      bar.style.width = r.count / max * 100 + "%";
      track.appendChild(bar);
      row.appendChild(el("b", "", r.name));
      row.appendChild(track);
      row.appendChild(el("span", "usage__count", r.count + " · " + Math.round(r.count / total * 100) + " %"));
      row.appendChild(el("span", "usage__parts", r.parts.map(function (p) {
        return r.parts.length > 1 ? p.name + " (" + p.count + ")" : p.name;
      }).join(", ")));
      list.appendChild(row);
    });
    parent.appendChild(list);
  }

  function page(root, data) {
    var rows = releases(data.versions), counted = rows.reduce(function (sum, r) { return sum + r.count; }, 0);
    var before = data.history.filter(function (r) { return time(data.updated) - time(r.date) >= 30 * DAY; }).pop();
    root.textContent = "";

    var top = el("div", "usage__top"), hero = el("p", "usage__hero"), tiles = el("dl", "usage__tiles");
    hero.appendChild(el("strong", "", data.total));
    hero.appendChild(el("span", "", "installations at least, on " + day(data.updated)));
    if (before) {
      var change = data.total - before.total;
      tile(tiles, (change < 0 ? "−" : "+") + Math.abs(change), "Since " + day(before.date));
    }
    tile(tiles, Math.round(rows[0].count / counted * 100) + " %", "On " + rows[0].name + ", the newest seen");
    tile(tiles, Object.keys(data.versions).length, "Versions in use");
    top.appendChild(hero);
    top.appendChild(tiles);
    root.appendChild(top);

    root.appendChild(el("h2", "", "Growth"));
    growth(root, data);
    table(root, data);
    root.appendChild(el("h2", "", "Versions in use"));
    versionList(root, rows, counted);
  }

  load(LIVE).catch(function () { return load(BUNDLED); }).then(function (data) {
    targets.forEach(function (root) { (root.dataset.usage === "strip" ? strip : page)(root, data); });
  }).catch(function () {
    // The strip of the landing page stays hidden; the page says why it is empty.
    document.querySelectorAll(".usage__status").forEach(function (p) { p.textContent = "The figures cannot be read right now. Try again later."; });
  });
})();
