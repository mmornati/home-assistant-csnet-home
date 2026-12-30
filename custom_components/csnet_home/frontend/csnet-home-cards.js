/*
 * Dashboard cards of the CSNet Home (unofficial, for Hitachi) integration.
 *
 * Plain web components: no build step, no third-party card. The integration
 * serves this file and Home Assistant loads it in every browser, so the cards
 * are listed in the "Add card" picker.
 *
 * The cards find their entities through the `csnet_home/dashboard` websocket
 * command (roles found by unique id), so they work with renamed entities and
 * in every language. Any role can be replaced in the card configuration with
 * `<role>_entity: sensor.something`, for example `power_entity` for a real
 * power meter.
 */

const CARD_VERSION = "1.7.2";

// ---------------------------------------------------------------------------
// Texts
// ---------------------------------------------------------------------------

const TEXTS = {
  en: {
    heat_pump: "Heat pump",
    water_circuit: "Water circuit",
    heating_curve: "Heating curve · water temperature",
    performance: "Performance · COP",
    system_health: "System health",
    refrigerant: "Refrigerant circuit",
    loading: "Loading…",
    no_integration: "CSNet Home is not set up, or this browser loaded an older version: reload the page.",
    compressor: "Compressor",
    outdoor: "Outdoor",
    water_delta: "Water ΔT",
    today: "Today",
    yesterday: "Yesterday",
    this_month: "This month",
    last_month: "Last month",
    electricity: "Electricity",
    heat: "Heat",
    cop: "COP",
    cop_now: "Right now",
    compressor_off: "compressor stopped",
    heat_only: "Without an electricity figure the COP cannot be computed: choose your heat pump's electricity meter in the integration settings (Reconfigure).",
    meter_no_history: "The meter has no history for this period yet: its COP appears once the meter has counted it.",
    heat_produced: "heat produced",
    from_air: "{p} % taken from the air",
    heat_electricity: "{h} kWh of heat · {e} kWh of electricity",
    power_estimated: "Power estimated from the unit's readings",
    power_from: "Power from {name}",
    defrost: "Defrost",
    flow: "Flow",
    return: "Return",
    target: "Target",
    outdoor_unit: "Outdoor unit",
    hydro_module: "Indoor unit",
    circuit: "Circuit {n}",
    hot_water: "Hot water",
    tank_heater: "Tank heater",
    pool: "Pool",
    mix_valve: "Mixing valve",
    setpoint: "set {v}",
    demand: "demand",
    pump: "Pump {n}",
    backup_heater: "Backup heater",
    boiler: "Boiler",
    flow_rate: "{v} m³/h",
    pressure: "{v} bar",
    water_target_now: "Water asked now",
    for_outdoor: "for {v} outside (average)",
    curve_of: "{name} curve",
    actual_flow: "Actual flow",
    history_note: "Dots: the unit's water target, hourly, over the last {d} days (coloured: last 3 days).",
    curve_note: "Lines: the curves entered in the integration options. The unit can run warmer (room compensation) or cooler (eco).",
    no_curve: "Enter your heating curve values in Settings → Devices & services → CSNet Home → Configure to draw the curves.",
    unit_target: "unit target",
    all_good: "All good",
    to_check: "{n} to check",
    alarms: "Alarms",
    no_alarm: "none active",
    active_alarms: "{n} active",
    gateway: "Gateway",
    last_seen: "last contact {v}",
    central_control: "Central control",
    central_total: "Set to Total",
    central_not_total: "Not set to Total: commands may be ignored",
    water_pressure: "Water pressure",
    expected_range: "expected {a} to {b} bar",
    running: "running",
    idle: "idle",
    software: "Software",
    discharge: "Discharge",
    evaporator: "Evaporator",
    gas: "Gas",
    liquid: "Liquid",
    expansion_valve: "Expansion valve",
    fan: "Outdoor fan",
    current: "Current",
    high_pressure: "High pressure",
    low_pressure: "Low pressure",
    title: "Title",
    max_power: "Gauge maximum (W)",
    days: "Days of history",
    power_entity: "Power sensor (optional)",
    pressure_min: "Lowest normal water pressure (bar, optional)",
    pressure_max: "Highest normal water pressure (bar, optional)",
    temperatures: "Water, target, outdoor and compressor",
    activity: "What ran",
    daily_energy: "Energy per day",
    power_profile: "Power today vs the usual day",
    energy_signature: "Forecast · energy signature",
    after_valve: "After the mixing valve",
    last_3_days: "last 3 days",
    before_days: "before ({d} days)",
    mixing_note: "The unit makes water for the warmer curve; the mixing valve cools it for the other circuit.",
    outdoor_mean: "Outdoor average",
    heat_source: "Heat and COP",
    from_csnet: "CSNet",
    from_unit_counter: "unit counter",
    option_unit_counter: "Unit counter",
    option_both: "CSNet + unit counter",
    option_auto: "Auto",
    electricity_source_server: "Electricity as CSNet records it. Choose your heat pump's electricity meter in the integration settings for measured values.",
    now: "Now",
    usual_at_this_hour: "Usual at this hour ({d} days)",
    average_profile: "average day ({d} days)",
    today_weather: "Today (forecast)",
    tomorrow_weather: "Tomorrow (forecast)",
    mean_outdoor: "~{v} °C average",
    no_forecast: "no forecast available",
    no_weather: "no weather entity",
    average_7_days: "7-day average",
    per_day: "per day",
    per_degree: "Per degree colder",
    fit_quality: "per day (fit {r} %, {n} days)",
    not_enough_history: "needs at least 7 days of history",
    base_load: "Base load (14 days)",
    base_load_detail: "lowest power: pumps and electronics",
    signature_note: "Daily kWh = a + b × average outdoor temperature, over the last {d} days. An estimate, not a promise.",
    cost_today: "Cost today",
    cost_month: "Cost this month",
    price_used: "price {v} {c}/kWh",
    price: "Electricity price per kWh (optional)",
    price_entity: "Electricity price entity (optional)",
    tariff_entity: "Entity with the current tariff, shown on the card (optional)",
    cost_today_entity: "Entity with today's cost (optional)",
    cost_month_entity: "Entity with this month's cost (optional)",
    hours: "Hours shown",
    weather_entity: "Weather entity (optional)",
    demand_of: "Demand {name}",
    needs_meter: "Needs an electricity figure: choose your heat pump's electricity meter in the integration settings (Reconfigure).",
    language: "Language (default: the integration setting)",
    connection: "Connection",
    cloud: "CSNet Manager",
    cloud_link: "Home Assistant",
    unit_link: "Unit",
    connected: "Connected",
    cloud_down: "CSNet Manager unreachable",
    answer_in: "answer in {v} s",
    failed_today: "{n} failed polls today",
    failed_polls_today: "Failed polls today",
    failed_in_a_row: "Failed in a row",
    answer_time: "Answer time",
    last_data: "Last data",
    last_problem: "Last problem",
    none: "none",
    available: "available",
    unit_contact: "Unit's last contact",
    wifi: "Wi-Fi",
    no_history: "no history yet",
    problem_timeout: "no answer within 10 s",
    problem_dns: "name lookup failed (DNS or internet)",
    problem_no_connection: "no connection (internet or CSNet down)",
    problem_connection_lost: "connection lost",
    problem_http_error: "error from CSNet",
    problem_error_answer: "CSNet answered without the readings",
    problem_unreadable_answer: "unreadable answer from CSNet",
    problem_login_failed: "sign-in failed",
    problem_login_rejected: "credentials refused",
    problem_login_waiting: "waiting to sign in again",
    problem_no_data: "no readings",
    alarm_history: "Alarms",
    alarms_total: "{n} in total",
    filter_all: "All",
    filter_unit: "Heat pump",
    filter_connection: "Connection",
    no_recent_alarm: "No recent alarm",
    alarms_shown: "last {n}, grouped",
    updated_at: "updated {v}",
    alarm_origin: "Origin",
    first_time: "First",
    last_time: "last",
    occurrences: "Occurrences",
    on_devices: "on {n} devices",
    troubleshooting_sheet: "Troubleshooting sheet {code}",
    open_sheet: "Open",
    no_sheet: "No troubleshooting sheet for this code.",
    ongoing: "ongoing",
    alarm_code_n: "Alarm {code}",
    no_alarm_history: "The Alarm History sensor is missing or disabled.",
    max_items: "Alarms shown",
    group_minutes: "Group repeats within (minutes)",
    energy_kpi: "Energy · KPIs & comparisons",
    kpi_period: "Period",
    kpi_week: "Week",
    kpi_14d: "14d",
    kpi_30d: "30d",
    kpi_month: "Month",
    kpi_this_week: "This week ({r})",
    kpi_last_days: "Last {n} days",
    kpi_metric: "Metric",
    kpi_compare: "Compare",
    kpi_use: "Use",
    kpi_all: "All",
    kpi_heating: "Heating",
    kpi_cooling: "Cooling",
    kpi_standby: "Standby",
    kpi_use_unknown: "Use not known",
    kpi_cop_days: "over the {n} days with known heat",
    kpi_cost: "Cost",
    kpi_combo: "Heat + Elec + COP",
    kpi_cmp_both: "Previous + last year",
    kpi_cmp_prev: "Previous period",
    kpi_cmp_yoy: "Last year",
    kpi_cmp_none: "No comparison",
    kpi_free_air: "+{v} kWh free from air",
    kpi_cop_avg: "Average COP",
    kpi_defrosts: "{n} defrosts",
    kpi_vs_prev: "vs prev.",
    kpi_vs_year: "vs last year",
    kpi_no_data: "no data {s}",
    kpi_prev_short: "prev",
    kpi_last_year: "Last year",
    kpi_prev_week: "Previous week",
    kpi_prev_month: "Previous month",
    kpi_prev_period: "Previous period",
    kpi_cur_week: "Current week",
    kpi_cur_month: "Current month",
    kpi_cur_period: "Current",
    kpi_yoy_hint: "No statistics recorded yet for {r}; they will appear automatically once last year's history exists.",
    kpi_split_elec: "Electricity breakdown",
    kpi_split_heat: "Heat breakdown",
    kpi_daily_details: "Daily details",
    kpi_day: "Day",
    kpi_outdoor_short: "Outdoor",
    period: "Default period",
    defrosts_entity: "Daily defrost count entity (optional)",
    kpi_year: "Year",
    kpi_cur_year: "Current year",
    kpi_monthly_details: "Monthly details",
  },
  fr: {
    heat_pump: "Pompe à chaleur",
    water_circuit: "Circuit d'eau",
    heating_curve: "Loi d'eau · température de départ",
    performance: "Rendement · COP",
    system_health: "Santé du système",
    refrigerant: "Circuit frigorifique",
    loading: "Chargement…",
    no_integration: "CSNet Home n'est pas configuré, ou ce navigateur a chargé une ancienne version : rechargez la page.",
    compressor: "Compresseur",
    outdoor: "Extérieur",
    water_delta: "Écart eau",
    today: "Aujourd'hui",
    yesterday: "Hier",
    this_month: "Ce mois",
    last_month: "Mois dernier",
    electricity: "Électricité",
    heat: "Chaleur",
    cop: "COP",
    cop_now: "En ce moment",
    compressor_off: "compresseur à l'arrêt",
    heat_only: "Sans mesure d'électricité, le COP ne peut pas être calculé : choisissez le compteur d'électricité de la pompe à chaleur dans les réglages de l'intégration (Reconfigurer).",
    meter_no_history: "Le compteur n'a pas encore d'historique pour cette période : son COP apparaîtra quand il l'aura mesurée.",
    heat_produced: "chaleur produite",
    from_air: "{p} % puisés dans l'air",
    heat_electricity: "{h} kWh de chaleur · {e} kWh d'électricité",
    power_estimated: "Puissance estimée à partir des mesures de l'unité",
    power_from: "Puissance : {name}",
    defrost: "Dégivrage",
    flow: "Départ",
    return: "Retour",
    target: "Consigne",
    outdoor_unit: "Unité extérieure",
    hydro_module: "Module hydro",
    circuit: "Circuit {n}",
    hot_water: "Eau chaude",
    tank_heater: "Résistance du ballon",
    pool: "Piscine",
    mix_valve: "Vanne 3 voies",
    setpoint: "consigne {v}",
    demand: "demande",
    pump: "Pompe {n}",
    backup_heater: "Appoint électrique",
    boiler: "Chaudière",
    flow_rate: "{v} m³/h",
    pressure: "{v} bar",
    water_target_now: "Eau demandée",
    for_outdoor: "pour {v} dehors (moyenne)",
    curve_of: "Loi {name}",
    actual_flow: "Départ réel",
    history_note: "Points : consigne d'eau de l'unité, par heure, sur les {d} derniers jours (en couleur : 3 derniers jours).",
    curve_note: "Lignes : les lois d'eau saisies dans les options de l'intégration. L'unité peut chauffer plus (compensation d'ambiance) ou moins (éco).",
    no_curve: "Saisissez vos lois d'eau dans Paramètres → Appareils et services → CSNet Home → Configurer pour tracer les courbes.",
    unit_target: "consigne de l'unité",
    all_good: "Tout va bien",
    to_check: "{n} à vérifier",
    alarms: "Alarmes",
    no_alarm: "aucune active",
    active_alarms: "{n} active(s)",
    gateway: "Passerelle",
    last_seen: "dernier échange {v}",
    central_control: "Contrôle central",
    central_total: "Réglé sur Total",
    central_not_total: "Pas sur Total : les commandes peuvent être ignorées",
    water_pressure: "Pression d'eau",
    expected_range: "attendu {a} à {b} bar",
    running: "en marche",
    idle: "inactif",
    software: "Logiciel",
    discharge: "Refoulement",
    evaporator: "Évaporateur",
    gas: "Gaz",
    liquid: "Liquide",
    expansion_valve: "Détendeur",
    fan: "Ventilateur extérieur",
    current: "Courant",
    high_pressure: "Haute pression",
    low_pressure: "Basse pression",
    title: "Titre",
    max_power: "Maximum de la jauge (W)",
    days: "Jours d'historique",
    power_entity: "Capteur de puissance (facultatif)",
    pressure_min: "Pression d'eau normale minimale (bar, facultatif)",
    pressure_max: "Pression d'eau normale maximale (bar, facultatif)",
    temperatures: "Eau, consigne, extérieur et compresseur",
    activity: "Ce qui a tourné",
    daily_energy: "Énergie par jour",
    power_profile: "Puissance du jour vs journée habituelle",
    energy_signature: "Prévision · signature énergétique",
    after_valve: "Après la vanne 3 voies",
    last_3_days: "3 derniers jours",
    before_days: "avant ({d} jours)",
    mixing_note: "L'unité produit l'eau de la loi la plus chaude ; la vanne 3 voies la refroidit pour l'autre circuit.",
    outdoor_mean: "Extérieur moyen",
    heat_source: "Chaleur et COP",
    from_csnet: "CSNet",
    from_unit_counter: "compteur PAC",
    option_unit_counter: "Compteur PAC",
    option_both: "CSNet + compteur PAC",
    option_auto: "Automatique",
    electricity_source_server: "Électricité telle que CSNet l'enregistre. Choisissez le compteur d'électricité de la pompe à chaleur dans les réglages de l'intégration pour des valeurs mesurées.",
    now: "Maintenant",
    usual_at_this_hour: "Habituel à cette heure ({d} jours)",
    average_profile: "journée moyenne ({d} jours)",
    today_weather: "Aujourd'hui (météo)",
    tomorrow_weather: "Demain (météo)",
    mean_outdoor: "~{v} °C en moyenne",
    no_forecast: "prévision indisponible",
    no_weather: "aucune entité météo",
    average_7_days: "Moyenne 7 jours",
    per_day: "par jour",
    per_degree: "Par degré en moins",
    fit_quality: "par jour (corrélation {r} %, {n} jours)",
    not_enough_history: "il faut au moins 7 jours d'historique",
    base_load: "Plancher (14 jours)",
    base_load_detail: "puissance la plus basse : pompes et électronique",
    signature_note: "kWh par jour = a + b × température extérieure moyenne, sur les {d} derniers jours. Une estimation, pas une promesse.",
    cost_today: "Coût du jour",
    cost_month: "Coût du mois",
    price_used: "prix {v} {c}/kWh",
    price: "Prix de l'électricité par kWh (facultatif)",
    price_entity: "Entité du prix de l'électricité (facultatif)",
    tariff_entity: "Entité du tarif en cours, affiché sur la carte (facultatif)",
    cost_today_entity: "Entité du coût du jour (facultatif)",
    cost_month_entity: "Entité du coût du mois (facultatif)",
    hours: "Heures affichées",
    weather_entity: "Entité météo (facultatif)",
    demand_of: "Demande {name}",
    needs_meter: "Il faut une mesure d'électricité : choisissez le compteur d'électricité de la pompe à chaleur dans les réglages de l'intégration (Reconfigurer).",
    language: "Langue (par défaut : le réglage de l'intégration)",
    connection: "Connexion",
    cloud: "CSNet Manager",
    cloud_link: "Home Assistant",
    unit_link: "Unité",
    connected: "Connecté",
    cloud_down: "CSNet Manager injoignable",
    answer_in: "réponse en {v} s",
    failed_today: "{n} relevés échoués aujourd'hui",
    failed_polls_today: "Relevés échoués aujourd'hui",
    failed_in_a_row: "Échecs d'affilée",
    answer_time: "Temps de réponse",
    last_data: "Dernières données",
    last_problem: "Dernier problème",
    none: "aucun",
    available: "disponible",
    unit_contact: "Dernier contact de l'unité",
    wifi: "Wi-Fi",
    no_history: "pas encore d'historique",
    problem_timeout: "pas de réponse en 10 s",
    problem_dns: "nom introuvable (DNS ou internet)",
    problem_no_connection: "pas de connexion (internet ou CSNet en panne)",
    problem_connection_lost: "connexion perdue",
    problem_http_error: "erreur de CSNet",
    problem_error_answer: "CSNet a répondu sans les relevés",
    problem_unreadable_answer: "réponse illisible de CSNet",
    problem_login_failed: "échec de connexion au compte",
    problem_login_rejected: "identifiants refusés",
    problem_login_waiting: "attente avant de se reconnecter",
    problem_no_data: "aucun relevé",
    alarm_history: "Alarmes",
    alarms_total: "{n} au total",
    filter_all: "Toutes",
    filter_unit: "Pompe à chaleur",
    filter_connection: "Connexion",
    no_recent_alarm: "Aucune alarme récente",
    alarms_shown: "{n} dernières, groupées",
    updated_at: "mis à jour {v}",
    alarm_origin: "Origine",
    first_time: "Première",
    last_time: "dernière",
    occurrences: "Occurrences",
    on_devices: "sur {n} appareils",
    troubleshooting_sheet: "Fiche de dépannage {code}",
    open_sheet: "Ouvrir",
    no_sheet: "Pas de fiche de dépannage pour ce code.",
    ongoing: "en cours",
    alarm_code_n: "Alarme {code}",
    no_alarm_history: "Le capteur Historique des alarmes manque ou est désactivé.",
    max_items: "Alarmes affichées",
    group_minutes: "Regrouper les répétitions à moins de (minutes)",
    energy_kpi: "Énergie · KPI et comparaisons",
    kpi_period: "Période",
    kpi_week: "Semaine",
    kpi_14d: "14j",
    kpi_30d: "30j",
    kpi_month: "Mois",
    kpi_this_week: "Cette semaine ({r})",
    kpi_last_days: "{n} derniers jours",
    kpi_metric: "Indicateur",
    kpi_compare: "Comparer",
    kpi_use: "Usage",
    kpi_all: "Tout",
    kpi_heating: "Chauffage",
    kpi_cooling: "Rafraîchissement",
    kpi_standby: "Veille",
    kpi_use_unknown: "Usage inconnu",
    kpi_cop_days: "sur les {n} jours où la chaleur est connue",
    kpi_cost: "Coût",
    kpi_combo: "Chaleur + Élec + COP",
    kpi_cmp_both: "Précédent + an dernier",
    kpi_cmp_prev: "Période précédente",
    kpi_cmp_yoy: "An dernier",
    kpi_cmp_none: "Sans comparaison",
    kpi_free_air: "+{v} kWh gratuits de l'air",
    kpi_cop_avg: "COP moyen",
    kpi_defrosts: "{n} dégivrages",
    kpi_vs_prev: "vs préc.",
    kpi_vs_year: "vs an dernier",
    kpi_no_data: "pas de données {s}",
    kpi_prev_short: "préc",
    kpi_last_year: "An dernier",
    kpi_prev_week: "Semaine précédente",
    kpi_prev_month: "Mois précédent",
    kpi_prev_period: "Période précédente",
    kpi_cur_week: "Semaine en cours",
    kpi_cur_month: "Mois en cours",
    kpi_cur_period: "Actuel",
    kpi_yoy_hint: "Aucune statistique pour {r} ; elles apparaîtront dès qu'un historique de l'an dernier existera.",
    kpi_split_elec: "Répartition de l'électricité",
    kpi_split_heat: "Répartition de la chaleur",
    kpi_daily_details: "Détail par jour",
    kpi_day: "Jour",
    kpi_outdoor_short: "Ext.",
    period: "Période par défaut",
    defrosts_entity: "Entité de dégivrages quotidiens (optionnel)",
    kpi_year: "Année",
    kpi_cur_year: "Année en cours",
    kpi_monthly_details: "Détail par mois",
  },
  es: {
    heat_pump: "Bomba de calor",
    water_circuit: "Circuito de agua",
    heating_curve: "Curva de calefacción · temperatura del agua",
    performance: "Rendimiento · COP",
    system_health: "Estado del sistema",
    refrigerant: "Circuito frigorífico",
    loading: "Cargando…",
    no_integration: "CSNet Home no está configurado, o este navegador cargó una versión antigua: recargue la página.",
    compressor: "Compresor",
    outdoor: "Exterior",
    water_delta: "ΔT agua",
    today: "Hoy",
    yesterday: "Ayer",
    this_month: "Este mes",
    last_month: "Mes pasado",
    electricity: "Electricidad",
    heat: "Calor",
    cop: "COP",
    cop_now: "Ahora",
    compressor_off: "compresor parado",
    heat_only: "Sin un medidor de energía no se puede calcular el COP: elija el medidor de energía de la bomba de calor en los ajustes de la integración (Reconfigurar).",
    meter_no_history: "El medidor aún no tiene historial para este periodo: el COP aparecerá cuando el historial se complete.",
    heat_produced: "calor producido",
    from_air: "{p} % tomado del aire",
    heat_electricity: "{h} kWh de calor · {e} kWh de electricidad",
    power_estimated: "Potencia estimada con las lecturas de la unidad",
    power_from: "Potencia: {name}",
    defrost: "Desescarche",
    flow: "Impulsión",
    return: "Retorno",
    target: "Consigna",
    outdoor_unit: "Unidad exterior",
    hydro_module: "Unidad interior",
    circuit: "Circuito {n}",
    hot_water: "Agua caliente",
    tank_heater: "Resistencia del depósito",
    pool: "Piscina",
    mix_valve: "Válvula mezcladora",
    setpoint: "consigna {v}",
    demand: "demanda",
    pump: "Bomba {n}",
    backup_heater: "Resistencia de apoyo",
    boiler: "Caldera",
    flow_rate: "{v} m³/h",
    pressure: "{v} bar",
    water_target_now: "Consigna actual",
    for_outdoor: "para {v} fuera (media)",
    curve_of: "Curva {name}",
    actual_flow: "Impulsión actual",
    history_note: "Puntos: consigna de agua de la unidad, por hora, en los últimos {d} días (en color: últimos 3 días).",
    curve_note: "Líneas: Curva introducida en las opciones de la integración. La unidad puede calentar más (compensación de ambiente) o menos (eco).",
    no_curve: "Introduzca sus curvas en Ajustes → Dispositivos y servicios → CSNet Home → Configurar para dibujarlas.",
    unit_target: "consigna de la unidad",
    all_good: "Todo bien",
    to_check: "{n} por revisar",
    alarms: "Alarmas",
    no_alarm: "ninguna activa",
    active_alarms: "{n} activa(s)",
    gateway: "Pasarela",
    last_seen: "última vez {v}",
    central_control: "Control central",
    central_total: "Ajustado en Total",
    central_not_total: "No está en Total: las órdenes pueden ignorarse",
    water_pressure: "Presión del agua",
    expected_range: "esperada de {a} a {b} bar",
    running: "en marcha",
    idle: "parado",
    software: "Software",
    discharge: "Descarga",
    evaporator: "Evaporador",
    gas: "Gas",
    liquid: "Líquido",
    expansion_valve: "Válvula de expansión",
    fan: "Ventilador exterior",
    current: "Corriente",
    high_pressure: "Alta presión",
    low_pressure: "Baja presión",
    title: "Título",
    max_power: "Máximo del indicador (W)",
    days: "Días de historial",
    power_entity: "Sensor de potencia (opcional)",
    pressure_min: "Presión de agua normal mínima (bar, opcional)",
    pressure_max: "Presión de agua normal máxima (bar, opcional)",
    temperatures: "Agua, consigna, exterior y compresor",
    activity: "Historial de actividad",
    daily_energy: "Energía por día",
    power_profile: "Potencia de hoy vs el día habitual",
    energy_signature: "Previsión de consumo",
    after_valve: "Tras mezcla",
    last_3_days: "últimos 3 días",
    before_days: "antes ({d} días)",
    mixing_note: "La unidad produce el agua de la curva más caliente; la válvula mezcladora la enfría para el otro circuito.",
    outdoor_mean: "Exterior medio",
    heat_source: "Calor y COP",
    from_csnet: "CSNet",
    from_unit_counter: "contador de la unidad",
    option_unit_counter: "Contador de la unidad",
    option_both: "CSNet + contador de la unidad",
    option_auto: "Automático",
    electricity_source_server: "Energía según la registra CSNet. Elija el medidor de energía de la bomba de calor en los ajustes de la integración para valores precisos.",
    now: "Ahora",
    usual_at_this_hour: "Habitual a esta hora ({d} días)",
    average_profile: "día medio ({d} días)",
    today_weather: "Hoy (previsión)",
    tomorrow_weather: "Mañana (previsión)",
    mean_outdoor: "~{v} °C de media",
    no_forecast: "previsión no disponible",
    no_weather: "ninguna entidad meteorológica",
    average_7_days: "Media 7 días",
    per_day: "por día",
    per_degree: "Por grado menos",
    fit_quality: "por día (ajuste {r} %, {n} días)",
    not_enough_history: "hacen falta al menos 7 días de historial",
    base_load: "Consumo base (14 días)",
    base_load_detail: "potencia mínima: bombas y electrónica",
    signature_note: "kWh por día = a + b × temperatura exterior media, en los últimos {d} días. Valor estimado, puede variar.",
    cost_today: "Coste de hoy",
    cost_month: "Coste del mes",
    price_used: "precio {v} {c}/kWh",
    price: "Precio de la electricidad por kWh (opcional)",
    price_entity: "Entidad del precio de la electricidad (opcional)",
    tariff_entity: "Entidad de la tarifa actual, mostrada en la tarjeta (opcional)",
    cost_today_entity: "Entidad del coste de hoy (opcional)",
    cost_month_entity: "Entidad del coste del mes (opcional)",
    hours: "Horas mostradas",
    weather_entity: "Entidad meteorológica (opcional)",
    demand_of: "Demanda {name}",
    needs_meter: "Se necesita un medidor de energía: elija el medidor de energía de la bomba de calor en los ajustes de la integración (Reconfigurar).",
    language: "Idioma (por defecto: el ajuste de la integración)",
    connection: "Conexión",
    cloud: "CSNet Manager",
    cloud_link: "Home Assistant",
    unit_link: "Unidad",
    connected: "Conectado",
    cloud_down: "CSNet Manager inaccesible",
    answer_in: "respuesta en {v} s",
    failed_today: "{n} lecturas fallidas hoy",
    failed_polls_today: "Lecturas fallidas hoy",
    failed_in_a_row: "Fallos seguidos",
    answer_time: "Tiempo de respuesta",
    last_data: "Últimos datos",
    last_problem: "Último problema",
    none: "ninguno",
    available: "disponible",
    unit_contact: "Último contacto de la unidad",
    wifi: "Wi-Fi",
    no_history: "aún sin historial",
    problem_timeout: "sin respuesta en 10 s",
    problem_dns: "nombre no resuelto (DNS o internet)",
    problem_no_connection: "sin conexión (internet o CSNet caído)",
    problem_connection_lost: "conexión perdida",
    problem_http_error: "error de CSNet",
    problem_error_answer: "CSNet respondió sin las lecturas",
    problem_unreadable_answer: "respuesta ilegible de CSNet",
    problem_login_failed: "inicio de sesión fallido",
    problem_login_rejected: "credenciales rechazadas",
    problem_login_waiting: "esperando para volver a iniciar sesión",
    problem_no_data: "sin lecturas",
    alarm_history: "Alarmas",
    alarms_total: "{n} en total",
    filter_all: "Todas",
    filter_unit: "Bomba de calor",
    filter_connection: "Conexión",
    no_recent_alarm: "Ninguna alarma reciente",
    alarms_shown: "últimas {n}, agrupadas",
    updated_at: "actualizado {v}",
    alarm_origin: "Origen",
    first_time: "Primera",
    last_time: "última",
    occurrences: "Repeticiones",
    on_devices: "en {n} equipos",
    troubleshooting_sheet: "Ficha de diagnóstico {code}",
    open_sheet: "Abrir",
    no_sheet: "No hay ficha de diagnóstico para este código.",
    ongoing: "en curso",
    alarm_code_n: "Alarma {code}",
    no_alarm_history: "Falta el sensor Historial de alarmas o está desactivado.",
    max_items: "Alarmas mostradas",
    group_minutes: "Agrupar repeticiones en menos de (minutos)",
    energy_kpi: "Energía · KPIs y comparativas",
    kpi_period: "Periodo",
    kpi_week: "Semana",
    kpi_14d: "14d",
    kpi_30d: "30d",
    kpi_month: "Mes",
    kpi_this_week: "Esta semana ({r})",
    kpi_last_days: "Últimos {n} días",
    kpi_metric: "Métrica",
    kpi_compare: "Comparar",
    kpi_use: "Uso",
    kpi_all: "Todo",
    kpi_heating: "Calefacción",
    kpi_cooling: "Refrigeración",
    kpi_standby: "Standby",
    kpi_use_unknown: "Uso desconocido",
    kpi_cop_days: "en los {n} días con calor conocido",
    kpi_cost: "Coste",
    kpi_combo: "Calor + Elec + COP",
    kpi_cmp_both: "Anterior + año pasado",
    kpi_cmp_prev: "Periodo anterior",
    kpi_cmp_yoy: "Año pasado",
    kpi_cmp_none: "Sin comparar",
    kpi_free_air: "+{v} kWh gratis del aire",
    kpi_cop_avg: "COP medio",
    kpi_defrosts: "{n} desescarches",
    kpi_vs_prev: "vs ant.",
    kpi_vs_year: "vs año pasado",
    kpi_no_data: "sin datos {s}",
    kpi_prev_short: "ant",
    kpi_last_year: "Año pasado",
    kpi_prev_week: "Semana anterior",
    kpi_prev_month: "Mes anterior",
    kpi_prev_period: "Periodo anterior",
    kpi_cur_week: "Semana actual",
    kpi_cur_month: "Mes actual",
    kpi_cur_period: "Actual",
    kpi_yoy_hint: "Aún no hay estadísticas registradas para {r}; aparecerán automáticamente en cuanto haya historial del año pasado.",
    kpi_split_elec: "Reparto del consumo eléctrico",
    kpi_split_heat: "Reparto del calor generado",
    kpi_daily_details: "Detalles diarios",
    kpi_day: "Día",
    kpi_outdoor_short: "T. ext",
    period: "Periodo por defecto",
    defrosts_entity: "Sensor de desescarches diarios (opcional)",
    kpi_year: "Año",
    kpi_cur_year: "Año actual",
    kpi_monthly_details: "Detalles mensuales",
  },
  pl: {
    heat_pump: "Pompa ciepła",
    water_circuit: "Obieg wodny",
    heating_curve: "Krzywa grzewcza · temperatura wody",
    performance: "Wydajność · COP",
    system_health: "Stan systemu",
    refrigerant: "Obieg chłodniczy",
    loading: "Ładowanie…",
    no_integration: "CSNet Home nie jest skonfigurowany albo ta przeglądarka wczytała starszą wersję: odśwież stronę.",
    compressor: "Sprężarka",
    outdoor: "Na zewnątrz",
    water_delta: "ΔT wody",
    today: "Dzisiaj",
    yesterday: "Wczoraj",
    this_month: "Ten miesiąc",
    last_month: "Poprzedni miesiąc",
    electricity: "Elektryczność",
    heat: "Ciepło",
    cop: "COP",
    cop_now: "Teraz",
    compressor_off: "sprężarka zatrzymana",
    heat_only: "Bez wartości zużycia energii nie można obliczyć COP: wybierz licznik energii Twojej pompy ciepła w ustawieniach integracji (Ponowna konfiguracja).",
    meter_no_history: "Licznik nie ma jeszcze historii dla tego okresu: jego COP pojawi się, gdy tylko licznik coś zarejestruje.",
    heat_produced: "wyprodukowane ciepło",
    from_air: "{p} % pobrane z powietrza",
    heat_electricity: "{h} kWh ciepła · {e} kWh energii elektr.",
    power_estimated: "Moc oszacowana na podstawie odczytów urządzenia",
    power_from: "Moc z {name}",
    defrost: "Odszranianie",
    flow: "Zasilanie",
    return: "Powrót",
    target: "Wartość zadana",
    outdoor_unit: "Jedn. zewnętrzna",
    hydro_module: "Jedn. wewnętrzna",
    circuit: "Obieg {n}",
    hot_water: "Ciepła woda",
    tank_heater: "Grzałka zbiornika",
    pool: "Basen",
    mix_valve: "Zawór mieszający",
    setpoint: "ustaw {v}",
    demand: "zapotrz.",
    pump: "Pompa {n}",
    backup_heater: "Grzałka wspomagająca",
    boiler: "Kocioł",
    flow_rate: "{v} m³/h",
    pressure: "{v} bar",
    water_target_now: "Żądana temp. wody teraz",
    for_outdoor: "dla {v} na zewnątrz (średnio)",
    curve_of: "Krzywa {name}",
    actual_flow: "Rzeczywisty przepływ",
    history_note: "Punkty: docelowa temperatura wody urządzenia, co godzinę, z ostatnich {d} dni (kolorowe: ostatnie 3 dni).",
    curve_note: "Linie: krzywe wpisane w opcjach integracji. Urządzenie może grzać mocniej (kompensacja termostatu) albo słabiej (tryb eco).",
    no_curve: "Wprowadź wartości swojej krzywej grzewczej w Ustawienia → Urządzenia i usługi → CSNet Home → Konfiguruj, aby narysować krzywe.",
    unit_target: "wartość zadana urządzenia",
    all_good: "Wszystko w porządku",
    to_check: "{n} do sprawdzenia",
    alarms: "Alarmy",
    no_alarm: "brak aktywnych",
    active_alarms: "{n} aktywnych",
    gateway: "Bramka",
    last_seen: "ostatni kontakt {v}",
    central_control: "Sterowanie centralne",
    central_total: "Ustawione na Total",
    central_not_total: "Nie ustawione na Total: polecenia mogą być ignorowane",
    water_pressure: "Ciśnienie wody",
    expected_range: "oczekiwane {a} do {b} bar",
    running: "pracuje",
    idle: "bezczynny",
    software: "Oprogramowanie",
    discharge: "Tłoczenie",
    evaporator: "Parownik",
    gas: "Gaz",
    liquid: "Ciecz",
    expansion_valve: "Zawór rozprężny",
    fan: "Wentylator zewnętrzny",
    current: "Prąd",
    high_pressure: "Wysokie ciśnienie",
    low_pressure: "Niskie ciśnienie",
    title: "Tytuł",
    max_power: "Maksimum wskaźnika (W)",
    days: "Dni historii",
    power_entity: "Czujnik mocy (opcjonalnie)",
    pressure_min: "Najniższe normalne ciśnienie wody (bar, opcjonalnie)",
    pressure_max: "Najwyższe normalne ciśnienie wody (bar, opcjonalnie)",
    temperatures: "Woda, zadana, zewnętrzna i sprężarka",
    activity: "Co pracowało",
    daily_energy: "Energia dzienna",
    power_profile: "Dzisiejsza moc vs typowy dzień",
    energy_signature: "Prognoza · sygnatura energetyczna",
    after_valve: "Za zaworem mieszającym",
    last_3_days: "ostatnie 3 dni",
    before_days: "przed ({d} dni)",
    mixing_note: "Urządzenie przygotowuje wodę dla cieplejszej krzywej; zawór mieszający schładza ją dla drugiego obiegu.",
    outdoor_mean: "Średnia zewnętrzna",
    heat_source: "Ciepło i COP",
    from_csnet: "CSNet",
    from_unit_counter: "licznik pompy",
    option_unit_counter: "Licznik pompy",
    option_both: "CSNet + licznik pompy",
    option_auto: "Automatycznie",
    electricity_source_server: "Elektryczność według zapisów CSNet. Wybierz licznik energii pompy ciepła w ustawieniach integracji, aby korzystać z wartości pomiarowych.",
    now: "Teraz",
    usual_at_this_hour: "Zwykle o tej porze ({d} dni)",
    average_profile: "średni dzień ({d} dni)",
    today_weather: "Dziś (prognoza)",
    tomorrow_weather: "Jutro (prognoza)",
    mean_outdoor: "średnio ~{v} °C",
    no_forecast: "brak dostępnej prognozy",
    no_weather: "brak encji pogodowej",
    average_7_days: "Średnia 7-dniowa",
    per_day: "na dzień",
    per_degree: "Na każdy stopień chłodniej",
    fit_quality: "na dzień (dopasowanie {r} %, {n} dni)",
    not_enough_history: "wymaga co najmniej 7 dni historii",
    base_load: "Obciążenie bazowe (14 dni)",
    base_load_detail: "najniższa moc: pompy i elektronika",
    signature_note: "Dzienne kWh = a + b × średnia temperatura zewnętrzna, z ostatnich {d} dni. To jest szacunek, a nie rzeczywista wartość.",
    cost_today: "Koszt dzisiaj",
    cost_month: "Koszt w tym miesiącu",
    price_used: "cena {v} {c}/kWh",
    price: "Cena energii elektr. za kWh (opcjonalnie)",
    price_entity: "Encja ceny energii elektr. (opcjonalnie)",
    tariff_entity: "Encja bieżącej taryfy, pokazywana na karcie (opcjonalnie)",
    cost_today_entity: "Encja kosztu dzisiaj (opcjonalnie)",
    cost_month_entity: "Encja kosztu w tym miesiącu (opcjonalnie)",
    hours: "Wyświetlane godziny",
    weather_entity: "Encja pogody (opcjonalnie)",
    demand_of: "Zapotrz. {name}",
    needs_meter: "Wymaga wartości zużycia energii: wybierz licznik energii Twojej pompy ciepła w ustawieniach integracji (Ponowna konfiguracja).",
    language: "Język (domyślnie: ustawienie integracji)",
    connection: "Połączenie",
    cloud: "CSNet Manager",
    cloud_link: "Home Assistant",
    unit_link: "Jednostka",
    connected: "Połączono",
    cloud_down: "CSNet Manager niedostępny",
    answer_in: "odpowiedź w {v} s",
    failed_today: "{n} nieudanych odczytów dziś",
    failed_polls_today: "Nieudane odczyty dziś",
    failed_in_a_row: "Nieudane z rzędu",
    answer_time: "Czas odpowiedzi",
    last_data: "Ostatnie dane",
    last_problem: "Ostatni problem",
    none: "brak",
    available: "dostępności",
    unit_contact: "Ostatni kontakt jednostki",
    wifi: "Wi-Fi",
    no_history: "brak historii",
    problem_timeout: "brak odpowiedzi w 10 s",
    problem_dns: "nie znaleziono nazwy (DNS lub internet)",
    problem_no_connection: "brak połączenia (internet lub awaria CSNet)",
    problem_connection_lost: "utracono połączenie",
    problem_http_error: "błąd CSNet",
    problem_error_answer: "CSNet odpowiedział bez odczytów",
    problem_unreadable_answer: "nieczytelna odpowiedź CSNet",
    problem_login_failed: "logowanie nieudane",
    problem_login_rejected: "dane logowania odrzucone",
    problem_login_waiting: "oczekiwanie na ponowne logowanie",
    problem_no_data: "brak odczytów",
    alarm_history: "Alarmy",
    alarms_total: "łącznie {n}",
    filter_all: "Wszystkie",
    filter_unit: "Pompa ciepła",
    filter_connection: "Połączenie",
    no_recent_alarm: "Brak ostatnich alarmów",
    alarms_shown: "ostatnie {n}, zgrupowane",
    updated_at: "zaktualizowano {v}",
    alarm_origin: "Źródło",
    first_time: "Pierwszy",
    last_time: "ostatni",
    occurrences: "Wystąpienia",
    on_devices: "na {n} urządzeniach",
    troubleshooting_sheet: "Karta diagnostyczna {code}",
    open_sheet: "Otwórz",
    no_sheet: "Brak karty diagnostycznej dla tego kodu.",
    ongoing: "trwa",
    alarm_code_n: "Alarm {code}",
    no_alarm_history: "Brak czujnika Historia alarmów lub jest wyłączony.",
    max_items: "Liczba alarmów",
    group_minutes: "Grupuj powtórzenia w ciągu (minut)",
    energy_kpi: "Energia · KPI i porównania",
    kpi_period: "Okres",
    kpi_week: "Tydzień",
    kpi_14d: "14d",
    kpi_30d: "30d",
    kpi_month: "Miesiąc",
    kpi_this_week: "Ten tydzień ({r})",
    kpi_last_days: "Ostatnie {n} dni",
    kpi_metric: "Miara",
    kpi_compare: "Porównaj",
    kpi_use: "Tryb",
    kpi_all: "Wszystko",
    kpi_heating: "Ogrzewanie",
    kpi_cooling: "Chłodzenie",
    kpi_standby: "Czuwanie",
    kpi_use_unknown: "Nieznane użycie",
    kpi_cop_days: "z {n} dni ze znanym ciepłem",
    kpi_cost: "Koszt",
    kpi_combo: "Ciepło + Prąd + COP",
    kpi_cmp_both: "Poprzedni + zeszły rok",
    kpi_cmp_prev: "Poprzedni okres",
    kpi_cmp_yoy: "Zeszły rok",
    kpi_cmp_none: "Bez porównania",
    kpi_free_air: "+{v} kWh z powietrza",
    kpi_cop_avg: "Średni COP",
    kpi_defrosts: "{n} odszr.",
    kpi_vs_prev: "vs poprz.",
    kpi_vs_year: "vs rok temu",
    kpi_no_data: "brak danych {s}",
    kpi_prev_short: "poprz",
    kpi_last_year: "Zeszły rok",
    kpi_prev_week: "Poprzedni tydzień",
    kpi_prev_month: "Poprzedni miesiąc",
    kpi_prev_period: "Poprzedni okres",
    kpi_cur_week: "Bieżący tydzień",
    kpi_cur_month: "Bieżący miesiąc",
    kpi_cur_period: "Bieżący",
    kpi_yoy_hint: "Brak statystyk dla {r}.",
    kpi_split_elec: "Podział energii elektr.",
    kpi_split_heat: "Podział ciepła",
    kpi_daily_details: "Szczegóły dzienne",
    kpi_day: "Dzień",
    kpi_outdoor_short: "Zewn.",
    period: "Domyślny okres",
    defrosts_entity: "Licznik dziennych odszr. (opcjonalnie)",
    kpi_year: "Rok",
    kpi_cur_year: "Bieżący rok",
    kpi_monthly_details: "Szczegóły miesięczne",
  },
  de: {
    heat_pump: "Wärmepumpe",
    water_circuit: "Wasserkreislauf",
    heating_curve: "Heizkurve · Wassertemperatur",
    performance: "Effizienz · COP",
    system_health: "Systemzustand",
    refrigerant: "Kältekreis",
    loading: "Wird geladen…",
    no_integration: "CSNet Home ist nicht eingerichtet, oder dieser Browser hat eine ältere Version geladen: Laden Sie die Seite neu.",
    compressor: "Verdichter",
    outdoor: "Außen",
    water_delta: "Wasser ΔT",
    today: "Heute",
    yesterday: "Gestern",
    this_month: "Dieser Monat",
    last_month: "Letzter Monat",
    electricity: "Strom",
    heat: "Wärme",
    cop: "COP",
    cop_now: "Aktuell",
    compressor_off: "Verdichter aus",
    heat_only: "Ohne Stromwert lässt sich der COP nicht berechnen: Wählen Sie den Stromzähler Ihrer Wärmepumpe in den Einstellungen der Integration (Neu konfigurieren).",
    meter_no_history: "Der Zähler hat für diesen Zeitraum noch keinen Verlauf: Der COP erscheint, sobald der Zähler ihn erfasst hat.",
    heat_produced: "erzeugte Wärme",
    from_air: "{p} % aus der Luft gewonnen",
    heat_electricity: "{h} kWh Wärme · {e} kWh Strom",
    power_estimated: "Leistung aus den Messwerten des Geräts geschätzt",
    power_from: "Leistung von {name}",
    defrost: "Abtauen",
    flow: "Vorlauf",
    return: "Rücklauf",
    target: "Soll",
    outdoor_unit: "Außeneinheit",
    hydro_module: "Inneneinheit",
    circuit: "Kreis {n}",
    hot_water: "Warmwasser",
    tank_heater: "Speicher-Heizstab",
    pool: "Pool",
    mix_valve: "Mischventil",
    setpoint: "Soll {v}",
    demand: "Anforderung",
    pump: "Pumpe {n}",
    backup_heater: "Zusatzheizung",
    boiler: "Heizkessel",
    flow_rate: "{v} m³/h",
    pressure: "{v} bar",
    water_target_now: "Aktuell angeforderte Wassertemperatur",
    for_outdoor: "bei {v} außen (Mittel)",
    curve_of: "Kurve {name}",
    actual_flow: "Ist-Vorlauf",
    history_note: "Punkte: Wassersollwert des Geräts, stündlich, über die letzten {d} Tage (farbig: letzte 3 Tage).",
    curve_note: "Linien: die in den Integrationsoptionen eingegebenen Kurven. Das Gerät kann wärmer (Raumkompensation) oder kühler (Eco) fahren.",
    no_curve: "Geben Sie Ihre Heizkurvenwerte unter Einstellungen → Geräte & Dienste → CSNet Home → Konfigurieren ein, um die Kurven zu zeichnen.",
    unit_target: "Gerätesollwert",
    all_good: "Alles in Ordnung",
    to_check: "{n} zu prüfen",
    alarms: "Alarme",
    no_alarm: "keiner aktiv",
    active_alarms: "{n} aktiv",
    gateway: "Gateway",
    last_seen: "letzter Kontakt {v}",
    central_control: "Zentralsteuerung",
    central_total: "Auf Total gestellt",
    central_not_total: "Nicht auf Total: Befehle werden eventuell ignoriert",
    water_pressure: "Wasserdruck",
    expected_range: "erwartet {a} bis {b} bar",
    running: "in Betrieb",
    idle: "bereit",
    software: "Software",
    discharge: "Heißgas",
    evaporator: "Verdampfer",
    gas: "Gas",
    liquid: "Flüssigkeit",
    expansion_valve: "Expansionsventil",
    fan: "Außenventilator",
    current: "Strom",
    high_pressure: "Hochdruck",
    low_pressure: "Niederdruck",
    title: "Titel",
    max_power: "Skalenmaximum (W)",
    days: "Tage Verlauf",
    power_entity: "Leistungssensor (optional)",
    pressure_min: "Niedrigster normaler Wasserdruck (bar, optional)",
    pressure_max: "Höchster normaler Wasserdruck (bar, optional)",
    temperatures: "Wasser, Soll, Außen und Verdichter",
    activity: "Was lief",
    daily_energy: "Energie pro Tag",
    power_profile: "Leistung heute vs. üblicher Tag",
    energy_signature: "Prognose · Energiesignatur",
    after_valve: "Nach dem Mischventil",
    last_3_days: "letzte 3 Tage",
    before_days: "davor ({d} Tage)",
    mixing_note: "Das Gerät erzeugt Wasser für die wärmere Kurve; das Mischventil kühlt es für den anderen Kreis herunter.",
    outdoor_mean: "Mittlere Außentemperatur",
    heat_source: "Wärme und COP",
    from_csnet: "CSNet",
    from_unit_counter: "Gerätezähler",
    option_unit_counter: "Gerätezähler",
    option_both: "CSNet + Gerätezähler",
    option_auto: "Automatisch",
    electricity_source_server: "Strom, wie CSNet ihn erfasst. Wählen Sie den Stromzähler Ihrer Wärmepumpe in den Einstellungen der Integration für gemessene Werte.",
    now: "Jetzt",
    usual_at_this_hour: "Üblich zu dieser Stunde ({d} Tage)",
    average_profile: "Durchschnittstag ({d} Tage)",
    today_weather: "Heute (Prognose)",
    tomorrow_weather: "Morgen (Prognose)",
    mean_outdoor: "~{v} °C im Mittel",
    no_forecast: "keine Prognose verfügbar",
    no_weather: "keine Wetterentität",
    average_7_days: "7-Tage-Mittel",
    per_day: "pro Tag",
    per_degree: "Pro Grad kälter",
    fit_quality: "pro Tag (Anpassung {r} %, {n} Tage)",
    not_enough_history: "benötigt mindestens 7 Tage Verlauf",
    base_load: "Grundlast (14 Tage)",
    base_load_detail: "niedrigste Leistung: Pumpen und Elektronik",
    signature_note: "kWh pro Tag = a + b × mittlere Außentemperatur, über die letzten {d} Tage. Eine Schätzung, kein Versprechen.",
    cost_today: "Kosten heute",
    cost_month: "Kosten diesen Monat",
    price_used: "Preis {v} {c}/kWh",
    price: "Strompreis pro kWh (optional)",
    price_entity: "Strompreis-Entität (optional)",
    tariff_entity: "Entität des aktuellen Tarifs, auf der Karte angezeigt (optional)",
    cost_today_entity: "Entität der heutigen Kosten (optional)",
    cost_month_entity: "Entität der Kosten dieses Monats (optional)",
    hours: "Angezeigte Stunden",
    weather_entity: "Wetterentität (optional)",
    demand_of: "Anforderung {name}",
    needs_meter: "Benötigt einen Stromwert: Wählen Sie den Stromzähler Ihrer Wärmepumpe in den Einstellungen der Integration (Neu konfigurieren).",
    language: "Sprache (Standard: Einstellung der Integration)",
    connection: "Verbindung",
    cloud: "CSNet Manager",
    cloud_link: "Home Assistant",
    unit_link: "Gerät",
    connected: "Verbunden",
    cloud_down: "CSNet Manager nicht erreichbar",
    answer_in: "Antwort in {v} s",
    failed_today: "{n} fehlgeschlagene Abfragen heute",
    failed_polls_today: "Fehlgeschlagene Abfragen heute",
    failed_in_a_row: "Fehlschläge in Folge",
    answer_time: "Antwortzeit",
    last_data: "Letzte Daten",
    last_problem: "Letztes Problem",
    none: "keine",
    available: "verfügbar",
    unit_contact: "Letzter Kontakt des Geräts",
    wifi: "WLAN",
    no_history: "noch kein Verlauf",
    problem_timeout: "keine Antwort innerhalb von 10 s",
    problem_dns: "Namensauflösung fehlgeschlagen (DNS oder Internet)",
    problem_no_connection: "keine Verbindung (Internet oder CSNet ausgefallen)",
    problem_connection_lost: "Verbindung verloren",
    problem_http_error: "Fehler von CSNet",
    problem_error_answer: "CSNet hat ohne Messwerte geantwortet",
    problem_unreadable_answer: "unlesbare Antwort von CSNet",
    problem_login_failed: "Anmeldung fehlgeschlagen",
    problem_login_rejected: "Zugangsdaten abgelehnt",
    problem_login_waiting: "wartet auf erneute Anmeldung",
    problem_no_data: "keine Messwerte",
    alarm_history: "Alarme",
    alarms_total: "{n} insgesamt",
    filter_all: "Alle",
    filter_unit: "Wärmepumpe",
    filter_connection: "Verbindung",
    no_recent_alarm: "Kein aktueller Alarm",
    alarms_shown: "letzte {n}, gruppiert",
    updated_at: "aktualisiert {v}",
    alarm_origin: "Herkunft",
    first_time: "Erstmals",
    last_time: "zuletzt",
    occurrences: "Vorkommen",
    on_devices: "auf {n} Geräten",
    troubleshooting_sheet: "Störungsblatt {code}",
    open_sheet: "Öffnen",
    no_sheet: "Kein Störungsblatt für diesen Code.",
    ongoing: "andauernd",
    alarm_code_n: "Alarm {code}",
    no_alarm_history: "Der Sensor für den Alarmverlauf fehlt oder ist deaktiviert.",
    max_items: "Angezeigte Alarme",
    group_minutes: "Wiederholungen gruppieren innerhalb von (Minuten)",
    energy_kpi: "Energie · KPIs & Vergleiche",
    kpi_period: "Zeitraum",
    kpi_week: "Woche",
    kpi_14d: "14T",
    kpi_30d: "30T",
    kpi_month: "Monat",
    kpi_this_week: "Diese Woche ({r})",
    kpi_last_days: "Letzte {n} Tage",
    kpi_metric: "Messwert",
    kpi_compare: "Vergleich",
    kpi_use: "Nutzung",
    kpi_all: "Alle",
    kpi_heating: "Heizen",
    kpi_cooling: "Kühlen",
    kpi_standby: "Standby",
    kpi_use_unknown: "Nutzung unbekannt",
    kpi_cop_days: "über die {n} Tage mit bekannter Wärme",
    kpi_cost: "Kosten",
    kpi_combo: "Wärme + Strom + COP",
    kpi_cmp_both: "Vorperiode + Vorjahr",
    kpi_cmp_prev: "Vorperiode",
    kpi_cmp_yoy: "Vorjahr",
    kpi_cmp_none: "Kein Vergleich",
    kpi_free_air: "+{v} kWh aus der Luft",
    kpi_cop_avg: "Ø COP",
    kpi_defrosts: "{n} Abtauungen",
    kpi_vs_prev: "vs Vorp.",
    kpi_vs_year: "vs Vorjahr",
    kpi_no_data: "keine Daten {s}",
    kpi_prev_short: "Vorp.",
    kpi_last_year: "Vorjahr",
    kpi_prev_week: "Vorwoche",
    kpi_prev_month: "Vormonat",
    kpi_prev_period: "Vorperiode",
    kpi_cur_week: "Aktuelle Woche",
    kpi_cur_month: "Aktueller Monat",
    kpi_cur_period: "Aktuell",
    kpi_yoy_hint: "Noch keine Statistik für {r} vorhanden.",
    kpi_split_elec: "Stromverteilung",
    kpi_split_heat: "Wärmeverteilung",
    kpi_daily_details: "Tagesdetails",
    kpi_day: "Tag",
    kpi_outdoor_short: "Außen",
    period: "Standardzeitraum",
    defrosts_entity: "Tägliche Abtauungen-Entität (optional)",
    kpi_year: "Jahr",
    kpi_cur_year: "Aktuelles Jahr",
    kpi_monthly_details: "Monatsdetails",
  },
  it: {
    heat_pump: "Pompa di calore",
    water_circuit: "Circuito idraulico",
    heating_curve: "Curva climatica · temperatura di mandata",
    performance: "Rendimento · COP",
    system_health: "Stato del sistema",
    refrigerant: "Circuito frigorifero",
    loading: "Caricamento…",
    no_integration: "CSNet Home non è configurato, oppure questo browser ha caricato una versione precedente: ricarica la pagina.",
    compressor: "Compressore",
    outdoor: "Esterno",
    water_delta: "ΔT acqua",
    today: "Oggi",
    yesterday: "Ieri",
    this_month: "Questo mese",
    last_month: "Mese scorso",
    electricity: "Elettricità",
    heat: "Calore",
    cop: "COP",
    cop_now: "In questo momento",
    compressor_off: "compressore fermo",
    heat_only: "Senza un dato di elettricità il COP non può essere calcolato: scegli il contatore elettrico della pompa di calore nelle impostazioni dell'integrazione (Riconfigura).",
    meter_no_history: "Il contatore non ha ancora una cronologia per questo periodo: il suo COP compare quando il contatore lo avrà conteggiato.",
    heat_produced: "calore prodotto",
    from_air: "{p} % preso dall'aria",
    heat_electricity: "{h} kWh di calore · {e} kWh di elettricità",
    power_estimated: "Potenza stimata dai dati dell'unità",
    power_from: "Potenza da {name}",
    defrost: "Sbrinamento",
    flow: "Mandata",
    return: "Ritorno",
    target: "Obiettivo",
    outdoor_unit: "Unità esterna",
    hydro_module: "Unità interna",
    circuit: "Circuito {n}",
    hot_water: "Acqua calda sanitaria",
    tank_heater: "Resistenza elettrica bollitore",
    pool: "Piscina",
    mix_valve: "Valvola miscelatrice",
    setpoint: "imp. {v}",
    demand: "richiesta",
    pump: "Pompa {n}",
    backup_heater: "Resistenza elettrica di integrazione",
    boiler: "Caldaia",
    flow_rate: "{v} m³/h",
    pressure: "{v} bar",
    water_target_now: "Acqua richiesta ora",
    for_outdoor: "per {v} all'esterno (media)",
    curve_of: "Curva {name}",
    actual_flow: "Mandata effettiva",
    history_note: "Punti: la temperatura di mandata richiesta dall'unità, ogni ora, negli ultimi {d} giorni (colorati: ultimi 3 giorni).",
    curve_note: "Linee: le curve inserite nelle opzioni dell'integrazione. L'unità può lavorare più calda (compensazione ambiente) o più fredda (eco).",
    no_curve: "Inserisci i valori della curva climatica in Impostazioni → Dispositivi e servizi → CSNet Home → Configura per disegnare le curve.",
    unit_target: "obiettivo dell'unità",
    all_good: "Tutto ok",
    to_check: "{n} da controllare",
    alarms: "Allarmi",
    no_alarm: "nessuno attivo",
    active_alarms: "{n} attivi",
    gateway: "Gateway",
    last_seen: "ultimo contatto {v}",
    central_control: "Controllo centralizzato",
    central_total: "Impostato su Total",
    central_not_total: "Non su Total: i comandi potrebbero essere ignorati",
    water_pressure: "Pressione acqua",
    expected_range: "previsto da {a} a {b} bar",
    running: "in funzione",
    idle: "inattivo",
    software: "Software",
    discharge: "Scarico",
    evaporator: "Evaporatore",
    gas: "Gas",
    liquid: "Liquido",
    expansion_valve: "Valvola di espansione",
    fan: "Ventilatore esterno",
    current: "Corrente",
    high_pressure: "Alta pressione",
    low_pressure: "Bassa pressione",
    title: "Titolo",
    max_power: "Massimo dell'indicatore (W)",
    days: "Giorni di cronologia",
    power_entity: "Sensore di potenza (facoltativo)",
    pressure_min: "Pressione acqua minima normale (bar, facoltativo)",
    pressure_max: "Pressione acqua massima normale (bar, facoltativo)",
    temperatures: "Acqua, obiettivo, esterno e compressore",
    activity: "Cosa ha funzionato",
    daily_energy: "Energia al giorno",
    power_profile: "Potenza oggi rispetto a un giorno tipico",
    energy_signature: "Previsione · firma energetica",
    after_valve: "Dopo la valvola miscelatrice",
    last_3_days: "ultimi 3 giorni",
    before_days: "prima ({d} giorni)",
    mixing_note: "L'unità produce l'acqua per la curva più calda; la valvola miscelatrice la raffredda per l'altro circuito.",
    outdoor_mean: "Media esterna",
    heat_source: "Calore e COP",
    from_csnet: "CSNet",
    from_unit_counter: "contatore unità",
    option_unit_counter: "Contatore unità",
    option_both: "CSNet + contatore unità",
    option_auto: "Auto",
    electricity_source_server: "Elettricità come la registra CSNet. Scegli il contatore elettrico della pompa di calore nelle impostazioni dell'integrazione per avere valori misurati.",
    now: "Ora",
    usual_at_this_hour: "Abituale a quest'ora ({d} giorni)",
    average_profile: "giorno medio ({d} giorni)",
    today_weather: "Oggi (previsione)",
    tomorrow_weather: "Domani (previsione)",
    mean_outdoor: "~{v} °C di media",
    no_forecast: "nessuna previsione disponibile",
    no_weather: "nessuna entità meteo",
    average_7_days: "Media di 7 giorni",
    per_day: "al giorno",
    per_degree: "Per ogni grado in meno",
    fit_quality: "al giorno (adattamento {r} %, {n} giorni)",
    not_enough_history: "servono almeno 7 giorni di cronologia",
    base_load: "Carico di base (14 giorni)",
    base_load_detail: "potenza minima: pompe ed elettronica",
    signature_note: "kWh giornalieri = a + b × temperatura esterna media, negli ultimi {d} giorni. Una stima, non una promessa.",
    cost_today: "Costo oggi",
    cost_month: "Costo questo mese",
    price_used: "prezzo {v} {c}/kWh",
    price: "Prezzo dell'elettricità per kWh (facoltativo)",
    price_entity: "Entità del prezzo dell'elettricità (facoltativa)",
    tariff_entity: "Entità della tariffa attuale, mostrata sulla scheda (facoltativa)",
    cost_today_entity: "Entità del costo di oggi (facoltativa)",
    cost_month_entity: "Entità del costo di questo mese (facoltativa)",
    hours: "Ore mostrate",
    weather_entity: "Entità meteo (facoltativa)",
    demand_of: "Richiesta {name}",
    needs_meter: "Serve un dato di elettricità: scegli il contatore elettrico della pompa di calore nelle impostazioni dell'integrazione (Riconfigura).",
    language: "Lingua (predefinita: l'impostazione dell'integrazione)",
    connection: "Connessione",
    cloud: "CSNet Manager",
    cloud_link: "Home Assistant",
    unit_link: "Unità",
    connected: "Connesso",
    cloud_down: "CSNet Manager non raggiungibile",
    answer_in: "risposta in {v} s",
    failed_today: "{n} interrogazioni fallite oggi",
    failed_polls_today: "Interrogazioni fallite oggi",
    failed_in_a_row: "Fallite di seguito",
    answer_time: "Tempo di risposta",
    last_data: "Ultimi dati",
    last_problem: "Ultimo problema",
    none: "nessuno",
    available: "disponibile",
    unit_contact: "Ultimo contatto dell'unità",
    wifi: "Wi-Fi",
    no_history: "ancora nessuna cronologia",
    problem_timeout: "nessuna risposta entro 10 s",
    problem_dns: "risoluzione del nome non riuscita (DNS o Internet)",
    problem_no_connection: "nessuna connessione (Internet o CSNet non disponibile)",
    problem_connection_lost: "connessione persa",
    problem_http_error: "errore da CSNet",
    problem_error_answer: "CSNet ha risposto senza i dati",
    problem_unreadable_answer: "risposta illeggibile da CSNet",
    problem_login_failed: "accesso non riuscito",
    problem_login_rejected: "credenziali rifiutate",
    problem_login_waiting: "in attesa di un nuovo accesso",
    problem_no_data: "nessun dato",
    alarm_history: "Allarmi",
    alarms_total: "{n} in totale",
    filter_all: "Tutti",
    filter_unit: "Pompa di calore",
    filter_connection: "Connessione",
    no_recent_alarm: "Nessun allarme recente",
    alarms_shown: "ultimi {n}, raggruppati",
    updated_at: "aggiornato {v}",
    alarm_origin: "Origine",
    first_time: "Primo",
    last_time: "ultimo",
    occurrences: "Occorrenze",
    on_devices: "su {n} dispositivi",
    troubleshooting_sheet: "Scheda di risoluzione dei problemi {code}",
    open_sheet: "Apri",
    no_sheet: "Nessuna scheda di risoluzione dei problemi per questo codice.",
    ongoing: "in corso",
    alarm_code_n: "Allarme {code}",
    no_alarm_history: "Il sensore Cronologia allarmi è mancante o disabilitato.",
    max_items: "Allarmi mostrati",
    group_minutes: "Raggruppa le ripetizioni entro (minuti)",
    energy_kpi: "Energia · KPI e confronti",
    kpi_period: "Periodo",
    kpi_week: "Settimana",
    kpi_14d: "14g",
    kpi_30d: "30g",
    kpi_month: "Mese",
    kpi_this_week: "Questa settimana ({r})",
    kpi_last_days: "Ultimi {n} giorni",
    kpi_metric: "Metrica",
    kpi_compare: "Confronto",
    kpi_use: "Uso",
    kpi_all: "Tutto",
    kpi_heating: "Riscaldamento",
    kpi_cooling: "Raffrescamento",
    kpi_standby: "Standby",
    kpi_use_unknown: "Uso sconosciuto",
    kpi_cop_days: "sui {n} giorni con calore noto",
    kpi_cost: "Costo",
    kpi_combo: "Calore + Elettr. + COP",
    kpi_cmp_both: "Precedente + anno scorso",
    kpi_cmp_prev: "Periodo precedente",
    kpi_cmp_yoy: "Anno scorso",
    kpi_cmp_none: "Nessun confronto",
    kpi_free_air: "+{v} kWh gratis dall'aria",
    kpi_cop_avg: "COP medio",
    kpi_defrosts: "{n} sbrinamenti",
    kpi_vs_prev: "vs prec.",
    kpi_vs_year: "vs anno scorso",
    kpi_no_data: "nessun dato {s}",
    kpi_prev_short: "prec",
    kpi_last_year: "Anno scorso",
    kpi_prev_week: "Settimana prec.",
    kpi_prev_month: "Mese prec.",
    kpi_prev_period: "Periodo prec.",
    kpi_cur_week: "Settimana corrente",
    kpi_cur_month: "Mese corrente",
    kpi_cur_period: "Attuale",
    kpi_yoy_hint: "Nessuna statistica per {r}; apparirà appena disponibile lo storico.",
    kpi_split_elec: "Ripartizione elettricità",
    kpi_split_heat: "Ripartizione calore",
    kpi_daily_details: "Dettagli giornalieri",
    kpi_day: "Giorno",
    kpi_outdoor_short: "Est.",
    period: "Periodo predefinito",
    defrosts_entity: "Entità sbrinamenti giornalieri (opzionale)",
    kpi_year: "Anno",
    kpi_cur_year: "Anno corrente",
    kpi_monthly_details: "Dettagli mensili",
  },
  nl: {
    heat_pump: "Warmtepomp",
    water_circuit: "Watercircuit",
    heating_curve: "Stooklijn · watertemperatuur",
    performance: "Prestaties · COP",
    system_health: "Systeemstatus",
    refrigerant: "Koudemiddelcircuit",
    loading: "Laden…",
    no_integration: "CSNet Home is niet ingesteld, of deze browser heeft een oudere versie geladen: laad de pagina opnieuw.",
    compressor: "Compressor",
    outdoor: "Buiten",
    water_delta: "Water ΔT",
    today: "Vandaag",
    yesterday: "Gisteren",
    this_month: "Deze maand",
    last_month: "Vorige maand",
    electricity: "Elektriciteit",
    heat: "Warmte",
    cop: "COP",
    cop_now: "Op dit moment",
    compressor_off: "compressor gestopt",
    heat_only: "Zonder elektriciteitsgegevens kan de COP niet worden berekend: kies de elektriciteitsmeter van je warmtepomp in de instellingen van de integratie (Opnieuw configureren).",
    meter_no_history: "De meter heeft nog geen geschiedenis voor deze periode: de COP verschijnt zodra de meter die heeft geteld.",
    heat_produced: "geproduceerde warmte",
    from_air: "{p} % uit de lucht gehaald",
    heat_electricity: "{h} kWh warmte · {e} kWh elektriciteit",
    power_estimated: "Vermogen geschat uit de meetwaarden van de unit",
    power_from: "Vermogen van {name}",
    defrost: "Ontdooien",
    flow: "Aanvoer",
    return: "Retour",
    target: "Doel",
    outdoor_unit: "Buitenunit",
    hydro_module: "Binnenunit",
    circuit: "Circuit {n}",
    hot_water: "Warm tapwater",
    tank_heater: "Elektrisch element boiler",
    pool: "Zwembad",
    mix_valve: "Mengklep",
    setpoint: "ingesteld {v}",
    demand: "vraag",
    pump: "Pomp {n}",
    backup_heater: "Elektrisch bijverwarmingselement",
    boiler: "Ketel",
    flow_rate: "{v} m³/h",
    pressure: "{v} bar",
    water_target_now: "Gevraagde watertemperatuur",
    for_outdoor: "bij {v} buiten (gemiddeld)",
    curve_of: "Stooklijn {name}",
    actual_flow: "Werkelijke aanvoer",
    history_note: "Punten: de waterdoeltemperatuur van de unit, per uur, over de laatste {d} dagen (gekleurd: laatste 3 dagen).",
    curve_note: "Lijnen: de stooklijnen ingevoerd in de opties van de integratie. De unit kan warmer (ruimtecompensatie) of koeler (eco) draaien.",
    no_curve: "Voer de waarden van je stooklijn in via Instellingen → Apparaten & diensten → CSNet Home → Configureren om de lijnen te tekenen.",
    unit_target: "doel unit",
    all_good: "Alles in orde",
    to_check: "{n} te controleren",
    alarms: "Alarmen",
    no_alarm: "geen actief",
    active_alarms: "{n} actief",
    gateway: "Gateway",
    last_seen: "laatste contact {v}",
    central_control: "Centrale besturing",
    central_total: "Ingesteld op Total",
    central_not_total: "Niet op Total: opdrachten worden mogelijk genegeerd",
    water_pressure: "Waterdruk",
    expected_range: "verwacht {a} tot {b} bar",
    running: "in bedrijf",
    idle: "stand-by",
    software: "Software",
    discharge: "Persgas",
    evaporator: "Verdamper",
    gas: "Gas",
    liquid: "Vloeistof",
    expansion_valve: "Expansieventiel",
    fan: "Ventilator buitenunit",
    current: "Stroom",
    high_pressure: "Hoge druk",
    low_pressure: "Lage druk",
    title: "Titel",
    max_power: "Maximum van de meter (W)",
    days: "Dagen geschiedenis",
    power_entity: "Vermogenssensor (optioneel)",
    pressure_min: "Laagste normale waterdruk (bar, optioneel)",
    pressure_max: "Hoogste normale waterdruk (bar, optioneel)",
    temperatures: "Water, doel, buiten en compressor",
    activity: "Wat er draaide",
    daily_energy: "Energie per dag",
    power_profile: "Vermogen vandaag vs een gewone dag",
    energy_signature: "Prognose · energiesignatuur",
    after_valve: "Na de mengklep",
    last_3_days: "laatste 3 dagen",
    before_days: "daarvoor ({d} dagen)",
    mixing_note: "De unit maakt water voor de warmste stooklijn; de mengklep koelt het af voor het andere circuit.",
    outdoor_mean: "Gemiddeld buiten",
    heat_source: "Warmte en COP",
    from_csnet: "CSNet",
    from_unit_counter: "teller unit",
    option_unit_counter: "Teller unit",
    option_both: "CSNet + teller unit",
    option_auto: "Auto",
    electricity_source_server: "Elektriciteit zoals CSNet die registreert. Kies de elektriciteitsmeter van je warmtepomp in de instellingen van de integratie voor gemeten waarden.",
    now: "Nu",
    usual_at_this_hour: "Gewoonlijk op dit uur ({d} dagen)",
    average_profile: "gemiddelde dag ({d} dagen)",
    today_weather: "Vandaag (verwachting)",
    tomorrow_weather: "Morgen (verwachting)",
    mean_outdoor: "~{v} °C gemiddeld",
    no_forecast: "geen weersverwachting beschikbaar",
    no_weather: "geen weerentiteit",
    average_7_days: "Gemiddelde over 7 dagen",
    per_day: "per dag",
    per_degree: "Per graad kouder",
    fit_quality: "per dag (fit {r} %, {n} dagen)",
    not_enough_history: "minstens 7 dagen geschiedenis nodig",
    base_load: "Basislast (14 dagen)",
    base_load_detail: "laagste vermogen: pompen en elektronica",
    signature_note: "kWh per dag = a + b × gemiddelde buitentemperatuur, over de laatste {d} dagen. Een schatting, geen belofte.",
    cost_today: "Kosten vandaag",
    cost_month: "Kosten deze maand",
    price_used: "prijs {v} {c}/kWh",
    price: "Elektriciteitsprijs per kWh (optioneel)",
    price_entity: "Entiteit elektriciteitsprijs (optioneel)",
    tariff_entity: "Entiteit van het huidige tarief, getoond op de kaart (optioneel)",
    cost_today_entity: "Entiteit kosten vandaag (optioneel)",
    cost_month_entity: "Entiteit kosten deze maand (optioneel)",
    hours: "Getoonde uren",
    weather_entity: "Weerentiteit (optioneel)",
    demand_of: "Vraag {name}",
    needs_meter: "Elektriciteitsgegevens nodig: kies de elektriciteitsmeter van je warmtepomp in de instellingen van de integratie (Opnieuw configureren).",
    language: "Taal (standaard: de instelling van de integratie)",
    connection: "Verbinding",
    cloud: "CSNet Manager",
    cloud_link: "Home Assistant",
    unit_link: "Unit",
    connected: "Verbonden",
    cloud_down: "CSNet Manager onbereikbaar",
    answer_in: "antwoord in {v} s",
    failed_today: "{n} mislukte opvragingen vandaag",
    failed_polls_today: "Mislukte opvragingen vandaag",
    failed_in_a_row: "Mislukt achter elkaar",
    answer_time: "Antwoordtijd",
    last_data: "Laatste gegevens",
    last_problem: "Laatste probleem",
    none: "geen",
    available: "beschikbaar",
    unit_contact: "Laatste contact unit",
    wifi: "Wi-Fi",
    no_history: "nog geen geschiedenis",
    problem_timeout: "geen antwoord binnen 10 s",
    problem_dns: "naam opzoeken mislukt (DNS of internet)",
    problem_no_connection: "geen verbinding (internet of CSNet onbereikbaar)",
    problem_connection_lost: "verbinding verbroken",
    problem_http_error: "fout van CSNet",
    problem_error_answer: "CSNet antwoordde zonder meetwaarden",
    problem_unreadable_answer: "onleesbaar antwoord van CSNet",
    problem_login_failed: "aanmelden mislukt",
    problem_login_rejected: "inloggegevens geweigerd",
    problem_login_waiting: "wacht om opnieuw aan te melden",
    problem_no_data: "geen meetwaarden",
    alarm_history: "Alarmen",
    alarms_total: "{n} in totaal",
    filter_all: "Alle",
    filter_unit: "Warmtepomp",
    filter_connection: "Verbinding",
    no_recent_alarm: "Geen recent alarm",
    alarms_shown: "laatste {n}, gegroepeerd",
    updated_at: "bijgewerkt {v}",
    alarm_origin: "Herkomst",
    first_time: "Eerste",
    last_time: "laatste",
    occurrences: "Aantal keer",
    on_devices: "op {n} apparaten",
    troubleshooting_sheet: "Storingsblad {code}",
    open_sheet: "Openen",
    no_sheet: "Geen storingsblad voor deze code.",
    ongoing: "actief",
    alarm_code_n: "Alarm {code}",
    no_alarm_history: "De sensor Alarmgeschiedenis ontbreekt of is uitgeschakeld.",
    max_items: "Getoonde alarmen",
    group_minutes: "Herhalingen groeperen binnen (minuten)",
    energy_kpi: "Energie · KPI's & vergelijking",
    kpi_period: "Periode",
    kpi_week: "Week",
    kpi_14d: "14d",
    kpi_30d: "30d",
    kpi_month: "Maand",
    kpi_this_week: "Deze week ({r})",
    kpi_last_days: "Laatste {n} dagen",
    kpi_metric: "Statistiek",
    kpi_compare: "Vergelijk",
    kpi_use: "Gebruik",
    kpi_all: "Alles",
    kpi_heating: "Verwarming",
    kpi_cooling: "Koeling",
    kpi_standby: "Stand-by",
    kpi_use_unknown: "Gebruik onbekend",
    kpi_cop_days: "over de {n} dagen met bekende warmte",
    kpi_cost: "Kosten",
    kpi_combo: "Warmte + Elektra + COP",
    kpi_cmp_both: "Vorige + vorig jaar",
    kpi_cmp_prev: "Vorige periode",
    kpi_cmp_yoy: "Vorig jaar",
    kpi_cmp_none: "Geen vergelijking",
    kpi_free_air: "+{v} kWh gratis uit lucht",
    kpi_cop_avg: "Gem. COP",
    kpi_defrosts: "{n} ontdooiingen",
    kpi_vs_prev: "vs vor.",
    kpi_vs_year: "vs vorig jaar",
    kpi_no_data: "geen data {s}",
    kpi_prev_short: "vor.",
    kpi_last_year: "Vorig jaar",
    kpi_prev_week: "Vorige week",
    kpi_prev_month: "Vorige maand",
    kpi_prev_period: "Vorige periode",
    kpi_cur_week: "Deze week",
    kpi_cur_month: "Deze maand",
    kpi_cur_period: "Huidig",
    kpi_yoy_hint: "Nog geen statistieken voor {r}.",
    kpi_split_elec: "Verdeling elektriciteit",
    kpi_split_heat: "Verdeling warmte",
    kpi_daily_details: "Dagelijkse details",
    kpi_day: "Dag",
    kpi_outdoor_short: "Buiten",
    period: "Standaardperiode",
    defrosts_entity: "Dagelijkse ontdooiingen-entiteit (optioneel)",
    kpi_year: "Jaar",
    kpi_cur_year: "Huidig jaar",
    kpi_monthly_details: "Maandelijkse details",
  },
  pt: {
    heat_pump: "Bomba de calor",
    water_circuit: "Circuito de água",
    heating_curve: "Curva climática · temperatura de ida",
    performance: "Rendimento · COP",
    system_health: "Estado do sistema",
    refrigerant: "Circuito frigorífico",
    loading: "A carregar…",
    no_integration: "O CSNet Home não está configurado, ou este navegador carregou uma versão antiga: recarregue a página.",
    compressor: "Compressor",
    outdoor: "Exterior",
    water_delta: "ΔT da água",
    today: "Hoje",
    yesterday: "Ontem",
    this_month: "Este mês",
    last_month: "Mês passado",
    electricity: "Eletricidade",
    heat: "Calor",
    cop: "COP",
    cop_now: "Agora mesmo",
    compressor_off: "compressor parado",
    heat_only: "Sem um valor de eletricidade não é possível calcular o COP: escolha o contador de eletricidade da sua bomba de calor nas definições da integração (Reconfigurar).",
    meter_no_history: "O contador ainda não tem histórico para este período: o COP aparece quando o contador o tiver contado.",
    heat_produced: "calor produzido",
    from_air: "{p} % retirado do ar",
    heat_electricity: "{h} kWh de calor · {e} kWh de eletricidade",
    power_estimated: "Potência estimada a partir das leituras da unidade",
    power_from: "Potência de {name}",
    defrost: "Descongelação",
    flow: "Ida",
    return: "Retorno",
    target: "Pedida",
    outdoor_unit: "Unidade exterior",
    hydro_module: "Unidade interior",
    circuit: "Circuito {n}",
    hot_water: "Água quente",
    tank_heater: "Resistência elétrica do depósito",
    pool: "Piscina",
    mix_valve: "Válvula misturadora",
    setpoint: "pedida {v}",
    demand: "pedido",
    pump: "Bomba {n}",
    backup_heater: "Resistência elétrica de apoio",
    boiler: "Caldeira",
    flow_rate: "{v} m³/h",
    pressure: "{v} bar",
    water_target_now: "Água pedida agora",
    for_outdoor: "para {v} no exterior (média)",
    curve_of: "Curva {name}",
    actual_flow: "Ida real",
    history_note: "Pontos: a temperatura da água pedida pela unidade, de hora a hora, nos últimos {d} dias (a cores: últimos 3 dias).",
    curve_note: "Linhas: as curvas introduzidas nas opções da integração. A unidade pode funcionar mais quente (compensação ambiente) ou mais fria (eco).",
    no_curve: "Introduza os valores da sua curva climática em Definições → Dispositivos e serviços → CSNet Home → Configurar para desenhar as curvas.",
    unit_target: "pedido da unidade",
    all_good: "Tudo bem",
    to_check: "{n} a verificar",
    alarms: "Alarmes",
    no_alarm: "nenhum ativo",
    active_alarms: "{n} ativos",
    gateway: "Gateway",
    last_seen: "último contacto {v}",
    central_control: "Controlo central",
    central_total: "Definido como Total",
    central_not_total: "Não está em Total: os comandos podem ser ignorados",
    water_pressure: "Pressão da água",
    expected_range: "esperado de {a} a {b} bar",
    running: "em funcionamento",
    idle: "parado",
    software: "Software",
    discharge: "Descarga",
    evaporator: "Evaporador",
    gas: "Gás",
    liquid: "Líquido",
    expansion_valve: "Válvula de expansão",
    fan: "Ventilador exterior",
    current: "Corrente",
    high_pressure: "Alta pressão",
    low_pressure: "Baixa pressão",
    title: "Título",
    max_power: "Máximo do indicador (W)",
    days: "Dias de histórico",
    power_entity: "Sensor de potência (opcional)",
    pressure_min: "Pressão da água normal mínima (bar, opcional)",
    pressure_max: "Pressão da água normal máxima (bar, opcional)",
    temperatures: "Água, temperatura pedida, exterior e compressor",
    activity: "O que funcionou",
    daily_energy: "Energia por dia",
    power_profile: "Potência hoje vs o dia habitual",
    energy_signature: "Previsão · assinatura energética",
    after_valve: "Depois da válvula misturadora",
    last_3_days: "últimos 3 dias",
    before_days: "antes ({d} dias)",
    mixing_note: "A unidade produz a água para a curva mais quente; a válvula misturadora arrefece-a para o outro circuito.",
    outdoor_mean: "Média exterior",
    heat_source: "Calor e COP",
    from_csnet: "CSNet",
    from_unit_counter: "contador da unidade",
    option_unit_counter: "Contador da unidade",
    option_both: "CSNet + contador da unidade",
    option_auto: "Automático",
    electricity_source_server: "Eletricidade tal como o CSNet a regista. Escolha o contador de eletricidade da sua bomba de calor nas definições da integração para obter valores medidos.",
    now: "Agora",
    usual_at_this_hour: "Habitual a esta hora ({d} dias)",
    average_profile: "dia médio ({d} dias)",
    today_weather: "Hoje (previsão)",
    tomorrow_weather: "Amanhã (previsão)",
    mean_outdoor: "~{v} °C de média",
    no_forecast: "sem previsão disponível",
    no_weather: "sem entidade meteorológica",
    average_7_days: "Média de 7 dias",
    per_day: "por dia",
    per_degree: "Por cada grau a menos",
    fit_quality: "por dia (ajuste {r} %, {n} dias)",
    not_enough_history: "precisa de pelo menos 7 dias de histórico",
    base_load: "Carga de base (14 dias)",
    base_load_detail: "potência mínima: bombas e eletrónica",
    signature_note: "kWh por dia = a + b × temperatura exterior média, nos últimos {d} dias. Uma estimativa, não uma promessa.",
    cost_today: "Custo hoje",
    cost_month: "Custo este mês",
    price_used: "preço {v} {c}/kWh",
    price: "Preço da eletricidade por kWh (opcional)",
    price_entity: "Entidade do preço da eletricidade (opcional)",
    tariff_entity: "Entidade da tarifa atual, mostrada no cartão (opcional)",
    cost_today_entity: "Entidade do custo de hoje (opcional)",
    cost_month_entity: "Entidade do custo deste mês (opcional)",
    hours: "Horas mostradas",
    weather_entity: "Entidade meteorológica (opcional)",
    demand_of: "Pedido {name}",
    needs_meter: "Precisa de um valor de eletricidade: escolha o contador de eletricidade da sua bomba de calor nas definições da integração (Reconfigurar).",
    language: "Idioma (predefinição: a definição da integração)",
    connection: "Ligação",
    cloud: "CSNet Manager",
    cloud_link: "Home Assistant",
    unit_link: "Unidade",
    connected: "Ligado",
    cloud_down: "CSNet Manager inacessível",
    answer_in: "resposta em {v} s",
    failed_today: "{n} consultas falhadas hoje",
    failed_polls_today: "Consultas falhadas hoje",
    failed_in_a_row: "Falhas seguidas",
    answer_time: "Tempo de resposta",
    last_data: "Últimos dados",
    last_problem: "Último problema",
    none: "nenhum",
    available: "disponível",
    unit_contact: "Último contacto da unidade",
    wifi: "Wi-Fi",
    no_history: "ainda sem histórico",
    problem_timeout: "sem resposta em 10 s",
    problem_dns: "falha na resolução do nome (DNS ou internet)",
    problem_no_connection: "sem ligação (internet ou CSNet em baixo)",
    problem_connection_lost: "ligação perdida",
    problem_http_error: "erro do CSNet",
    problem_error_answer: "o CSNet respondeu sem as leituras",
    problem_unreadable_answer: "resposta ilegível do CSNet",
    problem_login_failed: "falha no início de sessão",
    problem_login_rejected: "credenciais recusadas",
    problem_login_waiting: "a aguardar para voltar a iniciar sessão",
    problem_no_data: "sem leituras",
    alarm_history: "Alarmes",
    alarms_total: "{n} no total",
    filter_all: "Todos",
    filter_unit: "Bomba de calor",
    filter_connection: "Ligação",
    no_recent_alarm: "Nenhum alarme recente",
    alarms_shown: "últimos {n}, agrupados",
    updated_at: "atualizado {v}",
    alarm_origin: "Origem",
    first_time: "Primeiro",
    last_time: "último",
    occurrences: "Ocorrências",
    on_devices: "em {n} dispositivos",
    troubleshooting_sheet: "Ficha de diagnóstico {code}",
    open_sheet: "Abrir",
    no_sheet: "Sem ficha de diagnóstico para este código.",
    ongoing: "em curso",
    alarm_code_n: "Alarme {code}",
    no_alarm_history: "O sensor Histórico de alarmes está em falta ou desativado.",
    max_items: "Alarmes mostrados",
    group_minutes: "Agrupar repetições num intervalo de (minutos)",
    energy_kpi: "Energia · KPIs e comparações",
    kpi_period: "Período",
    kpi_week: "Semana",
    kpi_14d: "14d",
    kpi_30d: "30d",
    kpi_month: "Mês",
    kpi_this_week: "Esta semana ({r})",
    kpi_last_days: "Últimos {n} dias",
    kpi_metric: "Métrica",
    kpi_compare: "Comparar",
    kpi_use: "Uso",
    kpi_all: "Tudo",
    kpi_heating: "Aquecimento",
    kpi_cooling: "Arrefecimento",
    kpi_standby: "Standby",
    kpi_use_unknown: "Utilização desconhecida",
    kpi_cop_days: "nos {n} dias com calor conhecido",
    kpi_cost: "Custo",
    kpi_combo: "Calor + Eletr. + COP",
    kpi_cmp_both: "Anterior + ano passado",
    kpi_cmp_prev: "Período anterior",
    kpi_cmp_yoy: "Ano passado",
    kpi_cmp_none: "Sem comparação",
    kpi_free_air: "+{v} kWh grátis do ar",
    kpi_cop_avg: "COP médio",
    kpi_defrosts: "{n} descongelamentos",
    kpi_vs_prev: "vs ant.",
    kpi_vs_year: "vs ano passado",
    kpi_no_data: "sem dados {s}",
    kpi_prev_short: "ant",
    kpi_last_year: "Ano passado",
    kpi_prev_week: "Semana anterior",
    kpi_prev_month: "Mês anterior",
    kpi_prev_period: "Período anterior",
    kpi_cur_week: "Semana atual",
    kpi_cur_month: "Mês atual",
    kpi_cur_period: "Atual",
    kpi_yoy_hint: "Sem estatísticas para {r} ainda.",
    kpi_split_elec: "Repartição elétrica",
    kpi_split_heat: "Repartição térmica",
    kpi_daily_details: "Detalhes diários",
    kpi_day: "Dia",
    kpi_outdoor_short: "Ext.",
    period: "Período predefinido",
    defrosts_entity: "Entidade de descongelamentos diários (opcional)",
    kpi_year: "Ano",
    kpi_cur_year: "Ano atual",
    kpi_monthly_details: "Detalhes mensais",
  },
};

