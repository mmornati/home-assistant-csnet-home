---
title: Installations
description: How many Home Assistant installations run CSNet Home, how the number grew, and which versions they use. Updated every day from Home Assistant's public analytics.
hide:
  - toc
---

# Who runs it

Every day, this page reads the figures Home Assistant publishes about custom integrations. They only count the people who chose to share their analytics, so the real number is higher.

<div class="usage" data-usage="page" markdown="0">
  <p class="usage__status" role="status">Loading the figures…</p>
</div>

<noscript>The figures need JavaScript. The source is <a href="https://analytics.home-assistant.io/custom_integrations.json">Home Assistant's public file</a>, under <code>csnet_home</code>.</noscript>

## Where the figures come from

- **The source** is [Home Assistant Analytics](https://analytics.home-assistant.io/), which publishes the [totals per custom integration](https://analytics.home-assistant.io/custom_integrations.json): how many installations have it, and with which version. Nothing else about an installation is in there.
- **CSNet Home itself sends nothing.** It has no telemetry and only talks to CSNet Manager: see [How it works](wiki/How-It-Works.md).
- **It is a minimum.** Sharing analytics is off until you turn it on, and many people leave it off.
- **The readings are daily since December 2026.** Home Assistant keeps no history for custom integrations; the earlier points are the copies the [Internet Archive](https://web.archive.org/web/*/https://analytics.home-assistant.io/custom_integrations.json) happened to keep, so they are further apart.

## Be counted

In Home Assistant, open **Settings → System → Analytics** and turn on **Usage analytics**. Your installation is counted here within a few days.

Running it on a unit that is not listed yet? Adding it to the [supported devices](SUPPORTED_DEVICES.md) helps other owners even more.