// the cards' language: the card's own, else the integration setting, else the user's profile
const CARD_LANGUAGE = Symbol("csnet card language");

function lang(hass) {
  if (hass && TEXTS[hass[CARD_LANGUAGE]]) return hass[CARD_LANGUAGE];
  const code = ((hass && (hass.locale?.language || hass.language)) || "en").slice(0, 2);
  return TEXTS[code] ? code : "en";
}

function t(hass, key, vars = {}) {
  const text = TEXTS[lang(hass)][key] ?? TEXTS.en[key] ?? key;
  return text.replace(/\{(\w+)\}/g, (_, name) => (vars[name] ?? ""));
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

// ---------------------------------------------------------------------------
// Data
// ---------------------------------------------------------------------------

const ROLE_CACHE = new WeakMap();

/** Return the roles the integration found (cached per connection for a minute). */
function loadRoles(hass) {
  const key = hass.connection || hass;
  let cached = ROLE_CACHE.get(key);
  if (!cached || Date.now() - cached.at > 60000) {
    cached = {
      at: Date.now(),
      promise: hass.callWS({ type: "csnet_home/dashboard" }).catch((err) => ({ error: err?.message || String(err) })),
    };
    ROLE_CACHE.set(key, cached);
  }
  return cached.promise;
}

function stateOf(hass, entityId) {
  return entityId ? hass.states[entityId] : undefined;
}

function num(hass, entityId) {
  const s = stateOf(hass, entityId);
  if (!s) return null;
  const v = parseFloat(s.state);
  return Number.isFinite(v) ? v : null;
}

function isOn(hass, entityId) {
  return stateOf(hass, entityId)?.state === "on";
}

/** The locale of texts, dates and times: the card's language when one is set, else the user's. */
function textLocale(hass) {
  return (hass && TEXTS[hass[CARD_LANGUAGE]] ? hass[CARD_LANGUAGE] : hass?.locale?.language) || undefined;
}

// the number formats of the user profile ("Number format"), as locales
const NUMBER_FORMATS = { comma_decimal: "en-US", decimal_comma: "de", space_comma: "fr" };

/**
 * The locale of numbers. The profile's number format wins when the user chose one;
 * with "use the language" (the default) numbers follow the card's language, like its texts.
 */
function numberLocale(hass) {
  const format = hass?.locale?.number_format;
  if (format === "system") return undefined;
  if (NUMBER_FORMATS[format]) return NUMBER_FORMATS[format];
  return textLocale(hass);
}

function fmt(hass, value, digits = 1) {
  if (value === null || value === undefined || !Number.isFinite(value)) return "–";
  const grouping = hass?.locale?.number_format !== "none";
  return value.toLocaleString(numberLocale(hass), { minimumFractionDigits: digits, maximumFractionDigits: digits, useGrouping: grouping });
}

/** A number from an attribute, or null when there is none (Number(null) would be 0). */
function maybeNumber(value) {
  if (value === null || value === undefined || value === "") return null;
  const v = Number(value);
  return Number.isFinite(v) ? v : null;
}

function friendly(hass, entityId, fallback) {
  return stateOf(hass, entityId)?.attributes?.friendly_name || fallback;
}

function shorten(text, max) {
  const value = String(text ?? "");
  return value.length > max ? `${value.slice(0, max - 1)}…` : value;
}

function relativeTime(hass, value) {
  const when = Date.parse(value);
  if (!Number.isFinite(when)) return value || "–";
  const seconds = Math.round((when - Date.now()) / 1000);
  const units = [
    ["day", 86400],
    ["hour", 3600],
    ["minute", 60],
    ["second", 1],
  ];
  const rtf = new Intl.RelativeTimeFormat(textLocale(hass), { numeric: "auto" });
  for (const [unit, size] of units) {
    if (Math.abs(seconds) >= size || unit === "second") return rtf.format(Math.round(seconds / size), unit);
  }
  return value;
}

// ---------------------------------------------------------------------------
// Shared look
// ---------------------------------------------------------------------------

const OFFLINE_CSS = `
  .offline { margin: 0 0 10px; padding: 8px 10px; border-radius: 10px; font-size: 12px; cursor: pointer;
    background: color-mix(in srgb, var(--csnet-bad) 14%, transparent); color: var(--primary-text-color); }
`;

const BASE_CSS = `
  :host {
    --csnet-heat: var(--state-climate-heat-color, #ff8100);
    --csnet-cool: var(--state-climate-cool-color, #2b9af9);
    --csnet-ok: var(--success-color, #43a047);
    --csnet-warn: var(--warning-color, #ffa600);
    --csnet-bad: var(--error-color, #db4437);
    --csnet-c1: var(--csnet-heat);
    --csnet-c2: var(--success-color, #43a047);
    --csnet-muted: var(--secondary-text-color);
    --csnet-line: var(--divider-color, rgba(127,127,127,.25));
    --csnet-flow: var(--csnet-heat);
    --csnet-return: color-mix(in srgb, var(--csnet-heat) 55%, var(--primary-text-color));
    --csnet-recent: var(--csnet-heat);
    --csnet-elec: #8e6bd8;
    --csnet-compressor: #e0b100;
  }
  ha-card { padding: 16px; overflow: hidden; }
  .title {
    font-size: 11px; letter-spacing: .18em; text-transform: uppercase; text-align: center;
    color: var(--csnet-muted); margin: 0 0 12px;
  }
  .big { font-size: 48px; font-weight: 700; line-height: 1; font-variant-numeric: tabular-nums; letter-spacing: -.02em; }
  .unit { font-size: 14px; color: var(--csnet-muted); font-weight: 400; margin-left: 2px; }
  .muted { color: var(--csnet-muted); }
  .note { font-size: 11px; color: var(--csnet-muted); margin-top: 10px; line-height: 1.4; }
  .stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px 8px; margin-top: 14px; border-top: 1px solid var(--csnet-line); padding-top: 12px; }
  .stat { text-align: center; cursor: pointer; }
  .stat .label { font-size: 10px; letter-spacing: .12em; text-transform: uppercase; color: var(--csnet-muted); }
  .stat .value { font-size: 22px; font-weight: 700; font-variant-numeric: tabular-nums; margin-top: 2px; }
  .stat .value .unit { font-size: 11px; }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
  .chip {
    font-size: 11px; letter-spacing: .06em; text-transform: uppercase; padding: 3px 9px; border-radius: 999px;
    border: 1px solid var(--csnet-line); color: var(--csnet-muted); display: inline-flex; align-items: center; gap: 5px; cursor: pointer;
  }
  .chip::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: var(--csnet-line); }
  .chip.on { color: var(--primary-text-color); border-color: color-mix(in srgb, var(--csnet-ok) 60%, transparent); background: color-mix(in srgb, var(--csnet-ok) 12%, transparent); }
  .chip.on::before { background: var(--csnet-ok); }
  .chip.heat.on { border-color: color-mix(in srgb, var(--csnet-heat) 60%, transparent); background: color-mix(in srgb, var(--csnet-heat) 12%, transparent); }
  .chip.heat.on::before { background: var(--csnet-heat); }
  .chip.cool.on { border-color: color-mix(in srgb, var(--csnet-cool) 60%, transparent); background: color-mix(in srgb, var(--csnet-cool) 12%, transparent); }
  .chip.cool.on::before { background: var(--csnet-cool); }
  [data-entity] { cursor: pointer; }
  .fan { transform-origin: center; transform-box: fill-box; }
  .spin { animation: csnet-spin 1.6s linear infinite; }
  @keyframes csnet-spin { to { transform: rotate(360deg); } }
  .flowing { stroke-dasharray: 6 8; animation: csnet-flow 1.2s linear infinite; }
  @keyframes csnet-flow { to { stroke-dashoffset: -28; } }
  @media (prefers-reduced-motion: reduce) { .spin, .flowing { animation: none; } }
  .message { padding: 8px 0; color: var(--csnet-muted); }
`;

// Fan blades centred on (0, 0), radius about 1
const FAN_PATH =
  "M0,-0.15 C0.25,-0.9 0.75,-0.75 0.55,-0.3 C0.45,-0.12 0.15,-0.05 0,0 Z " +
  "M0.13,0.075 C0.65,0.68 0.25,1.0 -0.02,0.6 C-0.12,0.42 -0.08,0.15 0,0 Z " +
  "M-0.13,0.075 C-0.9,0.22 -1.0,-0.3 -0.53,-0.3 C-0.32,-0.3 -0.12,-0.1 0,0 Z";

function fanSvg(x, y, size, spinning, color) {
  return `<g transform="translate(${x} ${y}) scale(${size})"><g class="fan ${spinning ? "spin" : ""}">
    <path d="${FAN_PATH}" fill="${color}"/><circle r="0.12" fill="${color}"/></g></g>`;
}

// ---------------------------------------------------------------------------
// History and statistics
// ---------------------------------------------------------------------------

const toMs = (value) => (typeof value === "number" ? value : Date.parse(value));

/** Long-term statistics of some entities: { entity_id: [{ start (ms), mean, min, max, change, ... }] }. */
async function statistics(hass, ids, startMs, period, types, endMs = Date.now()) {
  const wanted = [...new Set(ids.filter(Boolean))];
  if (!wanted.length) return {};
  const result = await hass.callWS({
    type: "recorder/statistics_during_period",
    start_time: new Date(startMs).toISOString(),
    end_time: new Date(endMs).toISOString(),
    statistic_ids: wanted,
    period,
    types,
  });
  // Home Assistant also returns the row that starts at the end time (today's, for days up to midnight): leave it out
  const out = {};
  for (const [id, rows] of Object.entries(result || {})) out[id] = rows.map((row) => ({ ...row, start: toMs(row.start) })).filter((row) => row.start < endMs);
  return out;
}

/** On/off history of some entities: { entity_id: [[from ms, to ms], ...] } for the "on" periods. */
async function onPeriods(hass, ids, startMs, endMs = Date.now()) {
  const wanted = [...new Set(ids.filter(Boolean))];
  if (!wanted.length) return {};
  const result = await hass.callWS({
    type: "history/history_during_period",
    start_time: new Date(startMs).toISOString(),
    end_time: new Date(endMs).toISOString(),
    entity_ids: wanted,
    minimal_response: true,
    no_attributes: true,
    significant_changes_only: false,
  });
  const out = {};
  for (const id of wanted) {
    const rows = result?.[id] || [];
    const periods = [];
    let from = null;
    for (const row of rows) {
      const at = Math.max(startMs, row.lu !== undefined ? row.lu * 1000 : toMs(row.last_updated || row.last_changed));
      const on = (row.s ?? row.state) === "on";
      if (on && from === null) from = at;
      if (!on && from !== null) {
        periods.push([from, at]);
        from = null;
      }
    }
    if (from !== null) periods.push([from, endMs]);
    out[id] = periods;
  }
  return out;
}

/** History of some entities as segments: { entity_id: [[from ms, to ms, state], ...] }, from their first known state. */
async function stateSegments(hass, ids, startMs, endMs = Date.now()) {
  const wanted = [...new Set(ids.filter(Boolean))];
  if (!wanted.length) return {};
  const result = await hass.callWS({
    type: "history/history_during_period",
    start_time: new Date(startMs).toISOString(),
    end_time: new Date(endMs).toISOString(),
    entity_ids: wanted,
    minimal_response: true,
    no_attributes: true,
    significant_changes_only: false,
  });
  const out = {};
  for (const id of wanted) {
    const rows = result?.[id] || [];
    const segments = [];
    rows.forEach((row, i) => {
      const at = Math.max(startMs, row.lu !== undefined ? row.lu * 1000 : toMs(row.last_updated || row.last_changed));
      const next = rows[i + 1];
      const to = next ? Math.max(startMs, next.lu !== undefined ? next.lu * 1000 : toMs(next.last_updated || next.last_changed)) : endMs;
      if (to <= at) return;
      const state = row.s ?? row.state;
      const last = segments[segments.length - 1];
      // a sensor that writes a row on every update repeats its state: one segment per state,
      // or the edges of the many small ones show as stripes in the bar
      if (last && last[2] === state && last[1] >= at) last[1] = to;
      else segments.push([at, to, state]);
    });
    out[id] = segments;
  }
  return out;
}

/** What went wrong with the link to CSNet, in words: the connection sensor's problem attribute. */
function problemText(hass, connection) {
  const problem = connection?.attributes?.problem;
  if (!problem) return "";
  const text = t(hass, `problem_${problem}`);
  const detail = problem === "http_error" ? connection.attributes.detail : "";
  return detail ? `${text} (${detail})` : text;
}

/** The banner every card shows while Home Assistant cannot reach CSNet Manager, so unavailable values have a reason. */
function offlineBanner(hass, entityId) {
  const connection = stateOf(hass, entityId);
  if (connection?.state !== "off") return "";
  const last = connection.attributes?.last_success;
  const detail = [problemText(hass, connection), last ? t(hass, "last_seen", { v: relativeTime(hass, last) }) : ""].filter(Boolean).join(" · ");
  return `<div class="offline" data-entity="${escapeHtml(entityId)}"><b>${escapeHtml(t(hass, "cloud_down"))}</b>${detail ? ` · ${escapeHtml(detail)}` : ""}</div>`;
}

const PRICE_CACHE = new WeakMap();

/** The priced grid sources of the Energy dashboard: [{ entity } or { number }, with the stat they price]. */
function loadEnergyPrices(hass) {
  const key = hass.connection || hass;
  if (!PRICE_CACHE.has(key)) {
    PRICE_CACHE.set(
      key,
      hass
        .callWS({ type: "energy/get_prefs" })
        .then((prefs) => {
          const sources = [];
          for (const source of prefs?.energy_sources || []) {
            if (source.type !== "grid") continue;
            for (const flow of source.flow_from || [source]) {
              const stat = flow.stat_energy_from || null;
              if (flow.entity_energy_price) sources.push({ entity: flow.entity_energy_price, stat });
              else if (Number.isFinite(flow.number_energy_price)) sources.push({ number: flow.number_energy_price, stat });
            }
          }
          return sources;
        })
        .catch(() => []),
    );
  }
  return PRICE_CACHE.get(key);
}

/**
 * The electricity price of the Energy dashboard: { entity }, { number }, or null.
 * With one grid source per tariff (peak and off-peak, for example), { mix }:
 * each source with the kWh it counted since startMs (today by default), so the
 * price is the average of that period (today's on the month's kWh moved the
 * month's cost all day long, issue #346).
 */
async function loadEnergyPrice(hass, startMs = startOfDay()) {
  const sources = await loadEnergyPrices(hass);
  if (!sources.length) return null;
  if (sources.length === 1) return sources[0];
  const period = startMs < startOfDay() ? "day" : "hour";
  const used = await statistics(hass, sources.map((s) => s.stat), startMs, period, ["change"]).catch(() => ({}));
  return { mix: sources.map((s) => ({ ...s, kwh: sumChange(used[s.stat]) })) };
}

/** The price per kWh a loaded price stands for, or null. */
function priceValue(hass, price) {
  if (!price) return null;
  if (price.number !== undefined) return price.number;
  if (price.entity) return num(hass, price.entity);
  if (!price.mix) return null;
  const all = price.mix.map((m) => [m.number ?? num(hass, m.entity), m.kwh || 0]);
  // a tariff that was used has no price now: no average, rather than the other tariff's price
  if (all.some(([v, k]) => k > 0 && !Number.isFinite(v))) return null;
  const known = all.filter(([v]) => Number.isFinite(v));
  if (!known.length) return null;
  const kwh = known.reduce((sum, [, k]) => sum + k, 0);
  if (kwh > 0) return known.reduce((sum, [v, k]) => sum + v * k, 0) / kwh;
  return known.reduce((sum, [v]) => sum + v, 0) / known.length;
}

/** The statistics meterCosts works from: the meter's, and each price source's counter and price. */
function costStatistics(hass, meter, sources, startMs, endMs, period) {
  if (startMs >= endMs) return Promise.resolve({});
  return statistics(hass, [meter, ...sources.flatMap((s) => [s.stat, s.entity])], startMs, period, ["change", "mean"], endMs);
}

/**
 * What a meter's electricity cost, bin by bin: [{ start, kwh, cost, live }].
 * With one grid source per tariff, the tariff of an hour is the one whose counter
 * rose in it (both, when it changes within the hour: shared as the home used them).
 * An hour without any purchase (solar) takes the price of the last one before it.
 * An hour the grid counters have no statistics for is left out: its tariff is not
 * known. A price entity counts at the value it had then, when Home Assistant kept
 * it, else at its current one (live). Nothing when a tariff that was used has no price.
 */
function meterCosts(hass, stats, meter, sources) {
  const at = (id, key) => new Map((stats[id] || []).filter((r) => Number.isFinite(r[key])).map((r) => [r.start, r[key]]));
  const tariffs = sources.map((s) => ({ ...s, now: s.number ?? num(hass, s.entity), used: at(s.stat, "change"), prices: at(s.entity, "mean") }));
  const single = tariffs.length === 1;
  const rows = [];
  for (const { start, change } of stats[meter] || []) {
    if (!Number.isFinite(change)) continue;
    const parts = tariffs
      .filter((s) => single || s.used.has(start))
      .map((s) => ({ price: s.prices.get(start) ?? s.now, kwh: single ? 1 : Math.max(0, s.used.get(start)), live: s.number === undefined && !s.prices.has(start) }));
    if (!parts.length) continue;
    const bought = parts.filter((p) => p.kwh > 0);
    if (bought.some((p) => !Number.isFinite(p.price))) {
      if (single) continue;
      return [];
    }
    const kwh = bought.reduce((sum, p) => sum + p.kwh, 0);
    const price = kwh > 0 ? bought.reduce((sum, p) => sum + p.price * p.kwh, 0) / kwh : null;
    rows.push({ start, kwh: Math.max(0, change), price, live: parts.some((p) => p.live) });
  }
  let last = rows.find((r) => r.price !== null)?.price ?? null;
  if (last === null) return [];
  return rows.map(({ start, kwh, price, live }) => {
    last = price ?? last;
    return { start, kwh, cost: kwh * last, live };
  });
}

/**
 * The average price of what a meter counted since startMs: by the hour, and by 5 minutes today.
 * Null when it counted nothing, or when the only price has no history: its current value then does, and stays live.
 */
async function meterPrice(hass, meter, sources, startMs, endMs = Date.now()) {
  const today = startOfDay();
  const parts = await Promise.all([
    costStatistics(hass, meter, sources, startMs, Math.min(today, endMs), "hour"),
    costStatistics(hass, meter, sources, Math.max(today, startMs), endMs, "5minute"),
  ]).catch(() => []);
  const rows = parts.flatMap((stats) => meterCosts(hass, stats, meter, sources));
  if (sources.length === 1 && rows.every((r) => r.live)) return null;
  const kwh = rows.reduce((sum, r) => sum + r.kwh, 0);
  return kwh > 0 ? rows.reduce((sum, r) => sum + r.cost, 0) / kwh : null;
}

/** Whether a card sets one price for every hour. */
function hasFixedPrice(config) {
  return config.price !== undefined && config.price !== null && config.price !== "" && Number.isFinite(Number(config.price));
}

/** The prices a card counts with, hour by hour: its price_entity, else the Energy dashboard's. */
async function priceSources(hass, config) {
  return config.price_entity ? [{ entity: config.price_entity, stat: null }] : loadEnergyPrices(hass);
}

/**
 * The average price of a period: { number }, { entity }, { mix } or null.
 * With the heat pump's own meter, what the heat pump paid (issue #346); without
 * one, the price_entity as it stands, or the home's share of each tariff.
 */
async function loadPeriodPrice(hass, config, meter, startMs, endMs) {
  if (hasFixedPrice(config)) return { number: Number(config.price) };
  if (meter) {
    const sources = await priceSources(hass, config);
    const paid = sources.length ? await meterPrice(hass, meter, sources, startMs, endMs) : null;
    if (paid !== null) return { number: paid };
  }
  return config.price_entity ? { entity: config.price_entity } : loadEnergyPrice(hass, startMs);
}

/** What in a card's configuration changes the price it loads. */
function priceKey(config) {
  return `${config.price ?? ""}/${config.price_entity || ""}`;
}

/** The first midnight of this month. */
function startOfMonth() {
  const d = new Date(startOfDay());
  d.setDate(1);
  return d.getTime();
}

/** The entities a loaded price depends on. */
function priceEntities(price) {
  if (!price) return [];
  return price.mix ? price.mix.map((m) => m.entity).filter(Boolean) : [price.entity].filter(Boolean);
}

/** The sum of the "change" of statistics rows, or null without any. */
function sumChange(rows) {
  const values = (rows || []).map((r) => r.change).filter(Number.isFinite);
  return values.length ? values.reduce((a, b) => a + b, 0) : null;
}

/**
 * What an energy meter counted, from its long-term statistics:
 * { now: today up to now, hours: today's closed hours, yesterday, monthBefore: this month before today }.
 * The closed hours go with CSNet's heat, which is also recorded by full hours.
 */
async function meterPeriods(hass, meter) {
  if (!meter) return null;
  const today = startOfDay();
  const monthStart = new Date(today);
  monthStart.setDate(1);
  const yesterday = startOfDay(today - 1);
  const from = Math.min(monthStart.getTime(), yesterday);
  const [days, hours, recent] = await Promise.all([
    statistics(hass, [meter], from, "day", ["change"], today).catch(() => ({})),
    statistics(hass, [meter], today, "hour", ["change"]).catch(() => ({})),
    statistics(hass, [meter], today, "5minute", ["change"]).catch(() => ({})),
  ]);
  const dayRows = (days[meter] || []).filter((r) => Number.isFinite(r.change));
  // a month counts only when the meter has every day of it so far (not added in the middle of it)
  const monthRows = dayRows.filter((r) => r.start >= monthStart.getTime());
  const daysBefore = new Date(today).getDate() - 1;
  return {
    now: sumChange(recent[meter]),
    hours: sumChange(hours[meter]),
    yesterday: sumChange(dayRows.filter((r) => r.start >= yesterday)),
    monthBefore: daysBefore === 0 ? 0 : monthRows.length >= daysBefore ? sumChange(monthRows) : null,
  };
}

/** The meter's kWh of a period of the performance rows, or null. */
function meterKwh(periods, key) {
  if (!periods) return null;
  if (key === "today") return periods.hours;
  if (key === "yesterday") return periods.yesterday;
  if (key === "this_month") return periods.monthBefore !== null && periods.hours !== null ? periods.monthBefore + periods.hours : null;
  return null;
}

/** A price set on the card: a number, or an entity. Undefined when the card sets none. */
function configuredPrice(hass, config) {
  if (hasFixedPrice(config)) return Number(config.price);
  if (config.price_entity) return num(hass, config.price_entity);
  return undefined;
}

/** The daily forecast of a weather entity (first answer of the subscription), or null. */
function loadForecast(hass, entityId) {
  return new Promise((resolve) => {
    if (!entityId || !hass.connection?.subscribeMessage) {
      resolve(null);
      return;
    }
    let done = false;
    let unsubscribe = null;
    const finish = (value) => {
      if (done) return;
      done = true;
      clearTimeout(timer);
      if (unsubscribe) unsubscribe();
      resolve(value);
    };
    const timer = setTimeout(() => finish(null), 6000);
    hass.connection
      .subscribeMessage((event) => finish(event?.forecast || null), { type: "weather/subscribe_forecast", entity_id: entityId, forecast_type: "daily" })
      .then((unsub) => {
        unsubscribe = unsub;
        if (done) unsub();
      })
      .catch(() => finish(null));
  });
}

function startOfDay(ms = Date.now()) {
  const d = new Date(ms);
  d.setHours(0, 0, 0, 0);
  return d.getTime();
}

/** Least squares y = a + b x, with r². */
function regression(points) {
  const n = points.length;
  if (n < 3) return null;
  const mx = points.reduce((s, p) => s + p[0], 0) / n;
  const my = points.reduce((s, p) => s + p[1], 0) / n;
  let sxy = 0;
  let sxx = 0;
  let syy = 0;
  for (const [x, y] of points) {
    sxy += (x - mx) * (y - my);
    sxx += (x - mx) ** 2;
    syy += (y - my) ** 2;
  }
  if (!sxx) return null;
  const b = sxy / sxx;
  return { a: my - b * mx, b, r2: syy ? (sxy * sxy) / (sxx * syy) : 0, n };
}

// ---------------------------------------------------------------------------
// Charts (plain SVG)
// ---------------------------------------------------------------------------

function niceRange(values, step, pad = 0) {
  const finite = values.filter(Number.isFinite);
  if (!finite.length) return [0, step];
  let min = Math.floor((Math.min(...finite) - pad) / step) * step;
  let max = Math.ceil((Math.max(...finite) + pad) / step) * step;
  if (min === max) max = min + step;
  return [min, max];
}

/** A round step (1, 2, 2.5 or 5 × 10^k) splitting [0, max] in about `parts` parts. */
function niceStep(max, parts = 4) {
  const raw = Math.max(max, 1e-9) / parts;
  const power = 10 ** Math.floor(Math.log10(raw));
  const step = [1, 2, 2.5, 5, 10].find((m) => m * power >= raw) * power;
  return step;
}

function hourLabel(hass, ms) {
  return new Date(ms).toLocaleTimeString(textLocale(hass), { hour: "2-digit", minute: "2-digit" });
}

function dayLabel(hass, ms) {
  return new Date(ms).toLocaleDateString(textLocale(hass), { day: "numeric", month: "short" });
}

/**
 * A time chart: lines (optionally filled) on a left axis and an optional right axis.
 * series: [{ points: [[ms, value]], color, width, dash, fill, axis: "right" }]
 */
function timeChart(hass, { x0, x1, series, left, right, ticks, W = 600, H = 220 }) {
  const pad = { l: 36, r: right ? 36 : 10, t: 10, b: 22 };
  const sx = (v) => pad.l + ((v - x0) / (x1 - x0 || 1)) * (W - pad.l - pad.r);
  const scale = (axis) => (v) => H - pad.b - ((v - axis.min) / (axis.max - axis.min || 1)) * (H - pad.t - pad.b);
  const syL = scale(left);
  const syR = right ? scale(right) : syL;
  let svg = "";
  for (let v = left.min; v <= left.max + 1e-9; v += left.step) {
    svg += `<line x1="${pad.l}" x2="${W - pad.r}" y1="${syL(v)}" y2="${syL(v)}" stroke="var(--csnet-line)" stroke-width=".6"/>
      <text x="${pad.l - 5}" y="${syL(v) + 3}" text-anchor="end" font-size="10" fill="var(--secondary-text-color)">${fmt(hass, v, left.digits ?? 0)}${left.suffix || ""}</text>`;
  }
  if (right) {
    for (let v = right.min; v <= right.max + 1e-9; v += right.step) {
      svg += `<text x="${W - pad.r + 5}" y="${syR(v) + 3}" font-size="10" fill="var(--secondary-text-color)">${fmt(hass, v, right.digits ?? 0)}${right.suffix || ""}</text>`;
    }
  }
  for (const [at, label] of ticks) {
    svg += `<line x1="${sx(at)}" x2="${sx(at)}" y1="${pad.t}" y2="${H - pad.b}" stroke="var(--csnet-line)" stroke-width=".5"/>
      <text x="${sx(at)}" y="${H - 6}" text-anchor="middle" font-size="10" fill="var(--secondary-text-color)">${escapeHtml(label)}</text>`;
  }
  for (const s of series) {
    const sy = s.axis === "right" ? syR : syL;
    const pts = s.points.filter((p) => Number.isFinite(p[1]) && p[0] >= x0 && p[0] <= x1);
    if (!pts.length) continue;
    const d = pts.map((p, i) => `${i ? "L" : "M"}${sx(p[0]).toFixed(1)} ${sy(p[1]).toFixed(1)}`).join(" ");
    if (s.fill) {
      const base = sy(s.axis === "right" ? right.min : left.min);
      svg += `<path d="${d} L${sx(pts[pts.length - 1][0]).toFixed(1)} ${base} L${sx(pts[0][0]).toFixed(1)} ${base} Z" fill="${s.color}" opacity="${s.fillOpacity ?? 0.18}"/>`;
    }
    svg += `<path d="${d}" fill="none" stroke="${s.color}" stroke-width="${s.width || 2}" ${s.dash ? `stroke-dasharray="${s.dash}"` : ""} stroke-linejoin="round" opacity="${s.opacity ?? 1}"/>`;
  }
  return `<svg viewBox="0 0 ${W} ${H}" style="width:100%;display:block">${svg}</svg>`;
}

function legend(items) {
  return `<div class="legend">${items
    .map(([color, label, dash]) => `<span><i style="background:${dash ? "transparent" : color};border-top:${dash ? `2px dashed ${color}` : "none"}"></i>${escapeHtml(label)}</span>`)
    .join("")}</div>`;
}

const CHART_CSS = `
  .legend { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: 11px; color: var(--csnet-muted); margin: 4px 0 6px; }
  .legend i { display: inline-block; width: 12px; height: 3px; border-radius: 2px; margin-right: 5px; vertical-align: middle; }
  .headline-row { display: flex; flex-wrap: wrap; gap: 6px 22px; margin-bottom: 4px; }
  .headline-row .k { font-size: 10px; letter-spacing: .14em; text-transform: uppercase; color: var(--csnet-muted); }
  .headline-row .v { font-size: 22px; font-weight: 700; font-variant-numeric: tabular-nums; }
`;

// ---------------------------------------------------------------------------
// Base card
// ---------------------------------------------------------------------------

class CsnetBaseCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.shadowRoot.addEventListener("click", (event) => {
      const target = event.composedPath().find((el) => el.dataset && el.dataset.entity);
      if (target) {
        this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: target.dataset.entity }, bubbles: true, composed: true }));
      }
    });
  }

  setConfig(config) {
    this._config = { ...(config || {}) };
    this._signature = null;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    if (!this._roles && !this._loading) {
      this._loading = true;
      loadRoles(hass).then((roles) => {
        this._roles = roles;
        this._loading = false;
        this._signature = null;
        this._render();
      });
    }
    this._render();
  }

  get hass() {
    return this._hass;
  }

  /** The roles, with the entities the card configuration replaces (`<role>_entity`). */
  get unit() {
    return this.unitFor(this.heatSource === "unit_counter" ? "unit_counter" : "csnet");
  }

  /** The card's `heat_source` option: csnet (the default), unit_counter or both; csnet when the unit has no counter sensors. */
  get heatSource() {
    const source = this._config?.heat_source;
    if ((source === "unit_counter" || source === "both") && this._roles?.unit?.unit_heat_today) return source;
    return "csnet";
  }

  /** The roles with the heat and COPs of one source: "csnet" (the heat sensors) or "unit_counter" (the unit's own counter). */
  unitFor(source) {
    const unit = { ...(this._roles?.unit || {}) };
    if (source === "unit_counter") {
      for (const [role, counterRole] of Object.entries(UNIT_COUNTER_ROLES)) unit[role] = unit[counterRole];
      // CSNet's own COP of today is no stand-in for the counter's
      delete unit.cop_today_estimated;
    }
    // a real power meter on the heat pump beats the estimate
    if (unit.meter_power) {
      unit.power_estimate = unit.power;
      unit.power = unit.meter_power;
    }
    for (const [key, value] of Object.entries(this._config || {})) {
      if (key.endsWith("_entity") && value) unit[key.slice(0, -"_entity".length)] = value;
    }
    return unit;
  }

  get circuits() {
    return this._roles?.circuits || [];
  }

  /** Entity ids whose state changes redraw the card. */
  watched() {
    return Object.values(this.unit);
  }

  /** The language this card speaks: its `language` option, else the integration's card language, else the profile's. */
  get language() {
    const own = this._config?.language;
    if (own && own !== "auto" && TEXTS[own]) return own;
    return TEXTS[this._roles?.language] ? this._roles.language : null;
  }

  /** hass, seen through the card's language. */
  _localHass(hass) {
    const code = this.language;
    return code ? Object.create(hass, { [CARD_LANGUAGE]: { value: code } }) : hass;
  }

  _render() {
    if (!this._config || !this._hass) return;
    const hass = this._localHass(this._hass);
    if (!this._roles || this._roles.error) {
      const text = this._roles?.error ? t(hass, "no_integration") : t(hass, "loading");
      if (this._signature !== text) {
        this._signature = text;
        this._show(BASE_CSS, `<div class="message">${escapeHtml(text)}</div>`);
      }
      return;
    }
    const ids = this.watched().filter(Boolean);
    const signature = JSON.stringify([lang(hass), hass.themes?.darkMode, ids.map((id) => {
      const s = hass.states[id];
      return s ? [s.state, s.last_updated] : null;
    }), this.extraSignature(), this._dataAt || 0]);
    this._ensureData();
    if (signature === this._signature) return;
    this._signature = signature;
    const banner = this.showsOfflineBanner() ? offlineBanner(hass, this.unit.cloud_connection) : "";
    this._show(BASE_CSS + OFFLINE_CSS + this.css(), banner + this.content(hass));
  }

  /**
   * Put the content in the card. The style and the ha-card stay in place, and the
   * content is only replaced when it changed: rebuilding the whole card on every
   * state change made phones (iOS) lose their scroll position.
   */
  _show(css, html) {
    if (!this._card) {
      this.shadowRoot.innerHTML = "<style></style><ha-card></ha-card>";
      this._style = this.shadowRoot.querySelector("style");
      this._card = this.shadowRoot.querySelector("ha-card");
    }
    if (css !== this._css) {
      this._style.textContent = css;
      this._css = css;
    }
    if (html !== this._html) {
      this._card.innerHTML = html;
      this._html = html;
    }
  }

  extraSignature() {
    return null;
  }

  /** Whether the card says so on top when CSNet Manager cannot be reached (the cards about the connection say it themselves). */
  showsOfflineBanner() {
    return true;
  }

  /** Cards that read history: what to load (null: nothing), how, and how often. */
  dataKey() {
    return null;
  }

  async fetchData() {
    return null;
  }

  refreshMs() {
    return 10 * 60000;
  }

  _ensureData() {
    const key = this.dataKey();
    if (!key || this._dataLoading) return;
    if (this._dataKey === key && Date.now() - (this._dataAt || 0) < this.refreshMs()) return;
    this._dataKey = key;
    this._dataLoading = true;
    this.fetchData(this._hass)
      .then(
        (data) => {
          this._data = data;
        },
        (err) => {
          this._data = { error: err?.message || String(err) };
        },
      )
      .finally(() => {
        this._dataLoading = false;
        this._dataAt = Date.now();
        this._render();
      });
  }

  css() {
    return "";
  }

  title(hass, key) {
    const title = this._config.title ?? t(hass, key);
    return title ? `<div class="title">${escapeHtml(title)}</div>` : "";
  }

  getCardSize() {
    return 4;
  }

  /** Sections dashboards: the whole width of the section, never narrower than a third of a column. */
  getGridOptions() {
    return { columns: "full", rows: "auto", min_columns: this.constructor.minColumns };
  }

  static get minColumns() {
    return 4;
  }

  static getStubConfig() {
    return {};
  }

  static editorSchema() {
    return [{ name: "title", selector: { text: {} } }];
  }

  static getConfigElement() {
    const editor = document.createElement("csnet-home-card-editor");
    editor.schema = [...this.editorSchema(), LANGUAGE_FIELD];
    return editor;
  }
}

// ---------------------------------------------------------------------------
// Overview
// ---------------------------------------------------------------------------

class CsnetHeatPumpCard extends CsnetBaseCard {
  static editorSchema() {
    return [
      { name: "title", selector: { text: {} } },
      { name: "power_entity", selector: { entity: { domain: "sensor", device_class: "power" } } },
      { name: "max_power", selector: { number: { min: 500, max: 30000, step: 100, mode: "box" } } },
      { name: "price", selector: { number: { min: 0, max: 5, step: 0.001, mode: "box" } } },
      { name: "price_entity", selector: { entity: {} } },
      { name: "tariff_entity", selector: { entity: { domain: ["sensor", "select", "input_select"] } } },
      { name: "cost_today_entity", selector: { entity: { domain: ["sensor", "input_number", "number"] } } },
      { name: "cost_month_entity", selector: { entity: { domain: ["sensor", "input_number", "number"] } } },
      heatSourceField(false),
    ];
  }

  // the meter's kWh of today and of this month, and their price
  dataKey() {
    return `${this.unit.meter_energy || ""}|${priceKey(this._config)}`;
  }

  refreshMs() {
    return 10 * 60000;
  }

  async fetchData(hass) {
    const meterId = this.unit.meter_energy;
    const [price, monthPrice, meter] = await Promise.all([
      loadPeriodPrice(hass, this._config, meterId, startOfDay()),
      loadPeriodPrice(hass, this._config, meterId, startOfMonth()),
      meterPeriods(hass, meterId),
    ]);
    return {
      price,
      monthPrice,
      meter,
      meterToday: meter?.now ?? null,
      meterMonth: meter && meter.now !== null && meter.monthBefore !== null ? meter.monthBefore + meter.now : null,
    };
  }

  /** The price of a kWh of today, or of this month with the month's loaded price; the card's own until one is loaded. */
  price(hass, loaded = this._data?.price) {
    return loaded ? priceValue(hass, loaded) : (configuredPrice(hass, this._config) ?? null);
  }

  /** The electricity tariff of the moment, as the user's entity (tariff_entity) says it. Nothing while it has no value: a meter's sensor drops out at times. */
  tariff(hass) {
    const id = this.unit.tariff;
    const state = stateOf(hass, id);
    if (!state || ["unavailable", "unknown", ""].includes(state.state)) return "";
    const text = hass.formatEntityState ? hass.formatEntityState(state) : state.state;
    return `<div class="tariff" data-entity="${escapeHtml(id)}">${escapeHtml(text)}</div>`;
  }

  /**
   * A cost: the user's own entity as it stands (cost_today_entity, cost_month_entity),
   * else the kWh at their price. Null when there is neither. An entity without a
   * value shows a dash: a calculated figure in its place would not be the same cost.
   */
  cost(hass, costEntity, kwh, kwhEntity, price) {
    if (costEntity) return { entity: costEntity, value: num(hass, costEntity), unit: stateOf(hass, costEntity)?.attributes?.unit_of_measurement };
    if (price === null || kwh === null) return null;
    return { entity: kwhEntity, value: kwh * price };
  }

  watched() {
    return [...super.watched(), this._config.price_entity, ...priceEntities(this._data?.price)];
  }

  css() {
    return `
      .gauge { display: block; margin: 0 auto; width: 100%; max-width: 230px; }
      .status { text-align: center; font-size: 12px; letter-spacing: .14em; text-transform: uppercase; margin-top: 6px; }
      .status .defrost { color: var(--csnet-cool); }
      .tariff { width: fit-content; margin: 8px auto 0; padding: 3px 9px; border-radius: 999px; border: 1px solid var(--csnet-line);
        font-size: 11px; letter-spacing: .06em; color: var(--csnet-muted); }
      .source { font-size: 10px; color: var(--csnet-muted); text-align: center; margin-top: 10px; }
    `;
  }

  content(hass) {
    const unit = this.unit;
    const power = num(hass, unit.power);
    const maxPower = Number(this._config.max_power) || 4000;
    const running = isOn(hass, unit.compressor) || (num(hass, unit.compressor_frequency) || 0) > 0;
    const defrost = isOn(hass, unit.defrost);
    const color = defrost ? "var(--csnet-cool)" : "var(--csnet-heat)";
    const share = Math.max(0, Math.min(1, (power || 0) / maxPower));
    const r = 80;
    const length = 2 * Math.PI * r;
    const kw = power !== null && power >= 10000;
    const shown = power === null ? "–" : kw ? fmt(hass, power / 1000, 1) : fmt(hass, power, 0);
    const heatingTank = isOn(hass, this._roles?.dhw?.heating) && num(hass, unit.water_out_hp) !== null;
    const waterTemps = [num(hass, heatingTank ? unit.water_out_hp : unit.water_out), num(hass, unit.water_in)];
    const delta = waterTemps[0] !== null && waterTemps[1] !== null ? waterTemps[0] - waterTemps[1] : null;
    // electricity: the user's meter, else the estimate, else CSNet's record
    const metered = (role) => {
      const attributes = stateOf(hass, unit[role])?.attributes;
      if (attributes?.electricity_source === "estimate") return null;
      const raw = attributes?.electricity_kwh;
      const v = raw === null || raw === undefined || raw === "" ? NaN : Number(raw);
      return Number.isFinite(v) ? v : null;
    };
    const meterToday = Number.isFinite(this._data?.meterToday) ? this._data.meterToday : null;
    const meterMonth = Number.isFinite(this._data?.meterMonth) ? this._data.meterMonth : null;
    const energy = meterToday ?? metered("cop_today") ?? num(hass, unit.energy_today);
    const energyEntity = meterToday !== null ? unit.meter_energy : metered("cop_today") !== null ? unit.cop_today : unit.energy_today;
    const month = meterMonth ?? metered("cop_month") ?? num(hass, unit.server_electricity_month);
    const monthEntity = meterMonth !== null ? unit.meter_energy : metered("cop_month") !== null ? unit.cop_month : unit.server_electricity_month;
    const price = this.price(hass);
    const currency = escapeHtml(hass.config?.currency || "€");
    const heat = num(hass, unit.server_heat_today);
    const heatEntity = unit.server_heat_today;
    // COP: the metered sensor, else heat over the meter's closed hours, else the estimate
    const meterHours = meterKwh(this._data?.meter, "today");
    const heatHours = num(hass, unit.server_heat_today);
    const copFromMeter = num(hass, unit.cop_today) === null && heatHours !== null && meterHours > 0 ? heatHours / meterHours : null;
    const copEntity = num(hass, unit.cop_today) !== null ? unit.cop_today : copFromMeter !== null ? unit.meter_energy : unit.cop_today_estimated;
    const copValue = copFromMeter ?? num(hass, copEntity);
    const status = stateOf(hass, unit.operation_status)?.state;
    const overridden = this._config.power_entity || (unit.meter_power && unit.power === unit.meter_power ? unit.meter_power : null);
    const extra = [];
    const addCost = (label, cost) => {
      if (cost) extra.push([cost.entity, t(hass, label), `${fmt(hass, cost.value, 2)}<span class="unit">${cost.unit ? escapeHtml(cost.unit) : currency}</span>`, "var(--csnet-heat)"]);
    };
    addCost("cost_today", this.cost(hass, unit.cost_today, energy, energyEntity, price));
    if (month > 0) extra.push([monthEntity, t(hass, "this_month"), `${fmt(hass, month, 0)}<span class="unit">kWh</span>`, ""]);
    addCost("cost_month", this.cost(hass, unit.cost_month, month > 0 ? month : null, monthEntity, this.price(hass, this._data?.monthPrice)));
    // the price below the figures is today's: left out when today's cost does not come from it
    const priceShown = price !== null && !unit.cost_today;
    return `
      ${this.title(hass, "heat_pump")}
      <svg class="gauge" viewBox="0 0 200 200" data-entity="${escapeHtml(unit.power || "")}">
        <circle cx="100" cy="100" r="${r}" fill="none" stroke="var(--csnet-line)" stroke-width="12"/>
        <circle cx="100" cy="100" r="${r}" fill="none" stroke="${color}" stroke-width="12" stroke-linecap="round"
          stroke-dasharray="${(share * length).toFixed(1)} ${length.toFixed(1)}" transform="rotate(-90 100 100)"/>
        ${fanSvg(100, 58, 17, running, color)}
        <text x="100" y="122" text-anchor="middle" font-size="44" font-weight="700" fill="${color}">${shown}</text>
        <text x="100" y="146" text-anchor="middle" font-size="14" fill="var(--secondary-text-color)">${kw ? "kW" : "W"}</text>
      </svg>
      <div class="status">${escapeHtml(status || (running ? t(hass, "running") : t(hass, "idle")))}${defrost ? ` · <span class="defrost">${t(hass, "defrost")}</span>` : ""}</div>
      ${this.tariff(hass)}
      <div class="stats">
        <div class="stat" data-entity="${escapeHtml(unit.compressor_frequency || "")}"><div class="label">${t(hass, "compressor")}</div><div class="value">${fmt(hass, num(hass, unit.compressor_frequency), 0)}<span class="unit">Hz</span></div></div>
        <div class="stat" data-entity="${escapeHtml(unit.outdoor || "")}"><div class="label">${t(hass, "outdoor")}</div><div class="value" style="color:var(--csnet-cool)">${fmt(hass, num(hass, unit.outdoor))}<span class="unit">°C</span></div></div>
        <div class="stat" data-entity="${escapeHtml(unit.water_out || "")}"><div class="label">${t(hass, "water_delta")}</div><div class="value">${fmt(hass, delta)}<span class="unit">K</span></div></div>
        <div class="stat" data-entity="${escapeHtml(energyEntity || "")}"><div class="label">${t(hass, "electricity")}</div><div class="value">${fmt(hass, energy)}<span class="unit">kWh</span></div></div>
        <div class="stat" data-entity="${escapeHtml(heatEntity || "")}"><div class="label">${t(hass, "heat")}</div><div class="value" style="color:var(--csnet-heat)">${fmt(hass, heat)}<span class="unit">kWh</span></div></div>
        <div class="stat" data-entity="${escapeHtml(copEntity || "")}"><div class="label">${t(hass, "cop")}</div><div class="value" style="color:var(--csnet-ok)">${fmt(hass, copValue, 2)}</div></div>
        ${extra.map(([id, label, value, color]) => `<div class="stat" data-entity="${escapeHtml(id || "")}"><div class="label">${escapeHtml(label)}</div><div class="value" style="${color ? `color:${color}` : ""}">${value}</div></div>`).join("")}
      </div>
      <div class="source">${overridden ? escapeHtml(t(hass, "power_from", { name: friendly(hass, overridden, overridden) })) : t(hass, "power_estimated")}${priceShown ? ` · ${escapeHtml(t(hass, "price_used", { v: fmt(hass, price, 3), c: hass.config?.currency || "€" }))}` : ""}</div>
    `;
  }
}

// ---------------------------------------------------------------------------
// Water circuit
// ---------------------------------------------------------------------------

class CsnetWaterCircuitCard extends CsnetBaseCard {
  static get minColumns() {
    return 6;
  }

  watched() {
    const ids = [...super.watched()];
    for (const c of this.circuits) ids.push(c.climate, c.demand, c.current_temperature);
    const dhw = this._roles?.dhw;
    if (dhw) ids.push(...Object.values(dhw));
    if (this._roles?.pool) ids.push(this._roles.pool.water_heater);
    return ids;
  }

  css() {
    return `svg.diagram { width: 100%; display: block; } .line { font-size: 12px; margin-top: 8px; }`;
  }

  content(hass) {
    const unit = this.unit;
    const running = isOn(hass, unit.compressor) || (num(hass, unit.compressor_frequency) || 0) > 0;
    const defrost = isOn(hass, unit.defrost);
    const pumping = ["pump_1", "pump_2", "pump_3"].some((p) => isOn(hass, unit[p])) || running;
    // While the heat pump heats the tank its water goes there, not to the
    // circuits: the flow is the exchanger's outlet, not the circuits' one
    const heatingTank = isOn(hass, this._roles?.dhw?.heating) && num(hass, unit.water_out_hp) !== null;
    const flowEntity = heatingTank ? unit.water_out_hp : unit.water_out;
    const targets = [];
    for (const c of this.circuits) {
      const climate = stateOf(hass, c.climate);
      const name = climate?.attributes?.friendly_name || t(hass, "circuit", { n: c.circuit });
      const room = climate?.attributes?.current_temperature ?? num(hass, c.current_temperature);
      targets.push({
        kind: "circuit",
        entity: c.climate,
        name,
        tag: `C${c.circuit}`,
        value: room,
        setpoint: climate?.attributes?.temperature,
        active: isOn(hass, c.demand),
        mixing: c.circuit === 2 && unit.mix_valve ? { valve: num(hass, unit.mix_valve), water: num(hass, unit.water_c2), entity: unit.mix_valve } : null,
        color: c.circuit === 1 ? "var(--csnet-c1)" : "var(--csnet-c2)",
      });
    }
    const dhw = this._roles?.dhw;
    if (dhw) {
      const heater = stateOf(hass, dhw.water_heater);
      targets.push({
        kind: "tank",
        entity: dhw.water_heater,
        name: t(hass, "hot_water"),
        tag: "DHW",
        value: heater?.attributes?.current_temperature,
        setpoint: heater?.attributes?.temperature,
        // heated by the heat pump or by the tank's electric heater
        active: isOn(hass, dhw.heating) || isOn(hass, dhw.electric_heater),
        color: "var(--csnet-bad)",
      });
    }
    const pool = this._roles?.pool;
    if (pool) {
      const heater = stateOf(hass, pool.water_heater);
      targets.push({
        kind: "tank",
        entity: pool.water_heater,
        name: t(hass, "pool"),
        tag: "SWP",
        value: heater?.attributes?.current_temperature,
        setpoint: heater?.attributes?.temperature,
        active: false,
        color: "var(--csnet-cool)",
      });
    }

    const rowHeight = 92;
    const height = Math.max(200, targets.length * rowHeight + 20);
    const midY = height / 2;
    const hydro = { x: 200, y: midY - 60, w: 130, h: 120 };
    const outdoorBox = { x: 12, y: midY - 55, w: 140, h: 110 };
    const hot = "var(--csnet-heat)";
    const pipeClass = pumping ? "flowing" : "";

    let pipes = `<line x1="${outdoorBox.x + outdoorBox.w}" y1="${midY}" x2="${hydro.x}" y2="${midY}" stroke="${hot}" stroke-width="4" opacity=".5" class="${pipeClass}"/>`;
    let boxes = "";
    targets.forEach((target, i) => {
      const y = 10 + i * rowHeight + (height - 20 - targets.length * rowHeight) / 2;
      const box = { x: 470, y, w: 160, h: rowHeight - 14 };
      const cy = box.y + box.h / 2;
      const fromX = hydro.x + hydro.w;
      const fromY = hydro.y + 30 + (i + 0.5) * ((hydro.h - 60) / Math.max(targets.length, 1));
      const midX = 400;
      const stroke = target.active ? target.color : "var(--csnet-line)";
      pipes += `<path d="M${fromX} ${fromY} H${midX - 20} Q${midX} ${fromY} ${midX} ${fromY + (cy > fromY ? 10 : -10)} V${cy + (cy > fromY ? -10 : 10)} Q${midX} ${cy} ${midX + 20} ${cy} H${box.x}"
        fill="none" stroke="${stroke}" stroke-width="4" stroke-linecap="round" class="${target.active ? pipeClass : ""}"/>`;
      if (target.mixing) {
        pipes += `<g data-entity="${escapeHtml(target.mixing.entity)}"><circle cx="${midX}" cy="${cy}" r="17" fill="var(--card-background-color, #fff)" stroke="${target.color}" stroke-width="3"/>
          <text x="${midX}" y="${cy + 4}" text-anchor="middle" font-size="11" font-weight="700" fill="var(--primary-text-color)">${fmt(hass, target.mixing.valve, 0)}%</text>
          <text x="${midX}" y="${cy + 32}" text-anchor="middle" font-size="11" fill="${target.color}">${fmt(hass, target.mixing.water)}°</text></g>`;
      }
      boxes += `<g data-entity="${escapeHtml(target.entity)}">
        <rect x="${box.x}" y="${box.y}" width="${box.w}" height="${box.h}" rx="12" fill="color-mix(in srgb, ${target.color} 10%, transparent)" stroke="${target.color}" stroke-width="${target.active ? 2.5 : 1.2}"/>
        <text x="${box.x + box.w / 2}" y="${box.y + 20}" text-anchor="middle" font-size="10" letter-spacing="1" fill="var(--secondary-text-color)">${escapeHtml(shorten(String(target.name).toUpperCase(), 20))}</text>
        <text x="${box.x + box.w / 2}" y="${box.y + 50}" text-anchor="middle" font-size="28" font-weight="700" fill="var(--primary-text-color)">${fmt(hass, maybeNumber(target.value))}°</text>
        <text x="${box.x + box.w / 2}" y="${box.y + 68}" text-anchor="middle" font-size="10" fill="${target.color}">${target.tag} · ${escapeHtml(t(hass, "setpoint", { v: `${fmt(hass, maybeNumber(target.setpoint))}°` }))}${target.active ? ` · ${t(hass, "demand")}` : ""}</text>
      </g>`;
    });

    const outdoor = num(hass, unit.outdoor);
    const hz = num(hass, unit.compressor_frequency);
    const fanColor = defrost ? "var(--csnet-cool)" : running ? hot : "var(--secondary-text-color)";
    const diagram = `<svg class="diagram" viewBox="0 0 640 ${height}">
      ${pipes}
      <g data-entity="${escapeHtml(unit.compressor_frequency || unit.outdoor || "")}">
        <rect x="${outdoorBox.x}" y="${outdoorBox.y}" width="${outdoorBox.w}" height="${outdoorBox.h}" rx="12" fill="color-mix(in srgb, var(--csnet-cool) 8%, transparent)" stroke="var(--csnet-cool)" stroke-width="1.5"/>
        <text x="${outdoorBox.x + outdoorBox.w / 2}" y="${outdoorBox.y + 18}" text-anchor="middle" font-size="10" letter-spacing="1.5" fill="var(--secondary-text-color)">${t(hass, "outdoor_unit").toUpperCase()}</text>
        <circle cx="${outdoorBox.x + outdoorBox.w / 2}" cy="${midY + 2}" r="24" fill="none" stroke="var(--csnet-line)" stroke-width="2"/>
        ${fanSvg(outdoorBox.x + outdoorBox.w / 2, midY + 2, 19, running, fanColor)}
        <text x="${outdoorBox.x + outdoorBox.w / 2}" y="${outdoorBox.y + outdoorBox.h - 10}" text-anchor="middle" font-size="11" fill="var(--primary-text-color)">${fmt(hass, outdoor)}°C · ${fmt(hass, hz, 0)} Hz${defrost ? ` · ${t(hass, "defrost")}` : ""}</text>
      </g>
      <g data-entity="${escapeHtml(flowEntity || "")}">
        <rect x="${hydro.x}" y="${hydro.y}" width="${hydro.w}" height="${hydro.h}" rx="12" fill="color-mix(in srgb, ${hot} 8%, transparent)" stroke="${hot}" stroke-width="1.5"/>
        <text x="${hydro.x + hydro.w / 2}" y="${hydro.y + 18}" text-anchor="middle" font-size="10" letter-spacing="1.5" fill="var(--secondary-text-color)">${t(hass, "hydro_module").toUpperCase()}</text>
        <text x="${hydro.x + hydro.w / 2}" y="${hydro.y + 40}" text-anchor="middle" font-size="11" fill="var(--secondary-text-color)">${t(hass, "flow")}</text>
        <text x="${hydro.x + hydro.w / 2}" y="${hydro.y + 64}" text-anchor="middle" font-size="24" font-weight="700" fill="${hot}">${fmt(hass, num(hass, flowEntity))}°</text>
        <text x="${hydro.x + hydro.w / 2}" y="${hydro.y + 84}" text-anchor="middle" font-size="11" fill="var(--secondary-text-color)">${t(hass, "return")}</text>
        <text x="${hydro.x + hydro.w / 2}" y="${hydro.y + 106}" text-anchor="middle" font-size="18" font-weight="700" fill="var(--primary-text-color)">${fmt(hass, num(hass, unit.water_in))}°</text>
      </g>
      ${boxes}
    </svg>`;

    const chips = [];
    const chip = (entity, label, cls = "") => {
      if (!entity || !stateOf(hass, entity)) return;
      chips.push(`<span class="chip ${cls} ${isOn(hass, entity) ? "on" : ""}" data-entity="${escapeHtml(entity)}">${escapeHtml(label)}</span>`);
    };
    chip(unit.compressor, t(hass, "compressor"), "heat");
    chip(unit.defrost, t(hass, "defrost"), "cool");
    chip(unit.pump_1, t(hass, "pump", { n: 1 }));
    chip(unit.pump_2, t(hass, "pump", { n: 2 }));
    chip(unit.pump_3, t(hass, "pump", { n: 3 }));
    for (const c of this.circuits) chip(c.demand, `${t(hass, "demand")} C${c.circuit}`, "heat");
    if (dhw) chip(dhw.heating, t(hass, "hot_water"), "heat");
    if (dhw) chip(dhw.electric_heater, t(hass, "tank_heater"), "heat");
    chip(unit.backup_heater, t(hass, "backup_heater"), "heat");
    chip(unit.boiler, t(hass, "boiler"), "heat");

    const facts = [];
    if (num(hass, unit.water_flow) !== null) facts.push(`<span data-entity="${escapeHtml(unit.water_flow)}">${t(hass, "flow_rate", { v: fmt(hass, num(hass, unit.water_flow)) })}</span>`);
    if (num(hass, unit.water_pressure) !== null) facts.push(`<span data-entity="${escapeHtml(unit.water_pressure)}">${t(hass, "pressure", { v: fmt(hass, num(hass, unit.water_pressure), 2) })}</span>`);
    if (num(hass, unit.water_target) !== null) facts.push(`<span data-entity="${escapeHtml(unit.water_target)}">${t(hass, "target")} ${fmt(hass, num(hass, unit.water_target))} °C</span>`);

    return `${this.title(hass, "water_circuit")}${diagram}<div class="chips">${chips.join("")}</div>${facts.length ? `<div class="line muted">${facts.join(" · ")}</div>` : ""}`;
  }

  getCardSize() {
    return 5;
  }
}

// ---------------------------------------------------------------------------
// Heating curve
// ---------------------------------------------------------------------------

class CsnetHeatingCurveCard extends CsnetBaseCard {
  static get minColumns() {
    return 6;
  }

  static editorSchema() {
    return [
      { name: "title", selector: { text: {} } },
      { name: "days", selector: { number: { min: 0, max: 365, step: 1, mode: "box" } } },
    ];
  }

  watched() {
    const ids = [...super.watched()];
    for (const c of this.circuits) ids.push(c.curve, c.climate);
    return ids;
  }

  get days() {
    return Number(this._config.days ?? 30);
  }

  dataKey() {
    const unit = this.unit;
    const outdoor = unit.outdoor_average || unit.outdoor;
    return this.days > 0 && unit.water_target && outdoor ? `${unit.water_target}|${outdoor}|${this.days}` : null;
  }

  refreshMs() {
    return 30 * 60000;
  }

  /** The unit's water target against the average outdoor temperature, hourly. */
  async fetchData(hass) {
    const unit = this.unit;
    const outdoorId = unit.outdoor_average || unit.outdoor;
    const stats = await statistics(hass, [unit.water_target, outdoorId], Date.now() - this.days * 86400000, "hour", ["mean"]);
    const outdoorByHour = new Map((stats[outdoorId] || []).filter((r) => Number.isFinite(r.mean)).map((r) => [r.start, r.mean]));
    return (stats[unit.water_target] || [])
      .filter((r) => Number.isFinite(r.mean) && outdoorByHour.has(r.start))
      .map((r) => ({ at: r.start, outdoor: outdoorByHour.get(r.start), water: r.mean }));
  }

  css() {
    return `${CHART_CSS}
      .layout { display: flex; flex-wrap: wrap; gap: 12px 18px; align-items: stretch; }
      .side { flex: 1 1 150px; min-width: 150px; }
      .chart { flex: 3 1 300px; min-width: 260px; }
      .chart svg { width: 100%; display: block; }
      .row { display: flex; justify-content: space-between; font-size: 13px; padding: 5px 0; border-bottom: 1px solid var(--csnet-line); cursor: pointer; }
      .row b { font-variant-numeric: tabular-nums; }
      .label-small { font-size: 10px; letter-spacing: .14em; text-transform: uppercase; color: var(--csnet-muted); }
    `;
  }

  content(hass) {
    const unit = this.unit;
    const outdoorId = unit.outdoor_average || unit.outdoor;
    const outdoor = num(hass, outdoorId);
    const target = num(hass, unit.water_target);
    const flow = num(hass, unit.water_out);
    const afterValve = unit.mix_valve ? num(hass, unit.water_c2) : null;
    const curves = this.circuits
      .filter((c) => c.curve && stateOf(hass, c.curve))
      .map((c) => {
        const s = stateOf(hass, c.curve);
        const climate = stateOf(hass, c.climate);
        return {
          circuit: c.circuit,
          entity: c.curve,
          name: climate?.attributes?.friendly_name || t(hass, "circuit", { n: c.circuit }),
          color: c.circuit === 1 ? "var(--csnet-c1)" : "var(--csnet-c2)",
          points: Array.isArray(s.attributes.curve) ? s.attributes.curve : [],
          value: num(hass, c.curve),
          at: s.attributes.outdoor_temperature,
        };
      });
    const history = Array.isArray(this._data) ? this._data : [];
    const days = this.days;

    // axes
    const xs = [-20, 25, ...history.map((p) => p.outdoor), ...(outdoor !== null ? [outdoor] : [])];
    const ys = [15, 60, ...history.map((p) => p.water), ...curves.flatMap((c) => c.points.map((p) => p[1])), target, flow, afterValve].filter(Number.isFinite);
    const x0 = Math.floor(Math.min(...xs) / 5) * 5;
    const x1 = Math.ceil(Math.max(...xs) / 5) * 5;
    const y0 = Math.floor(Math.min(...ys) / 10) * 10;
    const y1 = Math.ceil((Math.max(...ys) + 4) / 10) * 10;
    const W = 600;
    const H = 300;
    const pad = { l: 34, r: 12, t: 12, b: 26 };
    const sx = (v) => pad.l + ((v - x0) / (x1 - x0)) * (W - pad.l - pad.r);
    const sy = (v) => H - pad.b - ((v - y0) / (y1 - y0)) * (H - pad.t - pad.b);
    let grid = "";
    for (let x = x0; x <= x1; x += 5) {
      grid += `<line x1="${sx(x)}" x2="${sx(x)}" y1="${pad.t}" y2="${H - pad.b}" stroke="var(--csnet-line)" stroke-width="${x === 0 ? 1.4 : 0.6}"/>
        <text x="${sx(x)}" y="${H - 8}" text-anchor="middle" font-size="10" fill="var(--secondary-text-color)">${x}°</text>`;
    }
    for (let y = y0; y <= y1; y += 10) {
      grid += `<line x1="${pad.l}" x2="${W - pad.r}" y1="${sy(y)}" y2="${sy(y)}" stroke="var(--csnet-line)" stroke-width=".6"/>
        <text x="${pad.l - 6}" y="${sy(y) + 3}" text-anchor="end" font-size="10" fill="var(--secondary-text-color)">${y}°</text>`;
    }
    // last 3 days darker and warmer than the older points
    const recent = Date.now() - 3 * 86400000;
    const older = history.filter((p) => p.at < recent);
    const latest = history.filter((p) => p.at >= recent);
    const dots =
      older.map((p) => `<circle cx="${sx(p.outdoor).toFixed(1)}" cy="${sy(p.water).toFixed(1)}" r="2.3" fill="var(--secondary-text-color)" opacity=".22"/>`).join("") +
      latest.map((p) => `<circle cx="${sx(p.outdoor).toFixed(1)}" cy="${sy(p.water).toFixed(1)}" r="3" fill="var(--csnet-recent)" opacity=".6"/>`).join("");
    const lines = curves
      .map((c) => {
        if (!c.points.length) return "";
        const d = c.points.map((p, i) => `${i ? "L" : "M"}${sx(p[0]).toFixed(1)} ${sy(p[1]).toFixed(1)}`).join(" ");
        const anchor = c.points[Math.min(1, c.points.length - 1)];
        const now = c.value !== null && c.at !== null && c.at !== undefined
          ? `<circle cx="${sx(c.at)}" cy="${sy(c.value)}" r="6" fill="${c.color}" stroke="var(--card-background-color, #fff)" stroke-width="2"/>`
          : "";
        return `<g data-entity="${escapeHtml(c.entity)}"><path d="${d}" fill="none" stroke="${c.color}" stroke-width="3" stroke-linejoin="round"/>
          <text x="${sx(anchor[0]) + 4}" y="${Math.max(pad.t + 10, sy(anchor[1]) - 9)}" font-size="11" font-weight="600" fill="${c.color}">C${c.circuit} · ${escapeHtml(shorten(c.name, 28))}</text>${now}</g>`;
      })
      .join("");
    let markers = "";
    if (outdoor !== null && flow !== null) {
      markers += `<g data-entity="${escapeHtml(unit.water_out)}"><rect x="${sx(outdoor) - 4}" y="${sy(flow) - 4}" width="8" height="8" fill="var(--csnet-flow)" transform="rotate(45 ${sx(outdoor)} ${sy(flow)})"/></g>`;
    }
    if (outdoor !== null && afterValve !== null) {
      markers += `<g data-entity="${escapeHtml(unit.water_c2)}"><circle cx="${sx(outdoor)}" cy="${sy(afterValve)}" r="5" fill="var(--csnet-c2)" stroke="var(--card-background-color, #fff)" stroke-width="1.5"/></g>`;
    }
    if (outdoor !== null && target !== null) {
      markers += `<g data-entity="${escapeHtml(unit.water_target)}"><circle cx="${sx(outdoor)}" cy="${sy(target)}" r="8" fill="none" stroke="var(--primary-text-color)" stroke-width="2"/>
        <text x="${sx(outdoor) + 10}" y="${sy(target) + 20}" font-size="10" fill="var(--primary-text-color)">${t(hass, "unit_target")}</text></g>`;
    }
    const chart = `<svg viewBox="0 0 ${W} ${H}">${grid}${dots}${lines}${markers}</svg>`;

    const legendItems = [["var(--primary-text-color)", t(hass, "unit_target")]];
    if (flow !== null) legendItems.push(["var(--csnet-flow)", t(hass, "actual_flow")]);
    if (afterValve !== null) legendItems.push(["var(--csnet-c2)", t(hass, "after_valve")]);
    if (latest.length) legendItems.push(["var(--csnet-recent)", t(hass, "last_3_days")]);
    if (older.length) legendItems.push(["var(--secondary-text-color)", t(hass, "before_days", { d: days })]);

    const rows = [
      [t(hass, "actual_flow"), flow, unit.water_out],
      [t(hass, "return"), num(hass, unit.water_in), unit.water_in],
      ...(afterValve !== null ? [[t(hass, "after_valve"), afterValve, unit.water_c2, "var(--csnet-c2)"]] : []),
      ...curves.map((c) => [t(hass, "curve_of", { name: `C${c.circuit}` }), c.value, c.entity, c.color]),
    ]
      .filter((r) => r[2])
      .map((r) => `<div class="row" data-entity="${escapeHtml(r[2])}"><span>${escapeHtml(r[0])}</span><b style="${r[3] ? `color:${r[3]}` : ""}">${fmt(hass, r[1])}°</b></div>`)
      .join("");

    const notes = [];
    if (curves.length) notes.push(t(hass, "curve_note"));
    else notes.push(t(hass, "no_curve"));
    if (curves.length > 1 && unit.mix_valve) notes.push(t(hass, "mixing_note"));
    if (history.length) notes.push(t(hass, "history_note", { d: days }));

    return `${this.title(hass, "heating_curve")}
      <div class="layout">
        <div class="side">
          <div class="label-small">${t(hass, "water_target_now")}</div>
          <div class="big" data-entity="${escapeHtml(unit.water_target || "")}">${fmt(hass, target, 0)}<span class="unit">°C</span></div>
          <div class="muted" style="font-size:12px;margin:2px 0 10px">${escapeHtml(t(hass, "for_outdoor", { v: `${fmt(hass, outdoor)} °C` }))}</div>
          ${rows}
        </div>
        <div class="chart">${chart}${legend(legendItems)}</div>
      </div>
      <div class="note">${notes.map(escapeHtml).join("<br>")}</div>`;
  }

  getCardSize() {
    return 6;
  }
}

// ---------------------------------------------------------------------------
// Performance (COP)
// ---------------------------------------------------------------------------

class CsnetPerformanceCard extends CsnetBaseCard {
  static editorSchema() {
    return [{ name: "title", selector: { text: {} } }, heatSourceField()];
  }

  css() {
    return `
      .now { display: flex; align-items: center; gap: 16px; }
      .now svg { width: 120px; flex: none; }
      .period { padding: 10px 0; border-top: 1px solid var(--csnet-line); cursor: pointer; }
      .period .head { display: flex; justify-content: space-between; align-items: baseline; }
      .period .name { font-size: 11px; letter-spacing: .14em; text-transform: uppercase; color: var(--csnet-muted); }
      .period .cop { font-size: 26px; font-weight: 700; color: var(--csnet-ok); font-variant-numeric: tabular-nums; }
      .bar { display: flex; height: 6px; border-radius: 3px; overflow: hidden; margin: 6px 0 4px; background: var(--csnet-line); }
      .bar .e { background: var(--csnet-heat); }
      .bar .a { background: var(--csnet-ok); }
      .detail { font-size: 11px; color: var(--csnet-muted); }
      .period .cops { display: flex; gap: 14px; align-items: baseline; }
      .period .src { font-size: 10px; color: var(--csnet-muted); margin-right: 4px; }
    `;
  }

  // the meter's history, for the periods its COP sensors have not measured from their start
  dataKey() {
    return this.unit.meter_energy || null;
  }

  async fetchData(hass) {
    return meterPeriods(hass, this.unit.meter_energy);
  }

  /** COP of a period: the metered sensor, else heat over the meter's history, else the server's heat and electricity. */
  period(hass, copRole, heatRole, electricityRole, key, unit = this.unit) {
    const cop = stateOf(hass, unit[copRole]);
    const fromCop = cop && num(hass, unit[copRole]) !== null
      ? { entity: unit[copRole], cop: num(hass, unit[copRole]), heat: cop.attributes.heat_kwh, electricity: cop.attributes.electricity_kwh }
      : null;
    // the COP with the electricity of the user's meter comes first
    if (fromCop && cop.attributes.electricity_source !== "estimate") return fromCop;
    const heat = num(hass, unit[heatRole]);
    const metered = meterKwh(this._data, key);
    if (heat !== null && metered > 0) return { entity: unit.meter_energy, cop: heat / metered, heat, electricity: metered };
    const electricity = num(hass, unit[electricityRole]);
    if (heat !== null && electricity) return { entity: unit[heatRole], cop: heat / electricity, heat, electricity };
    // without a meter or the electricity CSNet records: the COP with the estimated electricity
    if (fromCop) return fromCop;
    // no electricity figure (no meter, no pulse meter): the heat alone
    if (heat !== null) return { entity: unit[heatRole], cop: null, heat, electricity: null };
    return null;
  }

  content(hass) {
    const unit = this.unit;
    const running = isOn(hass, unit.compressor) || (num(hass, unit.compressor_frequency) || 0) > 0;
    const copNow = running ? num(hass, unit.cop_now) : null;
    const share = Math.max(0, Math.min(1, (copNow || 0) / 6));
    const arc = Math.PI * 45;
    const both = this.heatSource === "both";
    const counter = both ? this.unitFor("unit_counter") : null;
    const periodsOf = (u) => ({
      today: this.period(hass, "cop_today", "server_heat_today", "energy_today", "today", u) || (num(hass, u.cop_today_estimated) !== null ? { entity: u.cop_today_estimated, cop: num(hass, u.cop_today_estimated) } : null),
      yesterday: this.period(hass, "cop_yesterday", "server_heat_yesterday", "server_electricity_yesterday", "yesterday", u),
      this_month: this.period(hass, "cop_month", "server_heat_month", "server_electricity_month", "this_month", u),
      last_month: this.period(hass, "cop_last_month", "", "", "last_month", u),
    });
    const main = periodsOf(unit);
    // with both sources: the unit counter's COP beside CSNet's
    const second = counter ? periodsOf(counter) : {};
    const periods = Object.entries(main).filter(([, p]) => p && (Number.isFinite(p.cop) || Number.isFinite(p.heat)));
    const label = (source) => (both ? `<span class="src">${escapeHtml(t(hass, source))}</span>` : "");
    const rows = periods
      .map(([key, p]) => {
        if (!Number.isFinite(p.cop)) {
          return `<div class="period" data-entity="${escapeHtml(p.entity)}">
            <div class="head"><span class="name">${t(hass, key)}</span><span class="cop" style="color:var(--csnet-heat)">${fmt(hass, p.heat, 1)}<span class="unit">kWh</span></span></div>
            <div class="detail">${escapeHtml(t(hass, "heat_produced"))}</div></div>`;
        }
        const electricityShare = p.cop > 0 ? Math.min(1, 1 / p.cop) : 1;
        const detail = Number.isFinite(p.heat) && Number.isFinite(p.electricity)
          ? `${t(hass, "heat_electricity", { h: fmt(hass, p.heat, 1), e: fmt(hass, p.electricity, 1) })} · ${t(hass, "from_air", { p: fmt(hass, (1 - electricityShare) * 100, 0) })}`
          : t(hass, "from_air", { p: fmt(hass, (1 - electricityShare) * 100, 0) });
        return `<div class="period" data-entity="${escapeHtml(p.entity)}">
          <div class="head"><span class="name">${t(hass, key)}</span><span class="cops">${label("from_csnet")}<span class="cop">${fmt(hass, p.cop, 2)}</span>${
            Number.isFinite(second[key]?.cop) ? `<span data-entity="${escapeHtml(second[key].entity || "")}">${label("from_unit_counter")}<span class="cop">${fmt(hass, second[key].cop, 2)}</span></span>` : ""
          }</span></div>
          <div class="bar"><div class="e" style="width:${(electricityShare * 100).toFixed(1)}%"></div><div class="a" style="width:${((1 - electricityShare) * 100).toFixed(1)}%"></div></div>
          <div class="detail">${escapeHtml(detail)}</div></div>`;
      })
      .join("");
    return `${this.title(hass, "performance")}
      <div class="now" data-entity="${escapeHtml(unit.cop_now || "")}">
        <svg viewBox="0 0 110 64">
          <path d="M10 55 A45 45 0 0 1 100 55" fill="none" stroke="var(--csnet-line)" stroke-width="9" stroke-linecap="round"/>
          <path d="M10 55 A45 45 0 0 1 100 55" fill="none" stroke="var(--csnet-ok)" stroke-width="9" stroke-linecap="round" stroke-dasharray="${(share * arc).toFixed(1)} ${arc.toFixed(1)}"/>
          <text x="55" y="54" text-anchor="middle" font-size="20" font-weight="700" fill="var(--primary-text-color)">${fmt(hass, copNow, 1)}</text>
        </svg>
        <div><div class="name muted" style="font-size:11px;letter-spacing:.14em;text-transform:uppercase">${t(hass, "cop_now")}</div>
        <div>${running ? `${fmt(hass, num(hass, unit.heat_power), 0)} W ${t(hass, "heat").toLowerCase()}` : t(hass, "compressor_off")}</div></div>
      </div>
      ${rows}
      ${periods.some(([, p]) => !Number.isFinite(p.cop)) ? `<div class="note">${escapeHtml(t(hass, unit.meter_energy ? "meter_no_history" : "heat_only"))}</div>` : ""}`;
  }
}

// ---------------------------------------------------------------------------
// System health
// ---------------------------------------------------------------------------

class CsnetSystemHealthCard extends CsnetBaseCard {
  static editorSchema() {
    return [
      { name: "title", selector: { text: {} } },
      { name: "pressure_min", selector: { number: { min: 0, max: 10, step: 0.1, mode: "box" } } },
      { name: "pressure_max", selector: { number: { min: 0, max: 10, step: 0.1, mode: "box" } } },
    ];
  }

  watched() {
    return [...super.watched(), ...Object.values(this._roles?.gateway || {})];
  }

  showsOfflineBanner() {
    return false;
  }

  css() {
    return `
      .headline { text-align: center; font-size: 22px; font-weight: 700; margin-bottom: 10px; }
      .item { display: flex; gap: 10px; align-items: center; padding: 8px 10px; border-radius: 10px; margin-top: 6px; background: color-mix(in srgb, var(--csnet-ok) 8%, transparent); cursor: pointer; }
      .item.warn { background: color-mix(in srgb, var(--csnet-warn) 14%, transparent); }
      .item.bad { background: color-mix(in srgb, var(--csnet-bad) 14%, transparent); }
      .item.info { background: color-mix(in srgb, var(--csnet-cool) 10%, transparent); }
      .dot { width: 9px; height: 9px; border-radius: 50%; background: var(--csnet-ok); flex: none; }
      .warn .dot { background: var(--csnet-warn); } .bad .dot { background: var(--csnet-bad); } .info .dot { background: var(--csnet-cool); }
      .item .name { font-size: 13px; }
      .item .detail { font-size: 11px; color: var(--csnet-muted); }
      .item .text { flex: 1; }
    `;
  }

  content(hass) {
    const unit = this.unit;
    const gateway = this._roles?.gateway || {};
    const items = [];
    const add = (level, name, detail, entity) => {
      // nothing to say about a sensor without a reading (CSNet unreachable: its own item says so)
      if (entity && (!stateOf(hass, entity) || stateOf(hass, entity).state === "unavailable")) return;
      items.push({ level, name, detail, entity });
    };
    const alarms = num(hass, unit.active_alarms);
    if (unit.active_alarms) add(alarms ? "bad" : "ok", t(hass, "alarms"), alarms ? t(hass, "active_alarms", { n: alarms }) : t(hass, "no_alarm"), unit.active_alarms);
    if (gateway.connectivity) {
      const conn = stateOf(hass, gateway.connectivity)?.state;
      const last = stateOf(hass, gateway.last_communication)?.state;
      const wifi = num(hass, gateway.wifi_signal);
      const bad = conn && /off|disconn|offline|lost/i.test(conn);
      const detail = [conn, last ? t(hass, "last_seen", { v: relativeTime(hass, last) }) : "", wifi !== null ? `${fmt(hass, wifi, 0)} dBm` : ""].filter(Boolean).join(" · ");
      add(bad ? "bad" : "ok", t(hass, "gateway"), detail, gateway.connectivity);
    }
    const connection = stateOf(hass, unit.cloud_connection);
    if (connection && (connection.state === "on" || connection.state === "off")) {
      const a = connection.attributes || {};
      const failedToday = Number(a.failed_polls_today) || 0;
      const detail =
        connection.state === "on"
          ? [t(hass, "connected"), a.response_time != null ? t(hass, "answer_in", { v: fmt(hass, a.response_time, 2) }) : "", failedToday ? t(hass, "failed_today", { n: failedToday }) : ""]
          : [problemText(hass, connection), a.last_success ? t(hass, "last_seen", { v: relativeTime(hass, a.last_success) }) : ""];
      // a failed poll now and then is normal: only a connection down now needs a look
      add(connection.state === "off" ? "bad" : "ok", t(hass, "cloud"), detail.filter(Boolean).join(" · "), unit.cloud_connection);
    }
    if (unit.central_control) add("ok", t(hass, "central_control"), stateOf(hass, unit.central_control)?.state, unit.central_control);
    if (unit.central_control) {
      // off: the unit is not set to "Total" and may ignore what CSNet Home sends it
      const central = stateOf(hass, unit.central_control)?.state;
      if (central === "off") add("bad", t(hass, "central_control"), t(hass, "central_not_total"), unit.central_control);
      else if (central === "on") add("ok", t(hass, "central_control"), t(hass, "central_total"), unit.central_control);
    }
    if (unit.defrost) add(isOn(hass, unit.defrost) ? "info" : "ok", t(hass, "defrost"), isOn(hass, unit.defrost) ? t(hass, "running") : t(hass, "idle"), unit.defrost);
    for (const [role, label] of [["backup_heater", "backup_heater"], ["boiler", "boiler"]]) {
      if (unit[role] && isOn(hass, unit[role])) add("info", t(hass, label), t(hass, "running"), unit[role]);
    }
    const pressure = num(hass, unit.water_pressure);
    if (pressure !== null) {
      const min = this._config.pressure_min;
      const max = this._config.pressure_max;
      const known = min !== undefined && min !== null && max !== undefined && max !== null;
      const outside = known && (pressure < Number(min) || pressure > Number(max));
      add(outside ? "warn" : "ok", t(hass, "water_pressure"), `${fmt(hass, pressure, 2)} bar${known ? ` · ${t(hass, "expected_range", { a: fmt(hass, Number(min)), b: fmt(hass, Number(max)) })}` : ""}`, unit.water_pressure);
    }
    const toCheck = items.filter((i) => i.level === "warn" || i.level === "bad").length;
    const software = [stateOf(hass, unit.lcd_software)?.state, stateOf(hass, unit.indoor_board_software)?.state].filter((v) => v && v !== "unknown" && v !== "unavailable");
    return `${this.title(hass, "system_health")}
      <div class="headline" style="color:${toCheck ? "var(--csnet-warn)" : "var(--csnet-ok)"}">${toCheck ? t(hass, "to_check", { n: toCheck }) : t(hass, "all_good")}</div>
      ${items
        .map((i) => `<div class="item ${i.level}" data-entity="${escapeHtml(i.entity || "")}"><span class="dot"></span><div class="text"><div class="name">${escapeHtml(i.name)}</div><div class="detail">${escapeHtml(i.detail || "")}</div></div></div>`)
        .join("")}
      ${software.length ? `<div class="note">${t(hass, "software")}: ${software.map(escapeHtml).join(" · ")}</div>` : ""}`;
  }
}

// ---------------------------------------------------------------------------
// Refrigerant circuit
// ---------------------------------------------------------------------------

const REFRIGERANT_ROWS = [
  ["compressor_frequency", "compressor", "Hz", 0, 120, 0, "var(--csnet-heat)"],
  ["compressor_current", "current", "A", 0, 30, 1, "var(--csnet-heat)"],
  ["discharge_temperature", "discharge", "°C", 0, 110, 0, "var(--csnet-bad)"],
  ["evaporator_temperature", "evaporator", "°C", -30, 30, 0, "var(--csnet-cool)"],
  ["gas_temperature", "gas", "°C", -30, 110, 0, "var(--csnet-heat)"],
  ["liquid_temperature", "liquid", "°C", -30, 70, 0, "var(--csnet-cool)"],
  ["discharge_pressure", "high_pressure", "bar", 0, 45, 1, "var(--csnet-bad)"],
  ["suction_pressure", "low_pressure", "bar", 0, 20, 1, "var(--csnet-cool)"],
  ["expansion_valve", "expansion_valve", "%", 0, 100, 0, "var(--secondary-text-color)"],
  ["outdoor_fan_rpm", "fan", "rpm", 0, 1200, 0, "var(--secondary-text-color)"],
];

class CsnetRefrigerantCard extends CsnetBaseCard {
  css() {
    return `
      .r { padding: 6px 0; cursor: pointer; }
      .r .head { display: flex; justify-content: space-between; font-size: 12px; }
      .r .head b { font-variant-numeric: tabular-nums; }
      .track { height: 5px; border-radius: 3px; background: var(--csnet-line); overflow: hidden; margin-top: 4px; }
      .track div { height: 100%; border-radius: 3px; }
    `;
  }

  content(hass) {
    const unit = this.unit;
    const rows = REFRIGERANT_ROWS.filter(([role]) => unit[role] && num(hass, unit[role]) !== null)
      .map(([role, label, suffix, min, max, digits, color]) => {
        const value = num(hass, unit[role]);
        const share = Math.max(0, Math.min(1, (value - min) / (max - min)));
        const shownUnit = stateOf(hass, unit[role])?.attributes?.unit_of_measurement || suffix;
        return `<div class="r" data-entity="${escapeHtml(unit[role])}"><div class="head"><span>${t(hass, label)}</span><b>${fmt(hass, value, digits)} ${escapeHtml(shownUnit)}</b></div>
          <div class="track"><div style="width:${(share * 100).toFixed(1)}%;background:${color}"></div></div></div>`;
      })
      .join("");
    return `${this.title(hass, "refrigerant")}${rows}`;
  }
}

// ---------------------------------------------------------------------------
// Temperatures over the last hours
// ---------------------------------------------------------------------------

class CsnetTemperaturesCard extends CsnetBaseCard {
  static get minColumns() {
    return 6;
  }

  static editorSchema() {
    return [
      { name: "title", selector: { text: {} } },
      { name: "hours", selector: { number: { min: 3, max: 240, step: 1, mode: "box" } } },
    ];
  }

  get hours() {
    return Number(this._config.hours ?? 24);
  }

  lines() {
    const unit = this.unit;
    return [
      ["water_out", "flow", "var(--csnet-flow)", 2.4],
      ["water_in", "return", "var(--csnet-return)", 1.6],
      ["water_c2", "after_valve", "var(--csnet-c2)", 1.6],
      ["water_target", "target", "var(--primary-text-color)", 1.4, "5 4"],
      ["outdoor", "outdoor", "var(--csnet-cool)", 1.8],
    ].filter(([role]) => unit[role] && (role !== "water_c2" || unit.mix_valve));
  }

  dataKey() {
    const unit = this.unit;
    const ids = [...this.lines().map(([role]) => unit[role]), unit.compressor_frequency].filter(Boolean);
    return ids.length ? `${ids.join("|")}|${this.hours}` : null;
  }

  refreshMs() {
    return 5 * 60000;
  }

  async fetchData(hass) {
    const unit = this.unit;
    const start = Date.now() - this.hours * 3600000;
    const ids = [...this.lines().map(([role]) => unit[role]), unit.compressor_frequency];
    return { start, stats: await statistics(hass, ids, start, this.hours > 48 ? "hour" : "5minute", ["mean"]) };
  }

  css() {
    return CHART_CSS;
  }

  content(hass) {
    const unit = this.unit;
    const data = this._data && !this._data.error ? this._data : { start: Date.now() - this.hours * 3600000, stats: {} };
    const x1 = Date.now();
    const x0 = data.start;
    const points = (id) => (data.stats[id] || []).map((r) => [r.start, r.mean]);
    const series = this.lines().map(([role, , color, width, dash]) => ({ points: points(unit[role]), color, width, dash }));
    const temps = series.flatMap((s) => s.points.map((p) => p[1]));
    const [lmin, lmax] = niceRange(temps.length ? temps : [0, 50], 10);
    const hz = points(unit.compressor_frequency);
    const right = hz.length ? { min: 0, max: Math.max(60, niceRange(hz.map((p) => p[1]), 20)[1]), step: 20, suffix: "" } : null;
    if (hz.length) series.unshift({ points: hz, color: "var(--csnet-compressor)", width: 1, fill: true, fillOpacity: 0.25, axis: "right", opacity: 0.6 });
    const ticks = [];
    const tickStep = this.hours > 48 ? 24 * 3600000 : this.hours > 12 ? 6 * 3600000 : 3600000 * 2;
    for (let at = Math.ceil(x0 / tickStep) * tickStep; at <= x1; at += tickStep) ticks.push([at, this.hours > 48 ? dayLabel(hass, at) : hourLabel(hass, at)]);
    const chart = timeChart(hass, { x0, x1, series, left: { min: lmin, max: lmax, step: 10, suffix: "°" }, right, ticks });
    const items = this.lines().map(([role, label, color, , dash]) => [color, `${t(hass, label)}: ${fmt(hass, num(hass, unit[role]))} °C`, dash]);
    if (hz.length) items.push(["var(--csnet-compressor)", `${t(hass, "compressor")}: ${fmt(hass, num(hass, unit.compressor_frequency), 0)} Hz`]);
    return `${this.title(hass, "temperatures")}${legend(items)}${chart}`;
  }
}

// ---------------------------------------------------------------------------
// What ran over the last hours
// ---------------------------------------------------------------------------

class CsnetActivityCard extends CsnetBaseCard {
  static get minColumns() {
    return 6;
  }

  static editorSchema() {
    return [
      { name: "title", selector: { text: {} } },
      { name: "hours", selector: { number: { min: 1, max: 168, step: 1, mode: "box" } } },
    ];
  }

  get hours() {
    return Number(this._config.hours ?? 24);
  }

  rows() {
    const hass = this._localHass(this._hass);
    const unit = this.unit;
    const rows = [
      [unit.compressor, t(hass, "compressor"), "var(--csnet-heat)"],
      [unit.defrost, t(hass, "defrost"), "var(--csnet-cool)"],
      ...this.circuits.map((c) => [c.demand, t(hass, "demand_of", { name: friendly(hass, c.climate, `C${c.circuit}`) }), c.circuit === 1 ? "var(--csnet-c1)" : "var(--csnet-c2)"]),
      [this._roles?.dhw?.heating, t(hass, "hot_water"), "var(--csnet-bad)"],
      [this._roles?.dhw?.electric_heater, t(hass, "tank_heater"), "var(--csnet-bad)"],
      [unit.pump_1, t(hass, "pump", { n: 1 }), "var(--csnet-ok)"],
      [unit.pump_2, t(hass, "pump", { n: 2 }), "var(--csnet-ok)"],
      [unit.pump_3, t(hass, "pump", { n: 3 }), "var(--csnet-ok)"],
      [unit.backup_heater, t(hass, "backup_heater"), "var(--csnet-bad)"],
      [unit.boiler, t(hass, "boiler"), "var(--csnet-bad)"],
    ];
    return rows.filter(([id]) => id && stateOf(hass, id));
  }

  dataKey() {
    const ids = this.rows().map(([id]) => id);
    return ids.length ? `${ids.join("|")}|${this.hours}` : null;
  }

  refreshMs() {
    return 5 * 60000;
  }

  async fetchData(hass) {
    const start = Date.now() - this.hours * 3600000;
    return { start, periods: await onPeriods(hass, this.rows().map(([id]) => id), start) };
  }

  css() {
    return `
      .tl { display: grid; grid-template-columns: minmax(90px, 28%) 1fr auto; gap: 6px 10px; align-items: center; font-size: 12px; }
      .tl .name { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; cursor: pointer; }
      .tl .bar { position: relative; height: 14px; border-radius: 4px; background: var(--csnet-line); overflow: hidden; cursor: pointer; }
      .tl .bar span { position: absolute; top: 0; bottom: 0; border-radius: 2px; }
      .tl .total { font-variant-numeric: tabular-nums; color: var(--csnet-muted); text-align: right; }
      .axis { display: flex; justify-content: space-between; font-size: 10px; color: var(--csnet-muted); margin: 4px 0 0 calc(28% + 10px); padding-right: 60px; }
    `;
  }

  content(hass) {
    const data = this._data && !this._data.error ? this._data : null;
    const x1 = Date.now();
    const x0 = data ? data.start : x1 - this.hours * 3600000;
    const span = x1 - x0;
    const duration = (ms) => {
      const minutes = Math.round(ms / 60000);
      return minutes >= 60 ? `${Math.floor(minutes / 60)} h ${String(minutes % 60).padStart(2, "0")}` : `${minutes} min`;
    };
    const rows = this.rows()
      .map(([id, label, color]) => {
        const periods = data?.periods?.[id] || [];
        const total = periods.reduce((sum, [a, b]) => sum + (b - a), 0);
        const spans = periods
          .map(([a, b]) => `<span style="left:${(((a - x0) / span) * 100).toFixed(2)}%;width:${Math.max(0.3, ((b - a) / span) * 100).toFixed(2)}%;background:${color}"></span>`)
          .join("");
        return `<div class="name" data-entity="${escapeHtml(id)}" title="${escapeHtml(label)}">${escapeHtml(label)}</div>
          <div class="bar" data-entity="${escapeHtml(id)}">${spans}</div><div class="total">${data ? duration(total) : "…"}</div>`;
      })
      .join("");
    const marks = [0, 0.25, 0.5, 0.75, 1].map((f) => `<span>${escapeHtml(hourLabel(hass, x0 + f * span))}</span>`).join("");
    return `${this.title(hass, "activity")}<div class="tl">${rows}</div><div class="axis">${marks}</div>`;
  }
}

// ---------------------------------------------------------------------------
// Energy per day
// ---------------------------------------------------------------------------

/** The electricity entity with long-term statistics: the user's meter, else what CSNet records. */
function electricityEntity(unit) {
  return unit.meter_energy || unit.energy_today;
}

class CsnetDailyEnergyCard extends CsnetBaseCard {
  static get minColumns() {
    return 6;
  }

  static editorSchema() {
    return [
      { name: "title", selector: { text: {} } },
      { name: "days", selector: { number: { min: 3, max: 90, step: 1, mode: "box" } } },
      heatSourceField(),
    ];
  }

  get days() {
    return Number(this._config.days ?? 14);
  }

  /** The heat entities drawn: [key, entity], the unit counter's second when both are shown. */
  heatEntities() {
    if (this.heatSource === "both") {
      return [
        ["heat", this.unitFor("csnet").server_heat_today],
        ["heat2", this.unitFor("unit_counter").server_heat_today],
      ].filter(([, id]) => id);
    }
    return [["heat", this.unit.server_heat_today]].filter(([, id]) => id);
  }

  dataKey() {
    const unit = this.unit;
    const ids = [electricityEntity(unit), ...this.heatEntities().map(([, id]) => id), unit.outdoor].filter(Boolean);
    return ids.length ? `${ids.join("|")}|${this.days}` : null;
  }

  refreshMs() {
    return 30 * 60000;
  }

  async fetchData(hass) {
    const unit = this.unit;
    const start = startOfDay(Date.now() - (this.days - 1) * 86400000);
    const heats = this.heatEntities();
    const stats = await statistics(hass, [electricityEntity(unit), ...heats.map(([, id]) => id), unit.outdoor], start, "day", ["change", "mean"]);
    const byDay = new Map();
    const day = (ms) => startOfDay(ms);
    const put = (id, key, field) => {
      for (const row of stats[id] || []) {
        if (!Number.isFinite(row[field])) continue;
        const entry = byDay.get(day(row.start)) || { at: day(row.start) };
        entry[key] = row[field];
        byDay.set(entry.at, entry);
      }
    };
    put(electricityEntity(unit), "electricity", "change");
    for (const [key, id] of heats) put(id, key, "change");
    put(unit.outdoor, "outdoor", "mean");
    return [...byDay.values()].sort((a, b) => a.at - b.at);
  }

  css() {
    return CHART_CSS;
  }

  content(hass) {
    const days = Array.isArray(this._data) ? this._data : [];
    const W = 600;
    const H = 230;
    const pad = { l: 36, r: 34, t: 18, b: 22 };
    const both = this.heatSource === "both";
    const energies = days.flatMap((d) => [d.electricity, d.heat, d.heat2]).filter(Number.isFinite);
    const estep = niceStep(Math.max(...(energies.length ? energies : [10])));
    const emax = Math.max(estep, Math.ceil(Math.max(...(energies.length ? energies : [10])) / estep) * estep);
    const temps = days.map((d) => d.outdoor).filter(Number.isFinite);
    const [tmin, tmax] = niceRange(temps.length ? temps : [0, 10], 5, 1);
    const n = Math.max(days.length, 1);
    const slot = (W - pad.l - pad.r) / n;
    const bar = Math.min(16, slot / (both ? 3.6 : 2.6));
    // the kWh of each bar is written over it when every label fits its bar (about 5 px a character at 8 px);
    // otherwise up the bar, inside it, when the bar is wide and tall enough
    const widest = Math.max(0, ...energies.map((v) => fmt(hass, v, 0).length));
    const showValues = energies.length > 0 && widest * 5 <= bar + 1;
    // room above the tallest bar for its kWh and the COP
    if (showValues) pad.t = 30;
    // with both sources, CSNet's heat is the lighter bar
    const csnetHeat = both ? "color-mix(in srgb, var(--csnet-heat) 45%, transparent)" : "var(--csnet-heat)";
    const sy = (v) => H - pad.b - (v / emax) * (H - pad.t - pad.b);
    const st = (v) => H - pad.b - ((v - tmin) / (tmax - tmin || 1)) * (H - pad.t - pad.b);
    let svg = "";
    for (let v = 0; v <= emax + 1e-9; v += estep) {
      svg += `<line x1="${pad.l}" x2="${W - pad.r}" y1="${sy(v)}" y2="${sy(v)}" stroke="var(--csnet-line)" stroke-width=".6"/>
        <text x="${pad.l - 5}" y="${sy(v) + 3}" text-anchor="end" font-size="10" fill="var(--secondary-text-color)">${fmt(hass, v, 0)}</text>`;
    }
    for (let v = tmin; v <= tmax + 1e-9; v += 5) svg += `<text x="${W - pad.r + 5}" y="${st(v) + 3}" font-size="10" fill="var(--csnet-cool)">${fmt(hass, v, 0)}°</text>`;
    const label = (x, y, text, fill, size = 8, opacity = 1) =>
      `<text x="${x}" y="${y}" text-anchor="middle" font-size="${size}" fill="${fill}" opacity="${opacity}" stroke="var(--ha-card-background, var(--card-background-color, #fff))" stroke-width="3" paint-order="stroke">${text}</text>`;
    const inBar = (x, top, value, fill) => {
      const text = fmt(hass, value, 0);
      if (bar < 8 || sy(0) - top < text.length * 5 + 6) return "";
      const y = top + 3;
      return `<text x="${x}" y="${y}" transform="rotate(-90 ${x} ${y})" text-anchor="end" dominant-baseline="central" font-size="8" fill="${fill}">${text}</text>`;
    };
    const heatNames = both
      ? { heat: `${t(hass, "heat")} · ${t(hass, "from_csnet")}`, heat2: `${t(hass, "heat")} · ${t(hass, "from_unit_counter")}` }
      : { heat: t(hass, "heat") };
    const outdoorPts = [];
    // labels and hover areas go over the outdoor line, so they are drawn last
    let labels = "";
    let hovers = "";
    days.forEach((d, i) => {
      const cx = pad.l + slot * (i + 0.5);
      const x0 = both ? cx - bar * 1.5 - 1 : cx - bar - 1;
      const elecTop = Number.isFinite(d.electricity) ? sy(d.electricity) : sy(0);
      if (Number.isFinite(d.electricity)) {
        svg += `<rect x="${x0}" y="${elecTop}" width="${bar}" height="${Math.max(0, sy(0) - elecTop)}" rx="2" fill="var(--csnet-elec)"/>`;
        if (showValues) labels += label(x0 + bar / 2, elecTop - 3, fmt(hass, d.electricity, 0), "var(--csnet-elec)");
        else labels += inBar(x0 + bar / 2, elecTop, d.electricity, "#fff");
      }
      const heatBars = both ? [["heat", x0 + bar + 1, csnetHeat], ["heat2", x0 + 2 * bar + 2, "var(--csnet-heat)"]] : [["heat", cx + 1, csnetHeat]];
      for (const [key, x, fill] of heatBars) {
        if (!Number.isFinite(d[key])) continue;
        svg += `<rect x="${x}" y="${sy(d[key])}" width="${bar}" height="${Math.max(0, sy(0) - sy(d[key]))}" rx="2" fill="${fill}" opacity=".85"/>`;
        if (showValues) labels += label(x + bar / 2, sy(d[key]) - 3, fmt(hass, d[key], 0), "var(--csnet-heat)", 8, both && key === "heat" ? 0.6 : 1);
        // CSNet's lighter bar (both sources) takes the text colour, the solid bars white
        else labels += inBar(x + bar / 2, sy(d[key]), d[key], both && key === "heat" ? "var(--primary-text-color)" : "#fff");
      }
      // the COP sits over the kWh labels when they are shown
      const lift = showValues ? 13 : 4;
      if (both) {
        // each COP over its own heat bar
        for (const [key, x] of heatBars) {
          if (d[key] > 0 && d.electricity > 0) {
            labels += label(x + bar / 2, Math.min(sy(d[key]), elecTop) - lift, fmt(hass, d[key] / d.electricity, 1), "var(--csnet-ok)", 8, key === "heat" ? 0.6 : 1);
          }
        }
      } else if (d.heat > 0 && d.electricity > 0) {
        labels += label(cx, Math.min(sy(d.heat), elecTop) - lift, fmt(hass, d.heat / d.electricity, 1), "var(--csnet-ok)", 9);
      }
      if (Number.isFinite(d.outdoor)) outdoorPts.push([cx, st(d.outdoor)]);
      if (n <= 16 || i % Math.ceil(n / 12) === 0) svg += `<text x="${cx}" y="${H - 6}" text-anchor="middle" font-size="10" fill="var(--secondary-text-color)">${escapeHtml(dayLabel(hass, d.at))}</text>`;
      // the whole day on hover, whatever the number of days shown
      const lines = [dayLabel(hass, d.at)];
      if (Number.isFinite(d.electricity)) lines.push(`${t(hass, "electricity")}: ${fmt(hass, d.electricity, 1)} kWh`);
      for (const [key] of heatBars) {
        if (!Number.isFinite(d[key])) continue;
        lines.push(`${heatNames[key]}: ${fmt(hass, d[key], 1)} kWh`);
        if (d[key] > 0 && d.electricity > 0) lines.push(`${t(hass, "cop")}${both ? ` · ${key === "heat" ? t(hass, "from_csnet") : t(hass, "from_unit_counter")}` : ""}: ${fmt(hass, d[key] / d.electricity, 1)}`);
      }
      if (Number.isFinite(d.outdoor)) lines.push(`${t(hass, "outdoor_mean")}: ${fmt(hass, d.outdoor, 1)} °C`);
      hovers += `<rect x="${cx - slot / 2}" y="${pad.t}" width="${slot}" height="${H - pad.t - pad.b}" fill="transparent"><title>${escapeHtml(lines.join("\n"))}</title></rect>`;
    });
    if (outdoorPts.length) {
      svg += `<path d="${outdoorPts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" ")}" fill="none" stroke="var(--csnet-cool)" stroke-width="2"/>`;
      svg += outdoorPts.map((p) => `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="2.5" fill="var(--csnet-cool)"/>`).join("");
    }
    svg += labels + hovers;
    const unit = this.unit;
    const source = this.heatSource;
    const heatItems = source === "both"
      ? [
          [csnetHeat, `${t(hass, "heat")} · ${t(hass, "from_csnet")} (kWh)`],
          ["var(--csnet-heat)", `${t(hass, "heat")} · ${t(hass, "from_unit_counter")} (kWh)`],
        ]
      : [["var(--csnet-heat)", `${t(hass, "heat")}${source === "unit_counter" ? ` · ${t(hass, "from_unit_counter")}` : ""} (kWh)`]];
    const items = [
      ["var(--csnet-elec)", `${t(hass, "electricity")} (kWh)`],
      ...heatItems,
      ["var(--csnet-cool)", `${t(hass, "outdoor_mean")} (°C)`],
      ["var(--csnet-ok)", t(hass, "cop")],
    ];
    const note = unit.meter_energy ? "" : `<div class="note">${escapeHtml(t(hass, "electricity_source_server"))}</div>`;
    return `${this.title(hass, "daily_energy")}${legend(items)}<svg viewBox="0 0 ${W} ${H}" style="width:100%;display:block">${svg}</svg>${note}`;
  }
}

// ---------------------------------------------------------------------------
// Power today against the usual day
// ---------------------------------------------------------------------------

class CsnetPowerProfileCard extends CsnetBaseCard {
  static get minColumns() {
    return 6;
  }

  static editorSchema() {
    return [
      { name: "title", selector: { text: {} } },
      { name: "days", selector: { number: { min: 3, max: 60, step: 1, mode: "box" } } },
      { name: "power_entity", selector: { entity: { domain: "sensor", device_class: "power" } } },
    ];
  }

  get days() {
    return Number(this._config.days ?? 14);
  }

  dataKey() {
    return this.unit.power ? `${this.unit.power}|${this.days}` : null;
  }

  refreshMs() {
    return 5 * 60000;
  }

  async fetchData(hass) {
    const id = this.unit.power;
    const today = startOfDay();
    const [recent, past] = await Promise.all([
      statistics(hass, [id], today, "5minute", ["mean"]),
      statistics(hass, [id], today - this.days * 86400000, "hour", ["mean"], today),
    ]);
    const sums = new Array(24).fill(0);
    const counts = new Array(24).fill(0);
    for (const row of past[id] || []) {
      if (!Number.isFinite(row.mean)) continue;
      const hour = new Date(row.start).getHours();
      sums[hour] += row.mean;
      counts[hour] += 1;
    }
    return {
      today: (recent[id] || []).filter((r) => Number.isFinite(r.mean)).map((r) => [r.start, r.mean]),
      profile: sums.map((s, h) => (counts[h] ? s / counts[h] : null)),
    };
  }

  css() {
    return CHART_CSS;
  }

  content(hass) {
    const unit = this.unit;
    const data = this._data && !this._data.error ? this._data : { today: [], profile: [] };
    const x0 = startOfDay();
    const x1 = x0 + 86400000;
    const profile = data.profile
      .map((v, h) => [x0 + (h + 0.5) * 3600000, v])
      .filter((p) => Number.isFinite(p[1]));
    const values = [...data.today.map((p) => p[1]), ...profile.map((p) => p[1])];
    const pstep = niceStep(Math.max(...(values.length ? values : [1000])));
    const max = Math.max(pstep, Math.ceil(Math.max(...(values.length ? values : [1000])) / pstep) * pstep);
    const ticks = [0, 6, 12, 18, 24].map((h) => [x0 + h * 3600000, `${String(h).padStart(2, "0")}h`]);
    const chart = timeChart(hass, {
      x0,
      x1,
      series: [
        { points: profile, color: "var(--secondary-text-color)", width: 1.6, dash: "5 4" },
        { points: data.today, color: "var(--csnet-heat)", width: 1.8, fill: true },
      ],
      left: { min: 0, max, step: pstep, digits: 0 },
      ticks,
    });
    const hour = new Date().getHours();
    const usual = data.profile[hour];
    const now = num(hass, unit.power);
    const head = `<div class="headline-row">
      <div data-entity="${escapeHtml(unit.power)}"><div class="k">${t(hass, "now")}</div><div class="v" style="color:var(--csnet-heat)">${fmt(hass, now, 0)} W</div></div>
      <div><div class="k">${escapeHtml(t(hass, "usual_at_this_hour", { d: this.days }))}</div><div class="v">${fmt(hass, usual, 0)} W</div></div></div>`;
    const items = [
      ["var(--csnet-heat)", t(hass, "today")],
      ["var(--secondary-text-color)", t(hass, "average_profile", { d: this.days }), true],
    ];
    const source = unit.meter_power && unit.power === unit.meter_power ? friendly(hass, unit.power, unit.power) : null;
    const note = source ? t(hass, "power_from", { name: source }) : t(hass, "power_estimated");
    return `${this.title(hass, "power_profile")}${head}${legend(items)}${chart}<div class="note">${escapeHtml(note)}</div>`;
  }
}

// ---------------------------------------------------------------------------
// Energy signature and forecast
// ---------------------------------------------------------------------------

class CsnetEnergySignatureCard extends CsnetBaseCard {
  static editorSchema() {
    return [
      { name: "title", selector: { text: {} } },
      { name: "days", selector: { number: { min: 7, max: 365, step: 1, mode: "box" } } },
      { name: "weather_entity", selector: { entity: { domain: "weather" } } },
      { name: "price", selector: { number: { min: 0, max: 5, step: 0.001, mode: "box" } } },
      { name: "price_entity", selector: { entity: {} } },
    ];
  }

  get days() {
    return Number(this._config.days ?? 60);
  }

  watched() {
    return [...super.watched(), this._config.price_entity, ...priceEntities(this._data?.price)];
  }

  get weather() {
    return this._config.weather_entity || Object.keys(this._hass?.states || {}).find((id) => id.startsWith("weather."));
  }

  dataKey() {
    const unit = this.unit;
    const energy = electricityEntity(unit);
    return energy && unit.outdoor ? `${energy}|${unit.outdoor}|${unit.power || ""}|${this.weather || ""}|${this.days}|${priceKey(this._config)}` : null;
  }

  refreshMs() {
    return 60 * 60000;
  }

  async fetchData(hass) {
    const unit = this.unit;
    const energy = electricityEntity(unit);
    const today = startOfDay();
    const [daily, hourly, forecast, price] = await Promise.all([
      statistics(hass, [energy, unit.outdoor], today - this.days * 86400000, "day", ["change", "mean"], today),
      unit.power ? statistics(hass, [unit.power], today - 14 * 86400000, "hour", ["min"]) : Promise.resolve({}),
      loadForecast(hass, this.weather),
      // whole days are priced here, tomorrow's included: as the last 7 full days
      loadPeriodPrice(hass, this._config, unit.meter_energy, startOfDay(today - 7 * 86400000 + 12 * 3600000), today),
    ]);
    const outdoorByDay = new Map((daily[unit.outdoor] || []).filter((r) => Number.isFinite(r.mean)).map((r) => [startOfDay(r.start), r.mean]));
    const points = (daily[energy] || [])
      .filter((r) => Number.isFinite(r.change) && r.change > 0 && outdoorByDay.has(startOfDay(r.start)))
      .map((r) => [outdoorByDay.get(startOfDay(r.start)), r.change, r.start]);
    const last7 = points.filter((p) => p[2] >= today - 7 * 86400000).map((p) => p[1]);
    const floors = (hourly[unit.power] || []).map((r) => r.min).filter((v) => Number.isFinite(v) && v > 0);
    // the day's mean outdoor temperature in the forecast: the average of its high and low
    const forecastMean = (day) => {
      const entry = (forecast || []).find((f) => startOfDay(toMs(f.datetime)) === day);
      return entry && Number.isFinite(entry.temperature) ? (entry.temperature + (Number.isFinite(entry.templow) ? entry.templow : entry.temperature)) / 2 : null;
    };
    const todayMean = forecastMean(today);
    const tomorrowMean = forecastMean(startOfDay(today + 36 * 3600000));
    return {
      fit: regression(points.map((p) => [p[0], p[1]])),
      points,
      avg7: last7.length ? last7.reduce((a, b) => a + b, 0) / last7.length : null,
      floor: floors.length ? Math.min(...floors) : null,
      todayMean,
      tomorrowMean,
      price,
    };
  }

  css() {
    return `
      .grid4 { display: grid; grid-template-columns: 1fr 1fr; gap: 14px 12px; }
      .grid6 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px 12px; }
      /* columns follow the card's own width, not the window's: dashboard columns are narrow on a wide screen */
      ha-card { container-type: inline-size; }
      @container (max-width: 560px) { .grid6 { grid-template-columns: 1fr 1fr; } }
      .k { font-size: 10px; letter-spacing: .14em; text-transform: uppercase; color: var(--csnet-muted); }
      .v { font-size: 28px; font-weight: 700; line-height: 1.1; font-variant-numeric: tabular-nums; }
      .s { font-size: 11px; color: var(--csnet-muted); }
    `;
  }

  price(hass) {
    return priceValue(hass, this._data?.price);
  }

  content(hass) {
    if (!electricityEntity(this.unit) || !this.unit.outdoor) return `${this.title(hass, "energy_signature")}<div class="message">${escapeHtml(t(hass, "needs_meter"))}</div>`;
    const d = this._data;
    if (!d || d.error) return `${this.title(hass, "energy_signature")}<div class="message">${escapeHtml(d?.error ? t(hass, "not_enough_history") : t(hass, "loading"))}</div>`;
    const price = this.price(hass);
    const money = (kwh) => (price !== null && Number.isFinite(kwh) ? ` · ≈ ${fmt(hass, kwh * price, 2)} ${escapeHtml(hass.config?.currency || "€")}` : "");
    const fit = d.fit && d.fit.n >= 7 ? d.fit : null;
    const predict = (mean) => (fit && mean !== null && mean !== undefined ? Math.max(0, fit.a + fit.b * mean) : null);
    const cell = (k, v, s, color) => `<div><div class="k">${escapeHtml(k)}</div><div class="v" style="${color ? `color:${color}` : ""}">${v}</div><div class="s">${s}</div></div>`;
    const forecastCell = (key, mean) => {
      const predicted = predict(mean);
      return cell(
        t(hass, key),
        predicted !== null ? `≈ ${fmt(hass, predicted, 1)} kWh` : "–",
        predicted !== null ? `${escapeHtml(t(hass, "mean_outdoor", { v: fmt(hass, mean, 1) }))}${money(predicted)}` : escapeHtml(t(hass, this.weather ? "no_forecast" : "no_weather")),
        "var(--csnet-heat)",
      );
    };
    // three columns: tomorrow and today side by side with the base load, then the slope and the 7-day average
    const cells = [
      forecastCell("tomorrow_weather", d.tomorrowMean),
      forecastCell("today_weather", d.todayMean),
      cell(t(hass, "base_load"), d.floor !== null ? `${fmt(hass, d.floor, 0)} W` : "–", escapeHtml(t(hass, "base_load_detail"))),
      cell(
        t(hass, "per_degree"),
        fit ? `+${fmt(hass, Math.abs(fit.b), 1)} kWh` : "–",
        fit ? escapeHtml(t(hass, "fit_quality", { r: fmt(hass, fit.r2 * 100, 0), n: fit.n })) : escapeHtml(t(hass, "not_enough_history")),
        "var(--csnet-cool)",
      ),
      cell(t(hass, "average_7_days"), d.avg7 !== null ? `${fmt(hass, d.avg7, 1)} kWh` : "–", `${escapeHtml(t(hass, "per_day"))}${money(d.avg7)}`),
    ];
    return `${this.title(hass, "energy_signature")}<div class="grid6">${cells.join("")}</div><div class="note">${escapeHtml(t(hass, "signature_note", { d: this.days }))}</div>`;
  }
}

// ---------------------------------------------------------------------------
// Editor (shared): Home Assistant's own form element
// ---------------------------------------------------------------------------

const LANGUAGE_FIELD = {
  name: "language",
  selector: {
    select: {
      mode: "dropdown",
      options: [
        { value: "auto", label: "Auto", text: "option_auto" },
        { value: "en", label: "English" },
        { value: "fr", label: "Français" },
        { value: "es", label: "Español" },
        { value: "pl", label: "Polski" },
        { value: "de", label: "Deutsch" },
        { value: "it", label: "Italiano" },
        { value: "nl", label: "Nederlands" },
        { value: "pt", label: "Português" },
      ],
    },
  },
};

/** Where the heat and the COPs of a card come from: the heat sensors (CSNet's, or calculated), the unit's own heat counter, or both. */
function heatSourceField(withBoth = true) {
  const options = [
    { value: "csnet", label: "CSNet" },
    { value: "unit_counter", label: "Unit counter", text: "option_unit_counter" },
  ];
  if (withBoth) options.push({ value: "both", label: "CSNet + unit counter", text: "option_both" });
  return { name: "heat_source", selector: { select: { mode: "dropdown", options } } };
}

/** Roles the unit's own heat counter replaces, when a card shows its heat and COPs. */
const UNIT_COUNTER_ROLES = {
  server_heat_today: "unit_heat_today",
  server_heat_today_heating: "unit_heat_today_heating",
  server_heat_today_cooling: "unit_heat_today_cooling",
  server_heat_today_dhw: "unit_heat_today_dhw",
  server_heat_today_pool: "unit_heat_today_pool",
  server_heat_yesterday: "unit_heat_yesterday",
  server_heat_month: "unit_heat_month",
  cop_today: "unit_cop_today",
  cop_yesterday: "unit_cop_yesterday",
  cop_month: "unit_cop_month",
  cop_last_month: "unit_cop_last_month",
};

class CsnetCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { ...(config || {}) };
    this._draw();
  }

  set hass(hass) {
    this._hass = hass;
    this._draw();
  }

  _draw() {
    if (!this._hass || !this._config) return;
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.computeLabel = (field) => t(this._hass, field.name);
      this._form.addEventListener("value-changed", (event) => {
        const config = { ...event.detail.value };
        for (const key of Object.keys(config)) if (config[key] === "" || config[key] === undefined || config[key] === null) delete config[key];
        this._config = config;
        this.dispatchEvent(new CustomEvent("config-changed", { detail: { config }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    this._form.hass = this._hass;
    // the options of the lists, in the user's language (`text`: the key of their label)
    this._form.schema = (this.schema || []).map((field) => {
      const options = field.selector?.select?.options;
      if (!options?.some((option) => option.text)) return field;
      const translated = options.map(({ text, ...option }) => (text ? { ...option, label: t(this._hass, text) } : option));
      return { ...field, selector: { ...field.selector, select: { ...field.selector.select, options: translated } } };
    });
    this._form.data = this._config;
  }
}

// ---------------------------------------------------------------------------
// Connection
// ---------------------------------------------------------------------------

class CsnetConnectionCard extends CsnetBaseCard {
  static editorSchema() {
    return [
      { name: "title", selector: { text: {} } },
      { name: "hours", selector: { number: { min: 1, max: 168, step: 1, mode: "box" } } },
    ];
  }

  get hours() {
    return Number(this._config.hours ?? 24);
  }

  showsOfflineBanner() {
    return false;
  }

  watched() {
    return [...super.watched(), ...Object.values(this._roles?.gateway || {})];
  }

  /** The two links shown as timelines: Home Assistant to CSNet, and the unit to CSNet. */
  links() {
    const hass = this._localHass(this._hass);
    return [
      [this.unit.cloud_connection, t(hass, "cloud_link")],
      [this._roles?.gateway?.connectivity, t(hass, "unit_link")],
    ].filter(([id]) => id && stateOf(hass, id));
  }

  dataKey() {
    const ids = this.links().map(([id]) => id);
    return ids.length ? `${ids.join("|")}|${this.hours}` : null;
  }

  refreshMs() {
    return 5 * 60000;
  }

  async fetchData(hass) {
    const start = Date.now() - this.hours * 3600000;
    return { start, segments: await stateSegments(hass, this.links().map(([id]) => id), start) };
  }

  css() {
    return `
      .headline { display: flex; gap: 10px; align-items: center; padding: 10px 12px; border-radius: 12px; cursor: pointer;
        background: color-mix(in srgb, var(--csnet-ok) 10%, transparent); }
      .headline.bad { background: color-mix(in srgb, var(--csnet-bad) 14%, transparent); }
      .headline .dot { width: 12px; height: 12px; border-radius: 50%; background: var(--csnet-ok); flex: none; }
      .headline.bad .dot { background: var(--csnet-bad); }
      .headline .state { font-size: 16px; font-weight: 700; }
      .headline .why { font-size: 12px; color: var(--csnet-muted); }
      .tl { display: grid; grid-template-columns: minmax(90px, 32%) 1fr auto; gap: 6px 10px; align-items: center; font-size: 12px; margin-top: 12px; }
      .tl .name { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; cursor: pointer; }
      .tl .bar { position: relative; height: 14px; border-radius: 4px; background: var(--csnet-line); overflow: hidden; cursor: pointer; }
      .tl .bar span { position: absolute; top: 0; bottom: 0; }
      .tl .total { font-variant-numeric: tabular-nums; color: var(--csnet-muted); text-align: right; min-width: 48px; }
      .axis { display: flex; justify-content: space-between; font-size: 10px; color: var(--csnet-muted); margin: 4px 58px 0 calc(32% + 10px); white-space: nowrap; }
      .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 8px; margin-top: 12px; }
      .stat { padding: 8px 10px; border-radius: 10px; background: var(--csnet-line); cursor: pointer; }
      .stat .label { font-size: 11px; color: var(--csnet-muted); }
      .stat .value { font-size: 15px; font-weight: 600; font-variant-numeric: tabular-nums; margin-top: 2px; }
      .stat .sub { font-size: 11px; color: var(--csnet-muted); }
      .stat.warn .value { color: var(--csnet-warn); }
      .stat.bad .value { color: var(--csnet-bad); }
    `;
  }

  content(hass) {
    const id = this.unit.cloud_connection;
    const connection = stateOf(hass, id);
    if (!connection) return `${this.title(hass, "connection")}<div class="message">${escapeHtml(t(hass, "no_integration"))}</div>`;
    const a = connection.attributes || {};
    const down = connection.state === "off";
    const why = down
      ? [problemText(hass, connection), a.last_success ? t(hass, "last_seen", { v: relativeTime(hass, a.last_success) }) : ""]
      : [a.response_time != null ? t(hass, "answer_in", { v: fmt(hass, a.response_time, 2) }) : ""];
    const headline = `<div class="headline ${down ? "bad" : ""}" data-entity="${escapeHtml(id)}"><span class="dot"></span><div>
      <div class="state">${escapeHtml(down ? t(hass, "cloud_down") : `${t(hass, "cloud")} · ${t(hass, "connected")}`)}</div>
      <div class="why">${escapeHtml(why.filter(Boolean).join(" · "))}</div></div></div>`;

    const data = this._data && !this._data.error ? this._data : null;
    const x1 = Date.now();
    const x0 = data ? data.start : x1 - this.hours * 3600000;
    const span = x1 - x0;
    const color = (state) => (state === "on" ? "var(--csnet-ok)" : state === "off" ? "var(--csnet-bad)" : "var(--csnet-muted)");
    const rows = this.links()
      .map(([entity, label]) => {
        const segments = data?.segments?.[entity] || [];
        const known = segments.filter(([, , state]) => state === "on" || state === "off");
        const total = known.reduce((sum, [a0, b0]) => sum + (b0 - a0), 0);
        const up = known.filter(([, , state]) => state === "on").reduce((sum, [a0, b0]) => sum + (b0 - a0), 0);
        const share = total ? `${fmt(hass, (up / total) * 100, up === total ? 0 : 1)} %` : data ? t(hass, "no_history") : "…";
        const spans = segments
          .map(([a0, b0, state]) => `<span style="left:${(((a0 - x0) / span) * 100).toFixed(2)}%;width:${Math.max(0.3, ((b0 - a0) / span) * 100).toFixed(2)}%;background:${color(state)}"></span>`)
          .join("");
        return `<div class="name" data-entity="${escapeHtml(entity)}" title="${escapeHtml(label)}">${escapeHtml(label)}</div>
          <div class="bar" data-entity="${escapeHtml(entity)}">${spans}</div><div class="total" title="${escapeHtml(t(hass, "available"))}">${escapeHtml(share)}</div>`;
      })
      .join("");
    const marks = [0, 0.5, 1].map((f) => `<span>${escapeHtml(hourLabel(hass, x0 + f * span))}</span>`).join("");

    const failedToday = Number(a.failed_polls_today) || 0;
    const inARow = Number(a.failed_polls_in_a_row) || 0;
    const gateway = this._roles?.gateway || {};
    const lastContact = stateOf(hass, gateway.last_communication)?.state;
    const wifi = num(hass, gateway.wifi_signal);
    const stat = (label, value, sub = "", level = "", entity = id) =>
      `<div class="stat ${level}" data-entity="${escapeHtml(entity || "")}"><div class="label">${escapeHtml(label)}</div><div class="value">${escapeHtml(value)}</div>${sub ? `<div class="sub">${escapeHtml(sub)}</div>` : ""}</div>`;
    const stats = [
      stat(t(hass, "failed_polls_today"), String(failedToday), "", failedToday ? "warn" : ""),
      stat(t(hass, "failed_in_a_row"), String(inARow), "", inARow ? "bad" : ""),
      stat(t(hass, "answer_time"), a.response_time != null ? `${fmt(hass, a.response_time, 2)} s` : "–"),
      stat(t(hass, "last_data"), a.last_success ? relativeTime(hass, a.last_success) : "–"),
      stat(t(hass, "last_problem"), a.last_failure ? relativeTime(hass, a.last_failure) : t(hass, "none"), down ? problemText(hass, connection) : ""),
      lastContact && lastContact !== "unavailable" && lastContact !== "unknown" ? stat(t(hass, "unit_contact"), relativeTime(hass, lastContact), "", "", gateway.last_communication) : "",
      wifi !== null ? stat(t(hass, "wifi"), `${fmt(hass, wifi, 0)} dBm`, "", wifi < -75 ? "warn" : "", gateway.wifi_signal) : "",
    ].join("");

    return `${this.title(hass, "connection")}${headline}<div class="tl">${rows}</div>${rows ? `<div class="axis">${marks}</div>` : ""}<div class="stats">${stats}</div>`;
  }
}

// ---------------------------------------------------------------------------
// Alarm history
// ---------------------------------------------------------------------------

// The code of "the gateway stopped talking to the server"
const CONNECTION_LOST_CODE = -1;

/** A CSNet date ("2026-11-29 18:26:33", the installation's local time) in ms, or null. */
function csnetDate(value) {
  const m = /^(\d{4})-(\d\d)-(\d\d)[ T](\d\d):(\d\d)(?::(\d\d))?/.exec(String(value ?? ""));
  if (!m) return null;
  return new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]), Number(m[4]), Number(m[5]), Number(m[6] || 0)).getTime();
}

/** "today 18:23", "yesterday 09:02" or "17 Nov 09:02", in the card's language. */
function alarmTime(hass, ms, seconds = false) {
  const locale = textLocale(hass);
  const date = new Date(ms);
  const time = date.toLocaleTimeString(locale, { hour: "2-digit", minute: "2-digit", ...(seconds ? { second: "2-digit" } : {}) });
  const days = Math.round((startOfDay(ms) - startOfDay()) / 86400000);
  if (days === 0 || days === -1) return `${new Intl.RelativeTimeFormat(locale, { numeric: "auto" }).format(days, "day")} ${time}`;
  const options = { day: "numeric", month: "short" };
  if (date.getFullYear() !== new Date().getFullYear()) options.year = "numeric";
  return `${date.toLocaleDateString(locale, options)} ${time}`;
}

/**
 * The alarms of the history sensor, newest first, grouped: the same code again
 * within `gapMs` of the previous one is one line. CSNet lists a lost connection
 * once per device, at the same second: these count as one occurrence.
 */
function groupAlarms(alarms, gapMs) {
  const dated = (Array.isArray(alarms) ? alarms : [])
    .filter((alarm) => alarm && typeof alarm === "object")
    .map((alarm) => ({ alarm, at: csnetDate(alarm.timestamp) }))
    .filter(({ at }) => at !== null)
    .sort((a, b) => b.at - a.at);
  const groups = [];
  const openGroup = new Map();
  for (const { alarm, at } of dated) {
    let group = openGroup.get(alarm.code);
    if (!group || group.first - at > gapMs) {
      group = { code: alarm.code, last: at, first: at, times: new Set(), devices: new Set(), active: false, alarm, urls: [], origin: null };
      groups.push(group);
      openGroup.set(alarm.code, group);
    }
    group.first = at;
    group.times.add(at);
    if (alarm.device !== null && alarm.device !== undefined) group.devices.add(alarm.device);
    group.active = group.active || alarm.active === true;
    group.origin = group.origin || alarm.origin || null;
    for (const url of Array.isArray(alarm.troubleshooting_urls) ? alarm.troubleshooting_urls : []) if (url && !group.urls.includes(url)) group.urls.push(url);
  }
  return groups.map((group) => ({ ...group, count: group.times.size, kind: group.code === CONNECTION_LOST_CODE ? "connection" : "unit", key: `${group.code}@${group.last}` }));
}

class CsnetAlarmHistoryCard extends CsnetBaseCard {
  constructor() {
    super();
    this._open = null;
    this._filter = null;
    // a sheet CSNet does not have answers with its sign-in page: no broken image
    this.shadowRoot.addEventListener(
      "error",
      (event) => {
        if (event.target?.tagName === "IMG") event.target.hidden = true;
      },
      true,
    );
    this.shadowRoot.addEventListener("click", (event) => {
      const path = event.composedPath();
      if (path.some((el) => el.tagName === "A")) return;
      const filter = path.find((el) => el.dataset && el.dataset.filter);
      if (filter) {
        this._filter = filter.dataset.filter;
        this._open = null;
        this._render();
        return;
      }
      const row = path.find((el) => el.dataset && el.dataset.group);
      if (row) {
        this._open = this._open === row.dataset.group ? null : row.dataset.group;
        this._render();
      }
    });
  }

  static editorSchema() {
    return [
      { name: "title", selector: { text: {} } },
      { name: "max_items", selector: { number: { min: 1, max: 10, step: 1, mode: "box" } } },
      { name: "group_minutes", selector: { number: { min: 0, max: 1440, step: 5, mode: "box" } } },
    ];
  }

  get maxItems() {
    const value = Number(this._config.max_items ?? 10);
    return Number.isFinite(value) && value > 0 ? Math.round(value) : 10;
  }

  get groupMs() {
    const value = Number(this._config.group_minutes ?? 30);
    return (Number.isFinite(value) && value >= 0 ? value : 30) * 60000;
  }

  extraSignature() {
    return [this._open, this._filter];
  }

  css() {
    return `
      .top { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; margin-bottom: 8px; }
      .top .total { margin-left: auto; font-size: 12px; color: var(--csnet-muted); cursor: pointer; }
      .filter { font: inherit; font-size: 12px; padding: 3px 10px; border-radius: 999px; border: 1px solid var(--csnet-line);
        background: transparent; color: var(--csnet-muted); cursor: pointer; }
      .filter.on { color: var(--primary-text-color); background: color-mix(in srgb, var(--primary-text-color) 8%, transparent);
        border-color: color-mix(in srgb, var(--primary-text-color) 30%, transparent); }
      .row { display: flex; align-items: center; gap: 10px; padding: 10px 4px; border-top: 1px solid var(--csnet-line); cursor: pointer; }
      .row:hover { background: color-mix(in srgb, var(--primary-text-color) 4%, transparent); }
      .code { min-width: 34px; text-align: center; font-size: 12px; padding: 2px 6px; border-radius: 6px; flex: none;
        font-family: var(--code-font-family, monospace); font-variant-numeric: tabular-nums; }
      .code.unit { background: color-mix(in srgb, var(--csnet-bad) 16%, transparent); color: var(--csnet-bad); }
      .code.connection { background: var(--csnet-line); color: var(--csnet-muted); }
      .what { flex: 1; min-width: 0; }
      .what .name { font-size: 14px; }
      .what .times { color: var(--csnet-muted); font-size: 12px; }
      .what .when { font-size: 12px; color: var(--csnet-muted); }
      .ongoing { font-size: 11px; padding: 1px 7px; border-radius: 999px; margin-left: 4px; white-space: nowrap;
        background: color-mix(in srgb, var(--csnet-bad) 16%, transparent); color: var(--csnet-bad); }
      .chevron { color: var(--csnet-muted); font-size: 16px; transition: transform .15s; flex: none; }
      .row.open .chevron { transform: rotate(180deg); }
      .detail { padding: 2px 4px 12px 48px; font-size: 13px; color: var(--csnet-muted); line-height: 1.5; }
      .detail .text { color: var(--primary-text-color); margin-bottom: 4px; }
      .sheet { margin-top: 8px; border: 1px solid var(--csnet-line); border-radius: 10px; padding: 8px; display: flex; gap: 10px;
        align-items: center; color: inherit; text-decoration: none; }
      .sheet img { width: 64px; height: 44px; object-fit: cover; object-position: top; border-radius: 6px; background: var(--csnet-line); flex: none; }
      .sheet .label { flex: 1; color: var(--primary-text-color); }
      .sheet .open { color: var(--primary-color); white-space: nowrap; }
      .empty { display: flex; gap: 10px; align-items: center; padding: 10px 12px; border-radius: 10px;
        background: color-mix(in srgb, var(--csnet-ok) 10%, transparent); }
      .empty .dot { width: 9px; height: 9px; border-radius: 50%; background: var(--csnet-ok); flex: none; }
      .foot { display: flex; justify-content: space-between; gap: 8px; font-size: 12px; color: var(--csnet-muted);
        border-top: 1px solid var(--csnet-line); padding-top: 10px; }
    `;
  }

  /** The first sentence of a description: the rest goes in the detail. */
  static headline(text) {
    const value = String(text ?? "").trim();
    const end = value.search(/\.\s/);
    return end > 0 ? value.slice(0, end) : value.replace(/\.$/, "");
  }

  content(hass) {
    const id = this.unit.alarm_history;
    const entity = stateOf(hass, id);
    if (!entity) return `${this.title(hass, "alarm_history")}<div class="message">${escapeHtml(t(hass, "no_alarm_history"))}</div>`;
    const attrs = entity.attributes || {};
    const recent = Array.isArray(attrs.recent_alarms) ? attrs.recent_alarms : [];
    const total = maybeNumber(attrs.total_alarms) ?? maybeNumber(entity.state);
    const all = groupAlarms(recent, this.groupMs);
    const filter = ["unit", "connection"].includes(this._filter) ? this._filter : "all";
    const groups = all.filter((group) => filter === "all" || group.kind === filter).slice(0, this.maxItems);

    const filters = all.length
      ? ["all", "unit", "connection"]
          .map((key) => `<button class="filter ${key === filter ? "on" : ""}" data-filter="${key}">${escapeHtml(t(hass, `filter_${key}`))}</button>`)
          .join("")
      : "";
    const top = `<div class="top">${filters}${total !== null ? `<span class="total" data-entity="${escapeHtml(id)}">${escapeHtml(t(hass, "alarms_total", { n: fmt(hass, total, 0) }))}</span>` : ""}</div>`;

    const rows = groups
      .map((group) => {
        const alarm = group.alarm;
        const open = this._open === group.key;
        const description = alarm.description || t(hass, "alarm_code_n", { code: alarm.code_display ?? group.code });
        const headline = CsnetAlarmHistoryCard.headline(description);
        const code = group.kind === "connection" ? "—" : alarm.code_display ?? group.code;
        const sameDay = startOfDay(group.first) === startOfDay(group.last);
        const end = sameDay ? new Date(group.last).toLocaleTimeString(textLocale(hass), { hour: "2-digit", minute: "2-digit" }) : alarmTime(hass, group.last);
        const when = group.first === group.last ? alarmTime(hass, group.last) : `${alarmTime(hass, group.first)} → ${end}`;
        const row = `<div class="row ${open ? "open" : ""}" data-group="${escapeHtml(group.key)}" role="button" aria-expanded="${open}">
          <span class="code ${group.kind}">${escapeHtml(code)}</span>
          <div class="what"><div class="name">${escapeHtml(headline)}${group.count > 1 ? ` <span class="times">×${group.count}</span>` : ""}${group.active ? `<span class="ongoing">${escapeHtml(t(hass, "ongoing"))}</span>` : ""}</div>
          <div class="when">${escapeHtml(when)}</div></div><span class="chevron" aria-hidden="true">▾</span></div>`;
        if (!open) return row;
        const lines = [];
        if (headline !== String(description).trim().replace(/\.$/, "")) lines.push(`<div class="text">${escapeHtml(description)}</div>`);
        const origin = [group.origin, group.devices.size > 1 ? t(hass, "on_devices", { n: group.devices.size }) : ""].filter(Boolean).join(" · ");
        // French puts a space before the colon
        const colon = lang(hass) === "fr" ? " : " : ": ";
        if (origin) lines.push(`<div>${escapeHtml(t(hass, "alarm_origin"))}${colon}${escapeHtml(origin)}</div>`);
        lines.push(
          `<div>${escapeHtml(t(hass, "first_time"))} ${escapeHtml(alarmTime(hass, group.first, true))}${group.first !== group.last ? ` · ${escapeHtml(t(hass, "last_time"))} ${escapeHtml(alarmTime(hass, group.last, true))}` : ""}</div>`,
        );
        lines.push(`<div>${escapeHtml(t(hass, "occurrences"))}${colon}${group.count}</div>`);
        const url = group.urls[0];
        lines.push(
          url
            ? `<a class="sheet" href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer"><img src="${escapeHtml(url)}" alt="" loading="lazy">
                <span class="label">${escapeHtml(t(hass, "troubleshooting_sheet", { code: alarm.code_display ?? group.code }))}</span><span class="open">${escapeHtml(t(hass, "open_sheet"))} ↗</span></a>`
            : `<div>${escapeHtml(t(hass, "no_sheet"))}</div>`,
        );
        return `${row}<div class="detail">${lines.join("")}</div>`;
      })
      .join("");

    const empty = `<div class="empty"><span class="dot"></span><div>${escapeHtml(t(hass, "no_recent_alarm"))}</div></div>`;
    const updated = maybeNumber(attrs.last_updated);
    const foot = recent.length
      ? `<div class="foot"><span>${escapeHtml(t(hass, "alarms_shown", { n: recent.length }))}</span>${updated !== null ? `<span>${escapeHtml(t(hass, "updated_at", { v: relativeTime(hass, new Date(updated).toISOString()) }))}</span>` : ""}</div>`
      : "";
    return `${this.title(hass, "alarm_history")}${top}${rows || empty}${foot}`;
  }
}


// ---------------------------------------------------------------------------
// Energy KPIs & comparisons
// ---------------------------------------------------------------------------

class CsnetEnergyKpiCard extends CsnetBaseCard {
  static get minColumns() {
    return 6;
  }

  static editorSchema() {
    return [
      { name: "title", selector: { text: {} } },
      {
        name: "period",
        selector: {
          select: {
            mode: "dropdown",
            options: [
              { value: "week", text: "kpi_week" },
              { value: "14d", text: "kpi_14d" },
              { value: "30d", text: "kpi_30d" },
              { value: "month", text: "kpi_month" },
              { value: "year", text: "kpi_year" },
            ],
          },
        },
      },
      heatSourceField(false),
      { name: "price_entity", selector: { entity: { domain: ["sensor", "input_number", "number"] } } },
      { name: "price", selector: { number: { min: 0, max: 2, step: 0.001, mode: "box" } } },
      { name: "defrosts_entity", selector: { entity: { domain: ["sensor", "counter", "input_number"] } } },
    ];
  }

  constructor() {
    super();
    this._period = null;
    this._offset = 0;
    this._metric = "consumption";
    this._zone = "all";
    this._compare = "both";
    this._selectedIdx = null;
    this._chartW = 520;
    this.shadowRoot.addEventListener("click", (event) => {
      const path = event.composedPath();
      const pill = path.find((el) => el.dataset && el.dataset.period);
      if (pill) {
        this._period = pill.dataset.period;
        this._offset = 0;
        this._selectedIdx = null;
        this._render();
        return;
      }
      const act = path.find((el) => el.dataset && el.dataset.act);
      if (act) {
        if (act.dataset.act === "prev") this._offset -= 1;
        else if (act.dataset.act === "next" && this._offset < 0) this._offset += 1;
        else if (act.dataset.act === "today") this._offset = 0;
        this._selectedIdx = null;
        this._render();
        return;
      }
      const idxEl = path.find((el) => el.dataset && el.dataset.i !== undefined);
      if (idxEl) {
        const idx = Number(idxEl.dataset.i);
        this._selectedIdx = this._selectedIdx === idx ? null : idx;
        this._render();
      }
    });
    this.shadowRoot.addEventListener("change", (event) => {
      const target = event.composedPath()[0];
      if (!target?.dataset?.sel) return;
      if (target.dataset.sel === "metric") this._metric = target.value;
      else if (target.dataset.sel === "compare") this._compare = target.value;
      else if (target.dataset.sel === "zone") this._zone = target.value;
      this._render();
    });
  }

  get activePeriod() {
    return this._period || this._config?.period || "week";
  }

  connectedCallback() {
    if (!this._ro && typeof ResizeObserver !== "undefined") {
      this._ro = new ResizeObserver((entries) => {
        const w = entries[0]?.contentRect?.width || this.clientWidth || 0;
        if (!w) return;
        const next = w < 540 ? 520 : Math.min(1080, Math.max(640, Math.round(w / 40) * 40));
        if (next !== this._chartW) {
          this._chartW = next;
          this._render();
        }
      });
      this._ro.observe(this);
    }
  }

  disconnectedCallback() {
    if (this._ro) {
      this._ro.disconnect();
      this._ro = null;
    }
  }

  extraSignature() {
    return [this.activePeriod, this._offset, this._metric, this._zone, this._compare, this._selectedIdx, this._chartW];
  }

  watched() {
    const c = this._config || {};
    return [
      ...super.watched(),
      c.price_entity,
      c.elec_heating_entity,
      c.elec_dhw_entity,
      c.elec_cooling_entity,
      c.elec_standby_entity,
      c.defrosts_entity,
      ...priceEntities(this._data?.energyPrice),
    ];
  }

  _dateKey(d) {
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }

  _monthKey(d) {
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`;
  }

  _addDays(d, n) {
    const r = new Date(d);
    r.setDate(r.getDate() + n);
    return r;
  }

  _range(hass) {
    const today = new Date(startOfDay());
    const p = this.activePeriod;
    const off = this._offset;
    const loc = textLocale(hass);
    const shortM = new Intl.DateTimeFormat(loc, { day: "numeric", month: "short" });
    const fullM = new Intl.DateTimeFormat(loc, { month: "long", year: "numeric" });
    let curStart, curEnd, prevStart, prevEnd, yoyStart, yoyEnd, label, yoyLabel;

    if (p === "week") {
      const dow = (today.getDay() + 6) % 7;
      curStart = this._addDays(today, -dow + off * 7);
      curEnd = this._addDays(curStart, 6);
      prevStart = this._addDays(curStart, -7);
      prevEnd = this._addDays(curStart, -1);
      yoyStart = this._addDays(curStart, -364);
      yoyEnd = this._addDays(yoyStart, 6);
      const span = `${shortM.format(curStart)} – ${shortM.format(curEnd)}`;
      label = off === 0 ? t(hass, "kpi_this_week", { r: span }) : span;
      yoyLabel = `${shortM.format(yoyStart)} – ${shortM.format(yoyEnd)} ${yoyStart.getFullYear()}`;
    } else if (p === "month") {
      const base = new Date(today.getFullYear(), today.getMonth() + off, 1);
      curStart = base;
      curEnd = new Date(base.getFullYear(), base.getMonth() + 1, 0);
      prevStart = new Date(base.getFullYear(), base.getMonth() - 1, 1);
      prevEnd = new Date(base.getFullYear(), base.getMonth(), 0);
      yoyStart = new Date(base.getFullYear() - 1, base.getMonth(), 1);
      yoyEnd = new Date(base.getFullYear() - 1, base.getMonth() + 1, 0);
      label = fullM.format(base);
      label = label.charAt(0).toUpperCase() + label.slice(1);
      yoyLabel = fullM.format(yoyStart);
    } else if (p === "year") {
      const year = today.getFullYear() + off;
      curStart = new Date(year, 0, 1);
      curEnd = new Date(year, 11, 31);
      prevStart = new Date(year - 1, 0, 1);
      prevEnd = new Date(year - 1, 11, 31);
      yoyStart = prevStart;
      yoyEnd = prevEnd;
      label = String(year);
      yoyLabel = String(year - 1);
    } else {
      const days = p === "14d" ? 14 : 30;
      curEnd = this._addDays(today, off * days);
      curStart = this._addDays(curEnd, -(days - 1));
      prevEnd = this._addDays(curStart, -1);
      prevStart = this._addDays(prevEnd, -(days - 1));
      yoyStart = new Date(curStart.getFullYear() - 1, curStart.getMonth(), curStart.getDate());
      yoyEnd = this._addDays(yoyStart, days - 1);
      label = off === 0 ? t(hass, "kpi_last_days", { n: days }) : `${shortM.format(curStart)} – ${shortM.format(curEnd)}`;
      yoyLabel = `${shortM.format(yoyStart)} – ${shortM.format(yoyEnd)} ${yoyStart.getFullYear()}`;
    }
    return { curStart, curEnd, prevStart, prevEnd, yoyStart, yoyEnd, label, yoyLabel, todayKey: this._dateKey(today), curMonthKey: this._monthKey(today) };
  }

  _ids() {
    const unit = this.unit;
    const csnet = this.unitFor("csnet");
    const c = this._config || {};
    // a unit with one use has no sensor per use: all its heat is that use's, hot water without any circuit (Yutampo) or else heating
    const single = !["heating", "dhw", "cooling", "pool"].some((use) => csnet[`server_heat_today_${use}`] || unit[`server_heat_today_${use}`]);
    const singleUse = single ? (!this.circuits.length && this._roles?.dhw ? "dhw" : "heating") : null;
    const heatOf = (from, use) => from[`server_heat_today_${use}`] || (use === singleUse ? from.server_heat_today : null) || null;
    return {
      elecTotal: electricityEntity(unit),
      elecToday: unit.energy_today,
      elecMonth: unit.server_electricity_month || null,
      heatMonth: unit.server_heat_month || null,
      elecHeating: c.elec_heating_entity || null,
      elecDhw: c.elec_dhw_entity || null,
      elecCooling: c.elec_cooling_entity || null,
      elecStandby: c.elec_standby_entity || null,
      heatTotal: unit.server_heat_today,
      heatHeating: heatOf(unit, "heating"),
      heatDhw: heatOf(unit, "dhw"),
      heatCooling: unit.server_heat_today_cooling || null,
      csnetHeatHeating: heatOf(csnet, "heating"),
      csnetHeatDhw: heatOf(csnet, "dhw"),
      csnetHeatCooling: csnet.server_heat_today_cooling || null,
      dailyCopHvac: unit.daily_cop_hvac || csnet.cop_today_estimated || null,
      dailyCopDhw: unit.daily_cop_dhw || null,
      outdoor: unit.outdoor || null,
      defrosts: c.defrosts_entity || null,
      defrostBinary: unit.defrost || null,
      priceEntity: c.price_entity || null,
    };
  }

  dataKey() {
    const ids = Object.values(this._ids()).filter(Boolean);
    return ids.length ? `${ids.join("|")}|${this.activePeriod}|${this._offset}|${priceKey(this._config)}|${this._config.legacy_price ?? ""}` : null;
  }

  refreshMs() {
    return 5 * 60000;
  }

  async fetchData(hass) {
    const range = this._range(hass);
    const ids = this._ids();
    const energyPrice = configuredPrice(hass, this._config) === undefined ? await loadEnergyPrice(hass) : null;
    const meter = this.unit.meter_energy;
    const paidByMeter = meter && !hasFixedPrice(this._config);
    const todayPrice = paidByMeter ? loadPeriodPrice(hass, this._config, meter, startOfDay()) : null;
    const priceStatId = ids.priceEntity || (energyPrice?.entity ? energyPrice.entity : null);
    // one price per tariff: each day (or month) at its own mix, unless the user set a price for past days
    const mix = this._config.legacy_price === undefined ? energyPrice?.mix : null;
    const statIds = [
      ...(mix || []).map((m) => m.stat),
      ids.elecTotal,
      ids.elecHeating,
      ids.elecDhw,
      ids.elecCooling,
      ids.elecStandby,
      ids.heatTotal,
      ids.heatHeating,
      ids.heatDhw,
      ids.heatCooling,
      ids.csnetHeatHeating,
      ids.csnetHeatDhw,
      ids.csnetHeatCooling,
      ids.outdoor,
      ids.defrosts,
      priceStatId,
    ].filter(Boolean);

    const hasExtElec = Boolean(ids.elecHeating || ids.elecDhw || ids.elecCooling);
    const isCounter = this.heatSource === "unit_counter";
    const copIds = !hasExtElec ? [ids.dailyCopHvac, ids.dailyCopDhw].filter(Boolean) : [];
    const isYear = this.activePeriod === "year";
    const keyOf = (ms) => (isYear ? this._monthKey(new Date(ms)) : this._dateKey(new Date(ms)));
    const byDay = {};
    const ensure = (dk) =>
      byDay[dk] ||
      (byDay[dk] = {
        elec_all: 0, elec_heat: 0, elec_dhw: 0, elec_cool: 0, elec_stby: 0,
        heat_all: 0, heat_heat: 0, heat_dhw: 0, heat_cool: 0,
        cs_heat: 0, cs_dhw: 0, cs_cool: 0,
        temp: null, defrosts: 0, price: null, hasData: false,
      });
    const pos = (v) => (Number.isFinite(v) && v > 0 ? v : 0);
    const ingest = (res, includeDefrost = true, targetMap = byDay, kFn = keyOf) => {
      const getSlot = (dk) =>
        targetMap[dk] ||
        (targetMap[dk] = {
          elec_all: 0, elec_heat: 0, elec_dhw: 0, elec_cool: 0, elec_stby: 0,
          heat_all: 0, heat_heat: 0, heat_dhw: 0, heat_cool: 0,
          cs_heat: 0, cs_dhw: 0, cs_cool: 0,
          temp: null, defrosts: 0, price: null, hasData: false,
        });
      const readSeries = (id, fn) => {
        if (!id) return;
        for (const pt of res?.[id] || []) fn(getSlot(kFn(pt.start)), pt);
      };
      readSeries(ids.elecTotal, (o, p) => { o.elec_all = pos(p.change); if (o.elec_all > 0) o.hasData = true; });
      readSeries(ids.elecHeating, (o, p) => { o.elec_heat = pos(p.change); });
      readSeries(ids.elecDhw, (o, p) => { o.elec_dhw = pos(p.change); });
      readSeries(ids.elecCooling, (o, p) => { o.elec_cool = pos(p.change); });
      readSeries(ids.elecStandby, (o, p) => { o.elec_stby = pos(p.change); });
      readSeries(ids.heatTotal, (o, p) => { o.heat_all = pos(p.change); if (o.heat_all > 0) o.hasData = true; });
      readSeries(ids.heatHeating, (o, p) => { o.heat_heat = pos(p.change); });
      readSeries(ids.heatDhw, (o, p) => { o.heat_dhw = pos(p.change); });
      readSeries(ids.heatCooling, (o, p) => { o.heat_cool = pos(p.change); });
      readSeries(ids.csnetHeatHeating, (o, p) => { o.cs_heat = pos(p.change); o.cs_known = true; });
      readSeries(ids.csnetHeatDhw, (o, p) => { o.cs_dhw = pos(p.change); o.cs_known = true; });
      readSeries(ids.csnetHeatCooling, (o, p) => { o.cs_cool = pos(p.change); o.cs_known = true; });
      readSeries(ids.outdoor, (o, p) => { if (Number.isFinite(p.mean)) o.temp = p.mean; });
      readSeries(priceStatId, (o, p) => { if (Number.isFinite(p.mean) && p.mean >= 0) o.price = p.mean; });
      const used = {};
      (mix || []).forEach((m, i) => {
        for (const pt of (m.stat && res?.[m.stat]) || []) (used[kFn(pt.start)] ||= {})[i] = pos(pt.change);
      });
      for (const [dk, kwh] of Object.entries(used)) {
        if (Object.values(kwh).some((v) => v > 0)) getSlot(dk).price = priceValue(hass, { mix: mix.map((m, i) => ({ ...m, kwh: kwh[i] || 0 })) });
      }
      if (includeDefrost) {
        readSeries(ids.defrosts, (o, p) => { if (Number.isFinite(p.max) && p.max > 0 && Number.isFinite(p.mean) && p.mean >= 0.01) o.defrosts = Math.round(p.max); });
      }
    };

    // a COP needs both the heat and the electricity: what was recorded on days with only one of them stays out of it
    const markAlone = (res, kFn = keyOf) => {
      const days = {};
      for (const [id, key] of [[ids.elecTotal, "elec"], [ids.heatTotal, "heat"]]) {
        for (const pt of (id && res?.[id]) || []) if (Number.isFinite(pt.change)) (days[pt.start] ||= {})[key] = pos(pt.change);
      }
      const found = {};
      for (const [start, { elec, heat }] of Object.entries(days)) {
        const o = (found[kFn(Number(start))] ||= { elec_alone: 0, heat_alone: 0, cop_days: 0 });
        if (elec !== undefined && heat !== undefined) o.cop_days += 1;
        else if (elec !== undefined) o.elec_alone += elec;
        else o.heat_alone += heat;
      }
      for (const [dk, o] of Object.entries(found)) Object.assign(ensure(dk), o);
    };

    const eodCopMap = (res, id) => {
      const out = {};
      if (!id) return out;
      for (const pt of res?.[id] || []) {
        if (!Number.isFinite(pt.mean) || pt.mean < 0.5 || pt.mean > 15) continue;
        const d = new Date(pt.start);
        const dk = this._dateKey(d);
        const hr = d.getHours();
        const prev = out[dk];
        if (!prev || hr >= prev.hr) out[dk] = { hr, val: pt.mean };
      }
      return out;
    };

    const applyDailySplit = (o, copHvac, copDhw) => {
      if (isCounter && o.heat_all > 0 && o.heat_heat + o.heat_dhw + o.heat_cool <= 0.01) {
        const csSum = o.cs_heat + o.cs_dhw + o.cs_cool;
        if (csSum > 0) {
          o.heat_heat = o.heat_all * (o.cs_heat / csSum);
          o.heat_dhw = o.heat_all * (o.cs_dhw / csSum);
          o.heat_cool = o.heat_all * (o.cs_cool / csSum);
        }
      }
      if (!hasExtElec && copIds.length) {
        const hvacHeat = o.cs_heat + o.cs_cool;
        const eHvac = hvacHeat > 0 && copHvac > 0 ? hvacHeat / copHvac : 0;
        const eDhw = o.cs_dhw > 0 && copDhw > 0 ? o.cs_dhw / copDhw : 0;
        let eHeat = eHvac > 0 && hvacHeat > 0 ? eHvac * (o.cs_heat / hvacHeat) : 0;
        let eCool = eHvac > 0 && hvacHeat > 0 ? eHvac * (o.cs_cool / hvacHeat) : 0;
        let eD = eDhw;
        const sumE = eHeat + eCool + eD;
        if (o.elec_all > 0 && sumE > o.elec_all * 1.05) {
          const f = o.elec_all / sumE;
          eHeat *= f;
          eCool *= f;
          eD *= f;
        }
        o.elec_heat = eHeat;
        o.elec_cool = eCool;
        o.elec_dhw = eD;
        const rest = Math.max(0, o.elec_all - eHeat - eCool - eD);
        // without that day's heat (before its sensor existed) or its COP, the rest is not standby: nobody knows what it was for
        const known = o.cs_known && (hvacHeat <= 0 || copHvac > 0) && (o.cs_dhw <= 0 || copDhw > 0);
        o.elec_stby = known ? rest : 0;
        o.elec_unknown = known ? 0 : rest;
      }
    };

    if (isYear) {
      const yStartMs = range.yoyStart.getTime();
      const yEndMs = new Date(range.curEnd.getFullYear() + 1, 0, 1).getTime();
      const nonDefIds = statIds.filter((id) => id !== ids.defrosts);
      const binStart = Math.max(range.curStart.getTime(), Date.now() - 31 * 86400000);
      const binEnd = Math.min(Date.now(), yEndMs);
      const [resMonths, resDays, resDefDays, defrostPeriods] = await Promise.all([
        statistics(hass, nonDefIds, yStartMs, "month", ["change", "mean", "max"], yEndMs),
        statistics(hass, [ids.elecTotal, ids.heatTotal], yStartMs, "day", ["change"], yEndMs),
        ids.defrosts ? statistics(hass, [ids.defrosts], yStartMs, "day", ["max", "mean"], yEndMs) : Promise.resolve({}),
        !ids.defrosts && ids.defrostBinary && binStart < binEnd
          ? onPeriods(hass, [ids.defrostBinary], binStart, binEnd).catch(() => ({}))
          : Promise.resolve({}),
      ]);
      ingest(resMonths, false);
      markAlone(resDays);
      if (isCounter) {
        for (const o of Object.values(byDay)) {
          if (o.heat_all > 0 && o.heat_heat + o.heat_dhw + o.heat_cool <= 0.01) {
            const csSum = o.cs_heat + o.cs_dhw + o.cs_cool;
            if (csSum > 0) {
              o.heat_heat = o.heat_all * (o.cs_heat / csSum);
              o.heat_dhw = o.heat_all * (o.cs_dhw / csSum);
              o.heat_cool = o.heat_all * (o.cs_cool / csSum);
            }
          }
        }
      }
      if (!hasExtElec && copIds.length) {
        const activeMonths = Object.keys(byDay).filter((k) => byDay[k].hasData).sort();
        if (activeMonths.length) {
          const [fy, fm] = activeMonths[0].split("-").map(Number);
          const firstMs = new Date(fy, fm - 1, 1).getTime();
          const dayIds = [ids.elecTotal, ids.csnetHeatHeating, ids.csnetHeatDhw, ids.csnetHeatCooling].filter(Boolean);
          const [resDaily, resCopH] = await Promise.all([
            statistics(hass, dayIds, firstMs, "day", ["change"], yEndMs),
            statistics(hass, copIds, firstMs, "hour", ["mean"], yEndMs),
          ]);
          const dailyTmp = {};
          ingest(resDaily, false, dailyTmp, (ms) => this._dateKey(new Date(ms)));
          const cHvac = eodCopMap(resCopH, ids.dailyCopHvac);
          const cDhw = eodCopMap(resCopH, ids.dailyCopDhw);
          for (const [dk, d] of Object.entries(dailyTmp)) {
            applyDailySplit(d, cHvac[dk]?.val || 0, cDhw[dk]?.val || 0);
            const m = ensure(dk.slice(0, 7));
            m.elec_heat += d.elec_heat;
            m.elec_dhw += d.elec_dhw;
            m.elec_cool += d.elec_cool;
            m.elec_stby += d.elec_stby;
            m.elec_unknown = (m.elec_unknown || 0) + (d.elec_unknown || 0);
          }
        }
      }
      let todayDefrostStat = 0;
      if (ids.defrosts) {
        for (const pt of resDefDays?.[ids.defrosts] || []) {
          if (Number.isFinite(pt.max) && pt.max > 0 && Number.isFinite(pt.mean) && pt.mean >= 0.01) {
            const val = Math.round(pt.max);
            ensure(this._monthKey(new Date(pt.start))).defrosts += val;
            if (this._dateKey(new Date(pt.start)) === range.todayKey) todayDefrostStat = val;
          }
        }
      } else if (ids.defrostBinary && defrostPeriods?.[ids.defrostBinary]) {
        for (const [fromMs] of defrostPeriods[ids.defrostBinary]) {
          ensure(this._monthKey(new Date(fromMs))).defrosts += 1;
        }
      }
      return { byDay, energyPrice, todayPrice: await todayPrice, todayDefrostStat };
    }

    const curStartMs = this._addDays(range.prevStart, -1).getTime();
    const curEndAllMs = this._addDays(range.curEnd, 1).getTime();
    const curEndMs = Math.min(Date.now(), curEndAllMs);
    const yoyStartMs = this._addDays(range.yoyStart, -1).getTime();
    const yoyEndMs = this._addDays(range.yoyEnd, 1).getTime();
    const [resCur, resYoy, resCopCur, resCopYoy, defrostPeriods] = await Promise.all([
      statistics(hass, statIds, curStartMs, "day", ["change", "mean", "max"], curEndAllMs),
      statistics(hass, statIds, yoyStartMs, "day", ["change", "mean", "max"], yoyEndMs),
      copIds.length ? statistics(hass, copIds, curStartMs, "hour", ["mean"], curEndAllMs) : Promise.resolve({}),
      copIds.length ? statistics(hass, copIds, yoyStartMs, "hour", ["mean"], yoyEndMs) : Promise.resolve({}),
      !ids.defrosts && ids.defrostBinary && curStartMs < curEndMs
        ? onPeriods(hass, [ids.defrostBinary], Math.max(curStartMs, range.curStart.getTime()), curEndMs).catch(() => ({}))
        : Promise.resolve({}),
    ]);
    ingest(resYoy);
    ingest(resCur);
    markAlone(resYoy);
    markAlone(resCur);
    const copHvacAll = { ...eodCopMap(resCopYoy, ids.dailyCopHvac), ...eodCopMap(resCopCur, ids.dailyCopHvac) };
    const copDhwAll = { ...eodCopMap(resCopYoy, ids.dailyCopDhw), ...eodCopMap(resCopCur, ids.dailyCopDhw) };
    for (const [dk, o] of Object.entries(byDay)) {
      applyDailySplit(o, copHvacAll[dk]?.val || 0, copDhwAll[dk]?.val || 0);
    }
    if (!ids.defrosts && ids.defrostBinary && defrostPeriods?.[ids.defrostBinary]) {
      for (const [fromMs] of defrostPeriods[ids.defrostBinary]) {
        const o = ensure(this._dateKey(new Date(fromMs)));
        o.defrosts += 1;
      }
    }
    if (paidByMeter && this._config.legacy_price === undefined) {
      const paid = await this._paidPrices(hass, meter, [[curStartMs, curEndAllMs], [yoyStartMs, yoyEndMs]]);
      for (const [dk, price] of Object.entries(paid)) if (byDay[dk]) byDay[dk].price = price;
    }
    return { byDay, energyPrice, todayPrice: await todayPrice };
  }

  /**
   * The average price the heat pump paid each past day, from its meter by the hour.
   * Past days do not change: their statistics are kept until the next day, not read
   * again at every refresh. The prices are applied each time, as one can be corrected.
   */
  async _paidPrices(hass, meter, ranges) {
    const today = startOfDay();
    const key = JSON.stringify([meter, priceKey(this._config), ranges, today]);
    const sources = await priceSources(hass, this._config);
    if (!sources.length) return {};
    let parts = this._paid?.key === key ? this._paid.parts : null;
    if (!parts) {
      parts = await Promise.all(ranges.map(([from, to]) => costStatistics(hass, meter, sources, from, Math.min(to, today), "hour"))).catch(() => null);
      if (!parts) return {};
      // just after midnight, the last hour of yesterday may not be written yet
      if (Date.now() - today > 15 * 60000) this._paid = { key, parts };
    }
    const days = {};
    for (const { start, kwh, cost } of parts.flatMap((stats) => meterCosts(hass, stats, meter, sources))) {
      const day = (days[this._dateKey(new Date(start))] ||= { kwh: 0, cost: 0 });
      day.kwh += kwh;
      day.cost += cost;
    }
    return Object.fromEntries(Object.entries(days).filter(([, d]) => d.kwh > 0).map(([dk, d]) => [dk, d.cost / d.kwh]));
  }

  _livePrice(hass) {
    if (this._data?.todayPrice) return priceValue(hass, this._data.todayPrice);
    const cfg = configuredPrice(hass, this._config);
    if (cfg !== undefined && Number.isFinite(cfg)) return cfg;
    const loaded = priceValue(hass, this._data?.energyPrice);
    return Number.isFinite(loaded) ? loaded : null;
  }

  _liveDay(hass, raw, isToday) {
    const base = raw
      ? { ...raw }
      : { elec_all: 0, elec_heat: 0, elec_dhw: 0, elec_cool: 0, elec_stby: 0, heat_all: 0, heat_heat: 0, heat_dhw: 0, heat_cool: 0, cs_heat: 0, cs_dhw: 0, cs_cool: 0, temp: null, defrosts: 0, price: null, hasData: false };
    if (!isToday) return base;
    const ids = this._ids();
    const upd = (key, id, mark) => {
      const v = id ? num(hass, id) : null;
      if (Number.isFinite(v) && v >= 0) {
        base[key] = Math.max(base[key], v);
        if (mark && v > 0) base.hasData = true;
      }
    };
    const elecTodayMatches = !this.unit.meter_energy || stateOf(hass, ids.elecToday)?.attributes?.electricity_source === "meter";
    if (elecTodayMatches) upd("elec_all", ids.elecToday, true);
    upd("elec_heat", ids.elecHeating);
    upd("elec_dhw", ids.elecDhw);
    upd("elec_cool", ids.elecCooling);
    upd("elec_stby", ids.elecStandby);
    upd("heat_all", ids.heatTotal, true);
    if (ids.heatTotal && Number.isFinite(num(hass, ids.heatTotal))) Object.assign(base, { elec_alone: 0, heat_alone: 0, cop_days: 1 });
    upd("heat_heat", ids.heatHeating);
    upd("heat_dhw", ids.heatDhw);
    upd("heat_cool", ids.heatCooling);
    upd("cs_heat", ids.csnetHeatHeating);
    upd("cs_dhw", ids.csnetHeatDhw);
    upd("cs_cool", ids.csnetHeatCooling);
    const hasExtElec = Boolean(ids.elecHeating || ids.elecDhw || ids.elecCooling);
    if (!hasExtElec) {
      const copElec = (id) => {
        const attrs = stateOf(hass, id)?.attributes;
        return maybeNumber(attrs?.electricity_today_kwh ?? attrs?.electricity_kwh);
      };
      const hvacE = copElec(ids.dailyCopHvac);
      const dhwE = copElec(ids.dailyCopDhw);
      if (hvacE !== null && hvacE >= 0) {
        const hvacH = base.cs_heat + base.cs_cool;
        base.elec_heat = hvacH > 0 ? hvacE * (base.cs_heat / hvacH) : hvacE;
        base.elec_cool = hvacH > 0 ? hvacE * (base.cs_cool / hvacH) : 0;
      }
      if (dhwE !== null && dhwE >= 0) base.elec_dhw = dhwE;
      if (hvacE !== null || dhwE !== null) {
        base.elec_stby = Math.max(0, base.elec_all - base.elec_heat - base.elec_dhw - base.elec_cool);
        base.elec_unknown = 0;
      }
    }
    if (this.heatSource === "unit_counter" && base.heat_all > 0 && base.heat_heat + base.heat_dhw + base.heat_cool <= 0.01) {
      const csSum = base.cs_heat + base.cs_dhw + base.cs_cool;
      if (csSum > 0) {
        base.heat_heat = base.heat_all * (base.cs_heat / csSum);
        base.heat_dhw = base.heat_all * (base.cs_dhw / csSum);
        base.heat_cool = base.heat_all * (base.cs_cool / csSum);
      }
    }
    const df = ids.defrosts ? num(hass, ids.defrosts) : null;
    if (Number.isFinite(df) && df >= 0) base.defrosts = Math.round(df);
    const lp = this._livePrice(hass);
    if (lp !== null) base.price = lp;
    return base;
  }

  _liveMonth(hass, raw, isCurMonth) {
    const base = raw
      ? { ...raw }
      : { elec_all: 0, elec_heat: 0, elec_dhw: 0, elec_cool: 0, elec_stby: 0, heat_all: 0, heat_heat: 0, heat_dhw: 0, heat_cool: 0, temp: null, defrosts: 0, price: null, hasData: false };
    if (!isCurMonth) return base;
    const ids = this._ids();
    const elecMonthMatches = !this.unit.meter_energy || stateOf(hass, ids.elecMonth)?.attributes?.electricity_source === "meter";
    const em = elecMonthMatches && ids.elecMonth ? num(hass, ids.elecMonth) : null;
    const hm = ids.heatMonth ? num(hass, ids.heatMonth) : null;
    if (Number.isFinite(em) && em >= 0) { base.elec_all = Math.max(base.elec_all, em); if (em > 0) base.hasData = true; }
    if (Number.isFinite(hm) && hm >= 0) { base.heat_all = Math.max(base.heat_all, hm); if (hm > 0) base.hasData = true; }
    const df = ids.defrosts ? num(hass, ids.defrosts) : null;
    if (Number.isFinite(df) && df >= 0) {
      const extra = Math.max(0, Math.round(df) - (this._data?.todayDefrostStat || 0));
      base.defrosts += extra;
    }
    if (base.price === null) {
      const lp = this._livePrice(hass);
      if (lp !== null) base.price = lp;
    }
    return base;
  }

  _extractZone(d, zone, isToday, livePrice) {
    const legacy = this._config.legacy_price !== undefined ? Number(this._config.legacy_price) : livePrice;
    const fallbackP = isToday ? livePrice : (Number.isFinite(legacy) ? legacy : livePrice);
    if (!d) return { elec: 0, heat: 0, copElec: 0, copHeat: 0, cop: null, cost: null, price: fallbackP, temp: null, defrosts: 0, hasData: false };
    let elec = 0;
    let heat = 0;
    if (zone === "all") { elec = d.elec_all; heat = d.heat_all; }
    else if (zone === "heating") { heat = d.heat_heat; elec = d.elec_heat; }
    else if (zone === "dhw") { heat = d.heat_dhw; elec = d.elec_dhw; }
    else if (zone === "cooling") { heat = d.heat_cool; elec = d.elec_cool; }
    const copElec = zone === "all" ? Math.max(0, elec - (d.elec_alone || 0)) : elec;
    const copHeat = zone === "all" ? Math.max(0, heat - (d.heat_alone || 0)) : heat;
    const rawCop = copElec >= 0.2 && copHeat > 0 ? copHeat / copElec : null;
    const cop = rawCop !== null && rawCop <= 15 ? rawCop : null;
    const price = d.price !== null ? d.price : fallbackP;
    const cost = price !== null ? elec * price : null;
    return { elec, heat, copElec, copHeat, cop, cost, price, temp: d.temp, defrosts: d.defrosts, hasData: d.hasData || elec > 0 || heat > 0 };
  }

  _buildSeries(hass, range) {
    const byDay = this._data?.byDay || {};
    const livePrice = this._livePrice(hass);
    const loc = textLocale(hass);
    const dowShortFmt = new Intl.DateTimeFormat(loc, { weekday: "short" });
    const dowFullFmt = new Intl.DateTimeFormat(loc, { weekday: "long" });
    const dateFmt = new Intl.DateTimeFormat(loc, { day: "numeric", month: "short" });
    const isYear = this.activePeriod === "year";
    const monthShortFmt = new Intl.DateTimeFormat(loc, { month: "short" });
    const monthLongFmt = new Intl.DateTimeFormat(loc, { month: "long" });
    const totalSlots = isYear ? 12 : Math.round((range.curEnd - range.curStart) / 86400000) + 1;
    const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1).replace(/\.$/, "");

    const items = [];
    let sumCurE = 0, sumCurH = 0, sumCurCost = 0, hasCost = false;
    let sumPrevE = 0, sumPrevH = 0, sumPrevCost = 0;
    let sumYoyE = 0, sumYoyH = 0, sumYoyCost = 0;
    let sumHeatE = 0, sumDhwE = 0, sumCoolE = 0, sumStbyE = 0, sumUnknownE = 0;
    let sumHeatH = 0, sumDhwH = 0, sumCoolH = 0;
    let tempSum = 0, tempCnt = 0, prevTempSum = 0, prevTempCnt = 0, yoyTempSum = 0, yoyTempCnt = 0, defSum = 0;
    let hasYoyData = false;
    const both = { cur: { e: 0, h: 0 }, prev: { e: 0, h: 0 }, yoy: { e: 0, h: 0 } };
    let copDays = 0;

    for (let i = 0; i < totalSlots; i++) {
      let cd, pd, yd, ck, pk, yk, isFuture, isToday, rawC, rawP, rawY, dowShort, dowFull, dateNum, dateStr, prevDateStr, yoyDateStr, monthShort;
      if (isYear) {
        const y = range.curStart.getFullYear();
        cd = new Date(y, i, 1);
        yd = new Date(y - 1, i, 1);
        ck = this._monthKey(cd);
        yk = this._monthKey(yd);
        pk = yk;
        isFuture = ck > range.curMonthKey;
        isToday = ck === range.curMonthKey;
        rawC = isFuture ? null : this._liveMonth(hass, byDay[ck], isToday);
        rawY = byDay[yk];
        rawP = rawY;
        dowShort = cap(monthShortFmt.format(cd));
        dowFull = cap(monthLongFmt.format(cd));
        monthShort = dowShort;
        dateNum = i + 1;
        dateStr = String(y);
        prevDateStr = `${dowFull} ${y - 1}`;
        yoyDateStr = prevDateStr;
      } else {
        cd = this._addDays(range.curStart, i);
        pd = this._addDays(range.prevStart, i);
        yd = this._addDays(range.yoyStart, i);
        ck = this._dateKey(cd);
        pk = this._dateKey(pd);
        yk = this._dateKey(yd);
        isFuture = ck > range.todayKey;
        isToday = ck === range.todayKey;
        rawC = isFuture ? null : this._liveDay(hass, byDay[ck], isToday);
        rawP = this.activePeriod === "month" && pd > range.prevEnd ? null : byDay[pk];
        rawY = this.activePeriod === "month" && yd > range.yoyEnd ? null : byDay[yk];
        dowShort = cap(dowShortFmt.format(cd));
        dowFull = cap(dowFullFmt.format(cd));
        monthShort = monthShortFmt.format(cd).replace(/\.$/, "");
        dateNum = cd.getDate();
        dateStr = dateFmt.format(cd);
        prevDateStr = dateFmt.format(pd);
        yoyDateStr = `${dateFmt.format(yd)} ${yd.getFullYear()}`;
      }
      const cur = this._extractZone(rawC, this._zone, isToday, livePrice);
      const prev = this._extractZone(rawP, this._zone, false, livePrice);
      const yoy = this._extractZone(rawY, this._zone, false, livePrice);
      if (yoy.hasData) hasYoyData = true;
      if (cur.cost !== null || prev.cost !== null || yoy.cost !== null) hasCost = true;

      if (!isFuture) {
        for (const [key, o] of Object.entries({ cur, prev, yoy })) { both[key].e += o.copElec; both[key].h += o.copHeat; }
        copDays += rawC?.cop_days || 0;
        sumCurE += cur.elec;
        sumCurH += cur.heat;
        if (cur.cost !== null) sumCurCost += cur.cost;
        if (rawC) {
          sumHeatE += rawC.elec_heat; sumDhwE += rawC.elec_dhw; sumCoolE += rawC.elec_cool; sumStbyE += rawC.elec_stby; sumUnknownE += rawC.elec_unknown || 0;
          sumHeatH += rawC.heat_heat; sumDhwH += rawC.heat_dhw; sumCoolH += rawC.heat_cool;
          if (rawC.temp !== null) { tempSum += rawC.temp; tempCnt++; }
          defSum += rawC.defrosts;
        }
        sumPrevE += prev.elec; sumPrevH += prev.heat; if (prev.cost !== null) sumPrevCost += prev.cost;
        if (rawP && rawP.temp !== null) { prevTempSum += rawP.temp; prevTempCnt++; }
        sumYoyE += yoy.elec; sumYoyH += yoy.heat; if (yoy.cost !== null) sumYoyCost += yoy.cost;
        if (rawY && rawY.temp !== null) { yoyTempSum += rawY.temp; yoyTempCnt++; }
      }

      items.push({ idx: i, ck, isFuture, isToday, dowShort, dowFull, monthShort, dateNum, dateStr, prevDateStr, yoyDateStr, cur, prev, yoy });
    }
    const copOf = ({ e, h }) => (e >= 0.2 && h > 0 ? h / e : null);
    const curCop = copOf(both.cur);
    const prevCop = copOf(both.prev);
    const yoyCop = copOf(both.yoy);
    const avgPrice = hasCost && sumCurE > 0.01 ? sumCurCost / sumCurE : livePrice;
    return {
      items,
      hasYoyData,
      hasCost: hasCost || livePrice !== null,
      totals: {
        curE: sumCurE, curH: sumCurH, curCop, freeH: Math.max(0, both.cur.h - both.cur.e), copDays, copPartial: sumCurE - both.cur.e > 0.01 * sumCurE, curCost: hasCost ? sumCurCost : null, avgPrice,
        prevE: sumPrevE, prevH: sumPrevH, prevCop, prevCost: hasCost ? sumPrevCost : null,
        yoyE: sumYoyE, yoyH: sumYoyH, yoyCop, yoyCost: hasCost ? sumYoyCost : null,
        heatE: sumHeatE, dhwE: sumDhwE, coolE: sumCoolE, stbyE: sumStbyE, unknownE: sumUnknownE,
        heatH: sumHeatH, dhwH: sumDhwH, coolH: sumCoolH,
        avgTemp: tempCnt ? tempSum / tempCnt : null,
        prevAvgTemp: prevTempCnt ? prevTempSum / prevTempCnt : null,
        yoyAvgTemp: yoyTempCnt ? yoyTempSum / yoyTempCnt : null,
        defrosts: defSum,
      },
    };
  }

  _copClass(cop) {
    if (cop === null) return "muted";
    if (cop >= 4.0) return "ok";
    if (cop >= 2.8) return "warn";
    return "bad";
  }

  _deltaHtml(hass, cur, ref, suffix, invertGood = false) {
    if (!ref || ref <= 0.01 || cur === null) return `<span class="delta muted">${escapeHtml(t(hass, "kpi_no_data", { s: suffix }))}</span>`;
    const pct = ((cur - ref) / ref) * 100;
    const sign = pct > 0 ? "+" : "";
    const isGood = invertGood ? pct <= 0 : pct >= 0;
    const cls = Math.abs(pct) < 1 ? "muted" : isGood ? "ok" : "bad";
    return `<span class="delta ${cls}">${sign}${fmt(hass, pct, 0)}% ${escapeHtml(suffix)}</span>`;
  }

  _renderChart(hass, items, range, hasYoyData, currency) {
    const W = this._chartW || 520, H = W <= 520 ? 250 : 210;
    const chartStep = (max, parts = 4) => {
      const raw = Math.max(max, 1e-9) / parts;
      const power = 10 ** Math.floor(Math.log10(raw));
      return [1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10].find((m) => m * power >= raw) * power;
    };
    const n = items.length;
    const isYear = this.activePeriod === "year";
    const showPrev = !isYear && (this._compare === "prev" || this._compare === "both");
    const showYoy = isYear ? this._compare !== "none" : (this._compare === "yoy" || this._compare === "both");
    const drawYoy = showYoy && hasYoyData;
    const stepLbl = n > 16 ? 2 : 1;
    const todayIdx = items.findIndex((x) => x.isToday);
    const showX = (it, i) => {
      if (stepLbl === 1) return true;
      if (it.isToday || (!isYear && it.dateNum === 1)) return true;
      if (i % stepLbl !== 0) return false;
      if (todayIdx >= 0 && Math.abs(i - todayIdx) === 1) return false;
      return true;
    };
    const yoyLeg = t(hass, "kpi_last_year");
    const hint = showYoy && !hasYoyData ? `<div class="note">${escapeHtml(t(hass, "kpi_yoy_hint", { r: range.yoyLabel }))}</div>` : "";

    if (this._metric === "combo") {
      const rawKwh = Math.max(5, ...items.map((x) => Math.max(x.isFuture ? 0 : x.cur.heat, x.isFuture ? 0 : x.cur.elec)));
      const kStep = chartStep(rawKwh * 1.12, 4);
      const maxKwh = Math.max(kStep * 4, Math.ceil((rawKwh * 1.1) / kStep) * kStep);
      const rawCop = Math.max(5, ...items.map((x) => Math.max(x.isFuture ? 0 : (x.cur.cop || 0), drawYoy ? x.yoy.cop || 0 : 0)));
      const cStep = chartStep(rawCop * 1.08, 4);
      const maxCop = Math.max(cStep * 4, Math.ceil((rawCop * 1.08) / cStep) * cStep);
      const padL = maxKwh >= 1000 ? 48 : maxKwh >= 100 ? 40 : 34;
      const padR = 34, padT = 22, padB = 34;
      const cW = W - padL - padR, cH = H - padT - padB;
      const slotW = cW / Math.max(n, 1);
      const yC = (v) => padT + cH - (v / maxCop) * cH;
      let grid = "";
      for (let i = 0; i <= 4; i++) {
        const y = padT + (cH * i) / 4;
        grid += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" class="grid"/>`;
        grid += `<text x="${padL - 5}" y="${y + 4}" text-anchor="end" class="ax">${fmt(hass, maxKwh * (1 - i / 4), 0)}</text>`;
        grid += `<text x="${W - padR + 5}" y="${y + 4}" text-anchor="start" class="ax cop-ax">${fmt(hass, maxCop * (1 - i / 4), 1)}</text>`;
      }
      let bars = "", linePts = [], yoyPts = [], dots = "", labels = "";
      const bw = Math.min(30, slotW * 0.64);
      items.forEach((it, i) => {
        const cx = padL + i * slotW + slotW / 2;
        const hH = (it.cur.heat / maxKwh) * cH;
        const hE = (it.cur.elec / maxKwh) * cH;
        bars += `<g class="bar-g${this._selectedIdx === i ? " sel" : ""}" data-i="${i}">`;
        bars += `<rect x="${cx - slotW / 2}" y="${padT}" width="${slotW}" height="${cH}" fill="transparent"/>`;
        if (!it.isFuture) {
          bars += `<rect x="${cx - bw / 2}" y="${padT + cH - hH}" width="${bw}" height="${Math.max(0, hH)}" rx="3" class="bar-heat-bg"/>`;
          bars += `<rect x="${cx - bw / 2 + bw * 0.18}" y="${padT + cH - hE}" width="${bw * 0.64}" height="${Math.max(0, hE)}" rx="2" class="bar-elec"/>`;
        }
        bars += `</g>`;
        if (!it.isFuture && it.cur.cop !== null) {
          const py = yC(it.cur.cop);
          linePts.push(`${cx.toFixed(1)},${py.toFixed(1)}`);
          dots += `<circle cx="${cx}" cy="${py}" r="${n > 16 ? 2.5 : 3.6}" class="cop-dot" data-i="${i}"/>`;
        }
        if (drawYoy && it.yoy.cop !== null) yoyPts.push(`${cx.toFixed(1)},${yC(it.yoy.cop).toFixed(1)}`);
        if (showX(it, i)) {
          const l1 = this.activePeriod === "week" || isYear ? it.dowShort : it.dateNum;
          const l2 = this.activePeriod === "week" ? it.dateNum : (!isYear && it.dateNum === 1 ? it.monthShort : "");
          labels += `<text x="${cx}" y="${H - 16}" text-anchor="middle" class="ax${it.isToday ? " today-ax" : ""}">${escapeHtml(l1)}</text>`;
          if (l2) labels += `<text x="${cx}" y="${H - 3}" text-anchor="middle" class="ax-sub">${escapeHtml(l2)}</text>`;
        }
      });
      const leg = [
        ["#f97316", `${t(hass, "heat")} (kWh)`],
        ["#d85a7f", `${t(hass, "electricity")} (kWh)`],
        ["#22c55e", t(hass, "cop")],
        ...(showYoy ? [["#6366f1", yoyLeg, true]] : []),
      ];
      return `${legend(leg)}<svg viewBox="0 0 ${W} ${H}" class="chart">${grid}${bars}${yoyPts.length > 1 ? `<polyline points="${yoyPts.join(" ")}" class="yoy-line"/>` : ""}${linePts.length > 1 ? `<polyline points="${linePts.join(" ")}" class="cop-line"/>` : ""}${dots}${labels}</svg>${hint}`;
    }

    const getVal = (o) => (this._metric === "consumption" ? o.elec : this._metric === "heat" ? o.heat : this._metric === "cost" ? (o.cost || 0) : (o.cop || 0));
    const unit = this._metric === "cop" ? "" : this._metric === "cost" ? currency : "kWh";
    const decLbl = this._metric === "cop" || this._metric === "cost" ? 2 : 1;
    const fmtBar = (v) => {
      if (this._metric === "cop") return fmt(hass, v, 2);
      if (v >= 1000) return `${fmt(hass, v / 1000, 1)}k`;
      if ((isYear && v >= 10) || (n >= 12 && v >= 100)) return fmt(hass, v, 0);
      return fmt(hass, v, decLbl);
    };
    const decAx = this._metric === "cop" || this._metric === "cost" ? 1 : 0;
    const barCls = { consumption: "bar-elec", heat: "bar-heat", cop: "bar-cop", cost: "bar-cost" }[this._metric];
    const barColor = { consumption: "#d85a7f", heat: "#f97316", cop: "#22c55e", cost: "#eab308" }[this._metric];
    const minTop = this._metric === "cop" ? 5 : this._metric === "cost" ? 1 : 2;
    const rawMax = Math.max(minTop, ...items.map((x) => Math.max(x.isFuture ? 0 : getVal(x.cur), showPrev ? getVal(x.prev) : 0, drawYoy ? getVal(x.yoy) : 0)));
    const vStep = chartStep(rawMax * 1.15, 4);
    const maxV = Math.max(vStep * 4, Math.ceil((rawMax * 1.12) / vStep) * vStep);
    const padL = maxV >= 1000 ? 48 : maxV >= 100 ? 40 : 34;
    const padR = 10, padT = 24, padB = 34;
    const cW = W - padL - padR, cH = H - padT - padB;
    const slotW = cW / Math.max(n, 1);

    let grid = "";
    for (let i = 0; i <= 4; i++) {
      const y = padT + (cH * i) / 4;
      grid += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" class="grid"/>`;
      grid += `<text x="${padL - 5}" y="${y + 4}" text-anchor="end" class="ax">${fmt(hass, maxV * (1 - i / 4), decAx)}</text>`;
    }

    let bars = "", yoyLinePts = [], yoyDots = "", labels = "";
    const yoyAsLine = drawYoy && showPrev && n > 7;
    const smLbl = n >= 12 ? " val-sm" : "";
    items.forEach((it, i) => {
      const cx = padL + i * slotW + slotW / 2;
      const vc = it.isFuture ? 0 : getVal(it.cur);
      const vp = showPrev ? getVal(it.prev) : 0;
      const vy = drawYoy ? getVal(it.yoy) : 0;
      const hc = (vc / maxV) * cH, hp = (vp / maxV) * cH, hy = (vy / maxV) * cH;
      bars += `<g class="bar-g${this._selectedIdx === i ? " sel" : ""}" data-i="${i}">`;
      bars += `<rect x="${cx - slotW / 2}" y="${padT}" width="${slotW}" height="${cH}" fill="transparent"/>`;
      if (showPrev && drawYoy && !yoyAsLine) {
        const bw = Math.min(20, slotW * 0.28), gap = Math.min(3, slotW * 0.04), x0 = cx - (bw * 3 + gap * 2) / 2;
        bars += `<rect x="${x0}" y="${padT + cH - hy}" width="${bw}" height="${Math.max(0, hy)}" rx="3" class="bar-yoy"/>`;
        if (vy > 0) bars += `<text x="${x0 + bw / 2}" y="${padT + cH - hy - 5}" text-anchor="middle" class="val-lbl val-yoy${smLbl}">${fmtBar(vy)}</text>`;
        bars += `<rect x="${x0 + bw + gap}" y="${padT + cH - hp}" width="${bw}" height="${Math.max(0, hp)}" rx="3" class="bar-prev"/>`;
        if (vp > 0) bars += `<text x="${x0 + bw + gap + bw / 2}" y="${padT + cH - hp - 5}" text-anchor="middle" class="val-lbl val-ref${smLbl}">${fmtBar(vp)}</text>`;
        if (!it.isFuture) {
          bars += `<rect x="${x0 + (bw + gap) * 2}" y="${padT + cH - hc}" width="${bw}" height="${Math.max(0, hc)}" rx="3" class="${barCls}"/>`;
          if (vc > 0) bars += `<text x="${x0 + (bw + gap) * 2 + bw / 2}" y="${padT + cH - hc - 5}" text-anchor="middle" class="val-lbl${smLbl}">${fmtBar(vc)}</text>`;
        }
      } else if (showPrev || (drawYoy && !yoyAsLine)) {
        const bw = Math.min(26, slotW * 0.38), gap = Math.min(4, slotW * 0.06);
        const refH = showPrev ? hp : hy, refV = showPrev ? vp : vy;
        const refCls = showPrev ? "bar-prev" : "bar-yoy", refLbl = showPrev ? "val-ref" : "val-yoy";
        bars += `<rect x="${cx - bw - gap / 2}" y="${padT + cH - refH}" width="${bw}" height="${Math.max(0, refH)}" rx="3" class="${refCls}"/>`;
        if (n <= 14 && refV > 0) bars += `<text x="${cx - bw / 2 - gap / 2}" y="${padT + cH - refH - 5}" text-anchor="middle" class="val-lbl ${refLbl}${smLbl}">${fmtBar(refV)}</text>`;
        if (!it.isFuture) {
          bars += `<rect x="${cx + gap / 2}" y="${padT + cH - hc}" width="${bw}" height="${Math.max(0, hc)}" rx="3" class="${barCls}"/>`;
          if (n <= 14 && vc > 0) bars += `<text x="${cx + gap / 2 + bw / 2}" y="${padT + cH - hc - 5}" text-anchor="middle" class="val-lbl${smLbl}">${fmtBar(vc)}</text>`;
        }
      } else {
        const bw = Math.min(34, slotW * 0.62);
        if (!it.isFuture) {
          bars += `<rect x="${cx - bw / 2}" y="${padT + cH - hc}" width="${bw}" height="${Math.max(0, hc)}" rx="3" class="${barCls}"/>`;
          if (n <= 14 && vc > 0) bars += `<text x="${cx}" y="${padT + cH - hc - 5}" text-anchor="middle" class="val-lbl${smLbl}">${fmtBar(vc)}</text>`;
        }
      }
      bars += `</g>`;
      if (yoyAsLine && vy > 0) {
        const py = padT + cH - hy;
        yoyLinePts.push(`${cx.toFixed(1)},${py.toFixed(1)}`);
        yoyDots += `<circle cx="${cx}" cy="${py}" r="2.6" class="yoy-dot" data-i="${i}"/>`;
      }
      if (showX(it, i)) {
        const l1 = this.activePeriod === "week" || isYear ? it.dowShort : it.dateNum;
        const l2 = this.activePeriod === "week" ? it.dateNum : (!isYear && it.dateNum === 1 ? it.monthShort : "");
        labels += `<text x="${cx}" y="${H - 16}" text-anchor="middle" class="ax${it.isToday ? " today-ax" : ""}">${escapeHtml(l1)}</text>`;
        if (l2) labels += `<text x="${cx}" y="${H - 3}" text-anchor="middle" class="ax-sub">${escapeHtml(l2)}</text>`;
      }
    });

    const prevKey = this.activePeriod === "week" ? "kpi_prev_week" : this.activePeriod === "month" ? "kpi_prev_month" : "kpi_prev_period";
    const curKey = this.activePeriod === "week" ? "kpi_cur_week" : this.activePeriod === "month" ? "kpi_cur_month" : isYear ? "kpi_cur_year" : "kpi_cur_period";
    const curLeg = this._offset === 0 ? t(hass, curKey) : range.label;
    const leg = [
      ...(showYoy ? [["#6366f1", yoyLeg, yoyAsLine]] : []),
      ...(showPrev ? [["rgba(148,163,184,.55)", t(hass, prevKey)]] : []),
      [barColor, `${curLeg}${unit ? ` (${unit})` : ""}`],
    ];
    return `${legend(leg)}<svg viewBox="0 0 ${W} ${H}" class="chart">${grid}${bars}${yoyLinePts.length > 1 ? `<polyline points="${yoyLinePts.join(" ")}" class="yoy-line"/>` : ""}${yoyDots}${labels}</svg>${hint}`;
  }

  css() {
    return CHART_CSS + `
      :host { display: block; }
      .top-bar { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; }
      .pills { display: flex; gap: 4px; background: color-mix(in srgb, var(--csnet-line) 45%, transparent); padding: 3px; border-radius: 10px; }
      .pill { border: 0; background: transparent; color: var(--csnet-muted); padding: 6px 12px; border-radius: 8px; font-size: .92rem; font-weight: 500; cursor: pointer; }
      .pill.on { background: var(--card-background-color); color: var(--primary-text-color); box-shadow: 0 1px 3px rgba(0,0,0,.15); font-weight: 600; }
      .nav { display: flex; align-items: center; gap: 8px; }
      .nav-btn { border: 1px solid var(--csnet-line); background: transparent; color: var(--primary-text-color); border-radius: 8px; padding: 6px 12px; cursor: pointer; font-size: .95rem; }
      .nav-btn:disabled { opacity: .35; cursor: default; }
      .nav-lbl { font-size: 1.05rem; font-weight: 600; min-width: 165px; text-align: center; }
      .filters { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 10px; margin-bottom: 14px; }
      .fld label { display: block; font-size: .84rem; letter-spacing: .04em; text-transform: uppercase; color: var(--csnet-muted); margin-bottom: 4px; }
      .fld select { width: 100%; padding: 8px 10px; border-radius: 10px; border: 1px solid var(--csnet-line); background: var(--secondary-background-color, rgba(127,127,127,.08)); color: var(--primary-text-color); font-size: .95rem; cursor: pointer; }
      .kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 16px; }
      @media (max-width: 680px) { .kpis { grid-template-columns: repeat(2, 1fr); } }
      .kpi { border: 1px solid var(--csnet-line); background: var(--secondary-background-color, rgba(127,127,127,.06)); border-radius: 12px; padding: 10px 12px; }
      .kpi-lbl { font-size: .9rem; color: var(--csnet-muted); margin-bottom: 4px; }
      .kpi-val { font-size: 1.55rem; font-weight: 700; font-variant-numeric: tabular-nums; line-height: 1.2; }
      .kpi-val small { font-size: .9rem; font-weight: 500; opacity: .85; color: var(--csnet-muted); }
      .kpi-sub { font-size: .9rem; color: var(--csnet-muted); margin-top: 3px; line-height: 1.35; }
      .ok { color: #22c55e; } .warn { color: #f59e0b; } .bad { color: #ef4444; }
      .elec { color: #d85a7f; font-weight: 600; } .heat { color: #f97316; font-weight: 600; } .cost { color: #ca8a04; font-weight: 600; }
      .delta { font-weight: 600; }
      .legend { gap: 6px 14px; justify-content: center; font-size: .9rem; margin: 4px 0 8px; }
      .chart { width: 100%; height: auto; display: block; user-select: none; }
      .grid { stroke: var(--csnet-line); stroke-width: .7; stroke-dasharray: 3 3; }
      .ax { font-size: 13px; fill: var(--csnet-muted); }
      .ax-sub { font-size: 11.5px; fill: var(--csnet-muted); opacity: .8; }
      .today-ax { fill: var(--primary-color, var(--primary-text-color)); font-weight: 700; }
      .cop-ax { fill: #22c55e; }
      .val-lbl { font-size: 11.5px; fill: var(--primary-text-color); font-weight: 600; }
      .val-ref { font-size: 10.5px; fill: var(--csnet-muted); font-weight: 500; }
      .val-yoy { font-size: 10.5px; fill: #6366f1; font-weight: 600; }
      .val-sm { font-size: 9.5px; }
      .val-ref.val-sm, .val-yoy.val-sm { font-size: 8.8px; }
      .bar-g { cursor: pointer; transition: opacity .15s; }
      .bar-g:hover { opacity: .85; }
      .bar-g.sel rect:not([fill="transparent"]) { stroke: var(--primary-text-color); stroke-width: 1.5; }
      .bar-elec { fill: #d85a7f; }
      .bar-heat { fill: #f97316; }
      .bar-heat-bg { fill: rgba(249,115,22,.38); stroke: #f97316; stroke-width: 1; }
      .bar-cop { fill: #22c55e; }
      .bar-cost { fill: #eab308; }
      .bar-prev { fill: rgba(148,163,184,.5); }
      .bar-yoy { fill: rgba(99,102,241,.68); }
      .cop-line { fill: none; stroke: #22c55e; stroke-width: 2.5; stroke-linecap: round; stroke-linejoin: round; }
      .cop-dot { fill: #22c55e; stroke: var(--card-background-color); stroke-width: 1.5; cursor: pointer; }
      .yoy-line { fill: none; stroke: #6366f1; stroke-width: 2; stroke-dasharray: 5 4; stroke-linecap: round; stroke-linejoin: round; }
      .yoy-dot { fill: #6366f1; stroke: var(--card-background-color); stroke-width: 1.2; cursor: pointer; }
      .sel-banner { margin-top: 10px; padding: 10px 14px; border-radius: 10px; border: 1px solid var(--csnet-line); background: var(--secondary-background-color, rgba(127,127,127,.1)); font-size: .95rem; }
      .sel-vals { display: flex; flex-wrap: wrap; gap: 6px 14px; margin-top: 5px; }
      .badge-today { font-size: .76rem; padding: 2px 7px; border-radius: 6px; margin-left: 5px; background: var(--primary-color, var(--csnet-heat)); color: #fff; font-weight: 600; }
      .split-box { margin-top: 14px; padding: 12px 14px; border-radius: 12px; background: var(--secondary-background-color, rgba(127,127,127,.07)); }
      .split-title { font-size: .92rem; font-weight: 600; color: var(--csnet-muted); margin-bottom: 8px; }
      .split-bar { display: flex; height: 12px; border-radius: 6px; overflow: hidden; background: var(--csnet-line); gap: 1px; }
      .sp-heat { background: #f97316; } .sp-dhw { background: #3b82f6; } .sp-cool { background: #06b6d4; } .sp-stby { background: #94a3b8; } .sp-unknown { background: #475569; }
      .split-leg { display: flex; flex-wrap: wrap; gap: 6px 14px; font-size: .92rem; color: var(--csnet-muted); margin-top: 8px; }
      .split-leg i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 5px; vertical-align: -1px; }
      .tbl-wrap { margin-top: 16px; }
      .tbl-scroll { overflow-x: auto; -webkit-overflow-scrolling: touch; }
      .tbl-title { font-size: 1.18rem; font-weight: 600; margin-bottom: 8px; }
      table { width: 100%; border-collapse: collapse; font-size: 1.08rem; font-variant-numeric: tabular-nums; }
      th { text-align: left; font-size: .9rem; letter-spacing: .04em; text-transform: uppercase; color: var(--csnet-muted); padding: 8px 5px; border-bottom: 1px solid var(--csnet-line); }
      th.num, td.num { text-align: right; white-space: nowrap; }
      td { padding: 10px 5px; border-bottom: 1px solid color-mix(in srgb, var(--csnet-line) 50%, transparent); vertical-align: middle; }
      tbody tr { cursor: pointer; }
      tbody tr:hover, tbody tr.active { background: var(--secondary-background-color, rgba(127,127,127,.08)); }
      tbody tr.future { opacity: .45; }
      .sub { font-size: .92rem; color: var(--csnet-muted); margin-top: 2px; }
      .ice { color: #38bdf8; font-weight: 600; }
      .cop-pill { display: inline-block; padding: 3px 9px; border-radius: 999px; font-weight: 700; font-size: 1.02rem; background: color-mix(in srgb, currentColor 16%, transparent); }
      @media (max-width: 520px) {
        .pill { font-size: .82rem; padding: 5px 9px; }
        .nav-btn { font-size: .88rem; padding: 5px 9px; }
        .nav-lbl { font-size: .95rem; min-width: 135px; }
        .fld label { font-size: .76rem; }
        .fld select { font-size: .86rem; padding: 7px 8px; }
        .kpi { padding: 9px 10px; }
        .kpi-lbl { font-size: .8rem; }
        .kpi-val { font-size: 1.3rem; }
        .kpi-val small { font-size: .8rem; }
        .kpi-sub { font-size: .78rem; }
        .legend { font-size: .8rem; gap: 4px 10px; }
        .sel-banner { font-size: .85rem; padding: 8px 10px; }
        .split-title, .split-leg { font-size: .82rem; }
        .tbl-title { font-size: 1.02rem; }
        table { font-size: .86rem; }
        th { font-size: .74rem; padding: 7px 3px; }
        td { padding: 7px 3px; }
        .sub { font-size: .74rem; }
        .cop-pill { font-size: .84rem; padding: 2px 5px; }
      }
    `;
  }

  content(hass) {
    const range = this._range(hass);
    const ids = this._ids();
    const rawCur = this._config.currency || hass.config?.currency || "€";
    const cur = this._config.currency || ({ EUR: "€", USD: "$", GBP: "£" }[rawCur] || rawCur);
    const hasPerUseElec = Boolean(ids.elecHeating || ids.elecDhw || ids.elecCooling);
    const hasAutoElec = Boolean(ids.dailyCopHvac || ids.dailyCopDhw);
    const hasPerUseHeat = Boolean(ids.heatHeating || ids.heatDhw || ids.heatCooling || ids.csnetHeatHeating || ids.csnetHeatDhw || ids.csnetHeatCooling);
    const showZoneFilter = hasPerUseElec || hasPerUseHeat;
    if (!showZoneFilter && this._zone !== "all") this._zone = "all";

    const { items, totals, hasYoyData, hasCost } = this._buildSeries(hass, range);
    if (!hasCost && this._metric === "cost") this._metric = "consumption";

    const isYear = this.activePeriod === "year";
    const showPrev = !isYear && (this._compare === "prev" || this._compare === "both");
    const showYoy = isYear ? this._compare !== "none" : (this._compare === "yoy" || this._compare === "both");
    const freeKwh = totals.freeH;
    const yoyYear = range.yoyStart.getFullYear();

    const kpiDelta = (curV, prevV, yoyV, invertGood) =>
      [showPrev ? this._deltaHtml(hass, curV, prevV, t(hass, "kpi_vs_prev"), invertGood) : "", showYoy ? this._deltaHtml(hass, curV, yoyV, t(hass, "kpi_vs_year", { y: yoyYear }), invertGood) : ""]
        .filter(Boolean)
        .join(" · ");

    const sel = this._selectedIdx !== null && items[this._selectedIdx] ? items[this._selectedIdx] : null;
    const cmpLine = (lbl, dateStr, obj) =>
      `<div class="sub">${escapeHtml(lbl)} (${escapeHtml(dateStr)}): ⚡ ${fmt(hass, obj.elec, 2)} kWh${hasCost && obj.cost !== null ? ` · 💶 ${fmt(hass, obj.cost, 2)} ${escapeHtml(cur)}` : ""} · 🔥 ${fmt(hass, obj.heat, 1)} kWh · 🌿 COP ${obj.cop !== null ? fmt(hass, obj.cop, 2) : "—"}${obj.temp !== null ? ` · 🌡️ ${fmt(hass, obj.temp, 1)} °C` : ""}</div>`;
    const prevKey = this.activePeriod === "week" ? "kpi_prev_week" : this.activePeriod === "month" ? "kpi_prev_month" : "kpi_prev_period";
    const selBanner = sel
      ? `<div class="sel-banner">
          <div><b>${escapeHtml(sel.dowFull)} ${escapeHtml(sel.dateStr)}</b>${sel.isToday ? ` <span class="badge-today">${escapeHtml(t(hass, isYear ? "this_month" : "today"))}</span>` : ""}</div>
          <div class="sel-vals">
            <span class="elec">⚡ ${fmt(hass, sel.cur.elec, 2)} kWh</span>
            ${hasCost && sel.cur.cost !== null ? `<span class="cost">💶 <b>${fmt(hass, sel.cur.cost, 2)} ${escapeHtml(cur)}</b></span>` : ""}
            <span class="heat">🔥 ${fmt(hass, sel.cur.heat, 2)} kWh</span>
            <span>🌿 COP <b class="${this._copClass(sel.cur.cop)}">${sel.cur.cop !== null ? fmt(hass, sel.cur.cop, 2) : "—"}</b></span>
            ${sel.cur.temp !== null ? `<span>🌡️ ${fmt(hass, sel.cur.temp, 1)} °C</span>` : ""}
            ${sel.cur.defrosts > 0 ? `<span class="ice">❄️ ${escapeHtml(t(hass, "kpi_defrosts", { n: sel.cur.defrosts }))}</span>` : ""}
          </div>
          ${showPrev && sel.prev.hasData ? cmpLine(t(hass, prevKey), sel.prevDateStr, sel.prev) : ""}
          ${showYoy && sel.yoy.hasData ? cmpLine(t(hass, "kpi_last_year"), sel.yoyDateStr, sel.yoy) : ""}
        </div>`
      : "";

    let splitHtml = "";
    if (this._zone === "all") {
      const eTot = totals.heatE + totals.dhwE + totals.coolE + totals.stbyE + totals.unknownE;
      const hTot = totals.heatH + totals.dhwH + totals.coolH;
      const useElec = (hasPerUseElec || hasAutoElec) && eTot > 0.01;
      const useHeat = !useElec && hasPerUseHeat && hTot > 0.01;
      if (useElec || useHeat) {
        const tot = useElec ? eTot : hTot;
        const vH = useElec ? totals.heatE : totals.heatH;
        const vD = useElec ? totals.dhwE : totals.dhwH;
        const vC = useElec ? totals.coolE : totals.coolH;
        const vS = useElec ? totals.stbyE : 0;
        const vU = useElec ? totals.unknownE : 0;
        const pH = (vH / tot) * 100, pD = (vD / tot) * 100, pC = (vC / tot) * 100, pS = (vS / tot) * 100, pU = (vU / tot) * 100;
        splitHtml = `<div class="split-box">
          <div class="split-title">${escapeHtml(t(hass, useElec ? "kpi_split_elec" : "kpi_split_heat"))}</div>
          <div class="split-bar">
            ${pH > 0 ? `<div style="width:${pH}%" class="sp-heat"></div>` : ""}
            ${pD > 0 ? `<div style="width:${pD}%" class="sp-dhw"></div>` : ""}
            ${pC > 0 ? `<div style="width:${pC}%" class="sp-cool"></div>` : ""}
            ${pS > 0 ? `<div style="width:${pS}%" class="sp-stby"></div>` : ""}
            ${pU > 0 ? `<div style="width:${pU}%" class="sp-unknown"></div>` : ""}
          </div>
          <div class="split-leg">
            ${vH > 0.01 ? `<span><i style="background:#f97316"></i>${escapeHtml(t(hass, "kpi_heating"))}: <b>${fmt(hass, vH, 1)} kWh</b> (${fmt(hass, pH, 0)}%)</span>` : ""}
            ${vD > 0.01 ? `<span><i style="background:#3b82f6"></i>${escapeHtml(t(hass, "hot_water"))}: <b>${fmt(hass, vD, 1)} kWh</b> (${fmt(hass, pD, 0)}%)</span>` : ""}
            ${vC > 0.01 ? `<span><i style="background:#06b6d4"></i>${escapeHtml(t(hass, "kpi_cooling"))}: <b>${fmt(hass, vC, 1)} kWh</b> (${fmt(hass, pC, 0)}%)</span>` : ""}
            ${vS > 0.01 ? `<span><i style="background:#94a3b8"></i>${escapeHtml(t(hass, "kpi_standby"))}: <b>${fmt(hass, vS, 2)} kWh</b> (${fmt(hass, pS, 0)}%)</span>` : ""}
            ${vU > 0.01 ? `<span><i style="background:#475569"></i>${escapeHtml(t(hass, "kpi_use_unknown"))}: <b>${fmt(hass, vU, 1)} kWh</b> (${fmt(hass, pU, 0)}%)</span>` : ""}
          </div>
        </div>`;
      }
    }

    const prevShort = t(hass, "kpi_prev_short");
    const rows = (this.activePeriod === "week" || isYear ? items : [...items].reverse().filter((x) => !x.isFuture))
      .map((it) => {
        const decE = isYear ? 1 : 2;
        const subE = [showPrev ? `${prevShort}: ${fmt(hass, it.prev.elec, decE)}` : "", showYoy && hasYoyData ? `${yoyYear}: ${fmt(hass, it.yoy.elec, decE)}` : ""].filter(Boolean).join(" · ");
        const subH = [showPrev ? `${prevShort}: ${fmt(hass, it.prev.heat, 1)}` : "", showYoy && hasYoyData ? `${yoyYear}: ${fmt(hass, it.yoy.heat, 1)}` : ""].filter(Boolean).join(" · ");
        const subC = [showPrev && it.prev.cost !== null ? `${prevShort}: ${fmt(hass, it.prev.cost, 2)}` : "", showYoy && hasYoyData && it.yoy.cost !== null ? `${yoyYear}: ${fmt(hass, it.yoy.cost, 2)}` : ""].filter(Boolean).join(" · ");
        const rowTitle = this.activePeriod === "week" || isYear ? it.dowFull : `${it.dowShort} ${it.dateStr}`;
        return `<tr class="${this._selectedIdx === it.idx ? "active" : ""}${it.isFuture ? " future" : ""}" data-i="${it.idx}">
          <td><div>${escapeHtml(rowTitle)}${it.isToday ? ` <span class="badge-today">${escapeHtml(t(hass, isYear ? "this_month" : "today"))}</span>` : ""}</div>${this.activePeriod === "week" ? `<div class="sub">${escapeHtml(it.dateStr)}</div>` : ""}</td>
          <td class="num"><div class="elec">${it.isFuture ? "—" : `${fmt(hass, it.cur.elec, decE)} kWh`}</div>${subE ? `<div class="sub">${escapeHtml(subE)}</div>` : ""}</td>
          <td class="num"><div class="heat">${it.isFuture ? "—" : `${fmt(hass, it.cur.heat, 1)} kWh`}</div>${subH ? `<div class="sub">${escapeHtml(subH)}</div>` : ""}</td>
          <td class="num"><span class="cop-pill ${this._copClass(it.cur.cop)}">${it.isFuture || it.cur.cop === null ? "—" : fmt(hass, it.cur.cop, 2)}</span></td>
          <td class="num"><div>${it.isFuture || it.cur.temp === null ? "—" : `${fmt(hass, it.cur.temp, 1)} °C`}</div>${!it.isFuture && it.cur.defrosts > 0 ? `<div class="sub ice">❄️ ${it.cur.defrosts}</div>` : ""}</td>
          ${hasCost ? `<td class="num"><div class="cost">${it.isFuture || it.cur.cost === null ? "—" : `${fmt(hass, it.cur.cost, 2)} ${escapeHtml(cur)}`}</div>${subC ? `<div class="sub">${escapeHtml(subC)}</div>` : ""}</td>` : ""}
        </tr>`;
      })
      .join("");

    const opt = (val, curVal, key) => `<option value="${val}"${val === curVal ? " selected" : ""}>${escapeHtml(t(hass, key))}</option>`;
    const pill = (val, key) => `<button class="pill${val === this.activePeriod ? " on" : ""}" data-period="${val}">${escapeHtml(t(hass, key))}</button>`;

    return `${this.title(hass, "energy_kpi")}
      <div class="top-bar">
        <div class="pills">${pill("week", "kpi_week")}${pill("14d", "kpi_14d")}${pill("30d", "kpi_30d")}${pill("month", "kpi_month")}${pill("year", "kpi_year")}</div>
        <div class="nav">
          <button class="nav-btn" data-act="prev">◀</button>
          <span class="nav-lbl">${escapeHtml(range.label)}</span>
          <button class="nav-btn" data-act="next"${this._offset >= 0 ? " disabled" : ""}>▶</button>
          ${this._offset < 0 ? `<button class="nav-btn" data-act="today">${escapeHtml(t(hass, "today"))}</button>` : ""}
        </div>
      </div>
      <div class="filters">
        <div class="fld"><label>${escapeHtml(t(hass, "kpi_metric"))}</label><select data-sel="metric">
          ${opt("consumption", this._metric, "electricity")}
          ${opt("heat", this._metric, "heat")}
          ${opt("cop", this._metric, "cop")}
          ${hasCost ? opt("cost", this._metric, "kpi_cost") : ""}
          ${opt("combo", this._metric, "kpi_combo")}
        </select></div>
        <div class="fld"><label>${escapeHtml(t(hass, "kpi_compare"))}</label><select data-sel="compare">
          ${isYear ? `${opt("yoy", this._compare === "none" ? "none" : "yoy", "kpi_cmp_yoy")}${opt("none", this._compare, "kpi_cmp_none")}` : `${opt("both", this._compare, "kpi_cmp_both")}${opt("prev", this._compare, "kpi_cmp_prev")}${opt("yoy", this._compare, "kpi_cmp_yoy")}${opt("none", this._compare, "kpi_cmp_none")}`}
        </select></div>
        ${showZoneFilter ? `<div class="fld"><label>${escapeHtml(t(hass, "kpi_use"))}</label><select data-sel="zone">
          ${opt("all", this._zone, "kpi_all")}
          ${(ids.elecHeating || ids.heatHeating || ids.csnetHeatHeating) ? opt("heating", this._zone, "kpi_heating") : ""}
          ${(ids.elecDhw || ids.heatDhw || ids.csnetHeatDhw) ? opt("dhw", this._zone, "hot_water") : ""}
          ${(ids.elecCooling || ids.heatCooling || ids.csnetHeatCooling) ? opt("cooling", this._zone, "kpi_cooling") : ""}
        </select></div>` : ""}
      </div>
      <div class="kpis">
        <div class="kpi" ${ids.elecTotal ? `data-entity="${escapeHtml(ids.elecTotal)}"` : ""}>
          <div class="kpi-lbl">⚡ ${escapeHtml(t(hass, "electricity"))}</div>
          <div class="kpi-val elec">${fmt(hass, totals.curE, 1)} <small>kWh</small></div>
          ${hasCost && totals.curCost !== null ? `<div class="kpi-sub"><b class="cost">${fmt(hass, totals.curCost, 2)} ${escapeHtml(cur)}</b>${totals.avgPrice !== null ? ` (${fmt(hass, totals.avgPrice, 3)} ${escapeHtml(cur)}/kWh)` : ""}</div>` : ""}
          <div class="kpi-sub">${kpiDelta(totals.curE, totals.prevE, totals.yoyE, true)}</div>
        </div>
        <div class="kpi" ${ids.heatTotal ? `data-entity="${escapeHtml(ids.heatTotal)}"` : ""}>
          <div class="kpi-lbl">🔥 ${escapeHtml(t(hass, "heat"))}</div>
          <div class="kpi-val heat">${fmt(hass, totals.curH, 1)} <small>kWh</small></div>
          <div class="kpi-sub">${escapeHtml(t(hass, "kpi_free_air", { v: fmt(hass, freeKwh, 0) }))}</div>
          <div class="kpi-sub">${kpiDelta(totals.curH, totals.prevH, totals.yoyH, false)}</div>
        </div>
        <div class="kpi">
          <div class="kpi-lbl">🌿 ${escapeHtml(t(hass, "kpi_cop_avg"))}</div>
          <div class="kpi-val ${this._copClass(totals.curCop)}">${totals.curCop !== null ? fmt(hass, totals.curCop, 2) : "—"}</div>
          ${totals.copPartial && totals.curCop !== null ? `<div class="kpi-sub">${escapeHtml(t(hass, "kpi_cop_days", { n: totals.copDays }))}</div>` : ""}
          <div class="kpi-sub">${kpiDelta(totals.curCop, totals.prevCop, totals.yoyCop, false)}</div>
        </div>
        <div class="kpi" ${ids.outdoor ? `data-entity="${escapeHtml(ids.outdoor)}"` : ""}>
          <div class="kpi-lbl">🌡️ ${escapeHtml(t(hass, "outdoor"))}</div>
          <div class="kpi-val">${totals.avgTemp !== null ? `${fmt(hass, totals.avgTemp, 1)} <small>°C</small>` : "—"}</div>
          ${(ids.defrosts || ids.defrostBinary) ? `<div class="kpi-sub">❄️ ${escapeHtml(t(hass, "kpi_defrosts", { n: totals.defrosts }))}</div>` : ""}
          ${showYoy && totals.yoyAvgTemp !== null ? `<div class="kpi-sub">${escapeHtml(t(hass, "kpi_last_year"))}: ${fmt(hass, totals.yoyAvgTemp, 1)} °C</div>` : ""}
        </div>
      </div>
      ${this._data?.error ? `<div class="note">${escapeHtml(this._data.error)}</div>` : ""}
      ${this._renderChart(hass, items, range, hasYoyData, cur)}
      ${selBanner}
      ${splitHtml}
      <div class="tbl-wrap">
        <div class="tbl-title">${escapeHtml(t(hass, isYear ? "kpi_monthly_details" : "kpi_daily_details"))}</div>
        <div class="tbl-scroll"><table>
          <thead><tr>
            <th>${escapeHtml(t(hass, isYear ? "kpi_month" : "kpi_day"))}</th>
            <th class="num">${escapeHtml(t(hass, "electricity"))}</th>
            <th class="num">${escapeHtml(t(hass, "heat"))}</th>
            <th class="num">${escapeHtml(t(hass, "cop"))}</th>
            <th class="num">${escapeHtml(t(hass, "kpi_outdoor_short"))}</th>
            ${hasCost ? `<th class="num">${escapeHtml(t(hass, "kpi_cost"))}</th>` : ""}
          </tr></thead>
          <tbody>${rows}</tbody>
        </table></div>
      </div>`;
  }
}

// ---------------------------------------------------------------------------
// Registration
// ---------------------------------------------------------------------------

const CARDS = [
  ["csnet-heat-pump-card", CsnetHeatPumpCard, "CSNet · Heat pump", "Power gauge, compressor, outdoor and water temperatures, today's energy and COP."],
  ["csnet-water-circuit-card", CsnetWaterCircuitCard, "CSNet · Water circuit", "Live diagram: outdoor unit, flow and return, each circuit and the hot water tank, pumps."],
  ["csnet-heating-curve-card", CsnetHeatingCurveCard, "CSNet · Heating curve", "The heating curves you entered, where the unit is on them now, and its water target over the last days."],
  ["csnet-performance-card", CsnetPerformanceCard, "CSNet · Performance", "COP now, today, yesterday and per month, with the share of heat taken from the air."],
  ["csnet-system-health-card", CsnetSystemHealthCard, "CSNet · System health", "Alarms, CSNet connection, gateway, central control, defrost and water pressure at a glance."],
  ["csnet-temperatures-card", CsnetTemperaturesCard, "CSNet · Temperatures", "Flow, return, target, outdoor temperature and compressor frequency over the last hours."],
  ["csnet-activity-card", CsnetActivityCard, "CSNet · Activity", "What ran over the last hours: compressor, defrost, circuit demands, hot water, pumps, backup heater."],
  ["csnet-daily-energy-card", CsnetDailyEnergyCard, "CSNet · Energy per day", "Electricity and heat per day with the COP and the average outdoor temperature."],
  ["csnet-power-profile-card", CsnetPowerProfileCard, "CSNet · Power today", "Today's power against the average day of the last two weeks."],
  ["csnet-energy-signature-card", CsnetEnergySignatureCard, "CSNet · Energy signature", "Today's and tomorrow's electricity from the weather forecast, kWh per degree, 7-day average and base load."],
  ["csnet-refrigerant-card", CsnetRefrigerantCard, "CSNet · Refrigerant circuit", "Compressor, temperatures, pressures and expansion valve of the outdoor unit."],
  ["csnet-connection-card", CsnetConnectionCard, "CSNet · Connection", "Whether Home Assistant and the unit reach CSNet Manager: last hours, failed polls, answer time, what went wrong."],
  ["csnet-alarm-history-card", CsnetAlarmHistoryCard, "CSNet · Alarms", "The last alarms, grouped and in plain words: when, how often, where from, and the troubleshooting sheet."],
  ["csnet-energy-kpi-card", CsnetEnergyKpiCard, "CSNet · Energy KPIs", "Period KPIs, cost, heat, COP, previous-period and year-over-year comparison, and daily table."],
];

if (!customElements.get("csnet-home-card-editor")) customElements.define("csnet-home-card-editor", CsnetCardEditor);
window.customCards = window.customCards || [];
for (const [tag, cls, name, description] of CARDS) {
  if (!customElements.get(tag)) customElements.define(tag, cls);
  if (!window.customCards.some((card) => card.type === tag)) {
    window.customCards.push({ type: tag, name, description, preview: true, documentationURL: "https://mmornati.github.io/home-assistant-csnet-home/" });
  }
}

console.info(`%c CSNET-HOME-CARDS %c ${CARD_VERSION} `, "color:#fff;background:#e87722;font-weight:700", "color:#e87722;background:transparent");
