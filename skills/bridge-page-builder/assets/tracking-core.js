/**
 * Bridge Page Tracking Core (Zero-dependency, Mobile & FB In-App Browser safe)
 * - Dual Meta Browser Pixel + Server CAPI with shared event_id deduplication
 * - Automatic _fbp, _fbc (from fbclid), and persistent external_id for EMQ >= 8.0
 * - Automatic UTM -> Shopee SubID (s1-s2-s3-s4-s5) sanitization & dynamic link builder
 * - Reliable sendBeacon / fetch(keepalive) flush before 1-tap Shopee handoff
 * - Optional voucher mini-form Lead handler (only active if [data-voucher-form] exists)
 */
(function (win, doc) {
  "use strict";

  var cfg = win.BRIDGE_CONFIG || {};
  var PIXEL_ID = (cfg.pixelId || "").trim();
  var HAS_REAL_PIXEL = Boolean(PIXEL_ID && PIXEL_ID !== "YOUR_PIXEL_ID" && /^\d{6,20}$/.test(PIXEL_ID));
  var CAPI_ENDPOINT = cfg.capiEndpoint || "/api/capi";
  var ENABLE_CAPI = cfg.enableCapi !== false;
  var CURRENCY = cfg.currency || "VND";
  var REDIRECT_DELAY_MS = Math.min(Math.max(Number(cfg.redirectDelayMs) || 180, 100), 500);
  var FIRE_CUSTOM_OUTBOUND = Boolean(cfg.fireCustomOutbound);
  var DEFAULT_SUBS = cfg.defaultSubIds || {};
  var DEFAULT_PRODUCT = cfg.defaultProduct || {};

  var searchParams = new URLSearchParams(win.location.search || "");
  var DEBUG_MODE = searchParams.get("debug_bridge") || "";

  function logDebug(label, data) {
    if (DEBUG_MODE && win.console && win.console.log) {
      win.console.log("[BridgeTracker]", label, data || "");
    }
  }

  function randomHex(len) {
    var out = "";
    if (win.crypto && win.crypto.getRandomValues) {
      var arr = new Uint8Array(Math.ceil(len / 2));
      win.crypto.getRandomValues(arr);
      for (var i = 0; i < arr.length; i++) {
        out += ("0" + arr[i].toString(16)).slice(-2);
      }
      return out.slice(0, len);
    }
    while (out.length < len) {
      out += Math.floor(Math.random() * 16).toString(16);
    }
    return out.slice(0, len);
  }

  function generateEventId(prefix) {
    return (prefix || "evt") + "_" + Date.now() + "_" + randomHex(8);
  }

  function getCookie(name) {
    var parts = (doc.cookie || "").split("; ");
    for (var i = 0; i < parts.length; i++) {
      var idx = parts[i].indexOf("=");
      if (idx > -1 && parts[i].slice(0, idx) === name) {
        return decodeURIComponent(parts[i].slice(idx + 1));
      }
    }
    return "";
  }

  function setCookie(name, value, days) {
    try {
      var maxAge = (days || 90) * 86400;
      var secure = win.location.protocol === "https:" ? "; Secure" : "";
      doc.cookie = name + "=" + encodeURIComponent(value) + "; path=/; max-age=" + maxAge + "; SameSite=Lax" + secure;
    } catch (_) {}
  }

  function ensureFbp() {
    var existing = getCookie("_fbp");
    if (existing) return existing;
    var rand10 = String(Math.floor(1000000000 + Math.random() * 9000000000));
    var fbp = "fb.1." + Date.now() + "." + rand10;
    setCookie("_fbp", fbp, 90);
    return fbp;
  }

  function ensureFbc() {
    var fbclid = searchParams.get("fbclid");
    if (fbclid) {
      // Preserve exact fbclid case per Meta specification
      var fbc = "fb.1." + Date.now() + "." + fbclid;
      setCookie("_fbc", fbc, 90);
      return fbc;
    }
    return getCookie("_fbc") || "";
  }

  function ensureExternalId() {
    var key = "bridge_ext_id";
    var ext = "";
    try {
      ext = win.localStorage.getItem(key) || "";
    } catch (_) {}
    if (!ext) ext = getCookie("_bext");
    if (!ext) {
      ext = "ext_" + Date.now() + "_" + randomHex(10);
    }
    try {
      win.localStorage.setItem(key, ext);
    } catch (_) {}
    setCookie("_bext", ext, 180);
    return ext;
  }

  var FBP = ensureFbp();
  var FBC = ensureFbc();
  var EXTERNAL_ID = ensureExternalId();

  // Persist incoming UTM / SubID query parameters in sessionStorage
  function loadAttributionContext() {
    var keys = [
      "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
      "placement", "adset", "ad", "sub_id1", "sub_id2", "sub_id3", "sub_id4", "sub_id5"
    ];
    var stored = {};
    try {
      var raw = win.sessionStorage.getItem("bridge_utm_ctx");
      if (raw) stored = JSON.parse(raw) || {};
    } catch (_) {}

    var updated = false;
    for (var i = 0; i < keys.length; i++) {
      var k = keys[i];
      var v = searchParams.get(k);
      if (v && v.trim()) {
        stored[k] = v.trim();
        updated = true;
      }
    }
    if (updated) {
      try {
        win.sessionStorage.setItem("bridge_utm_ctx", JSON.stringify(stored));
      } catch (_) {}
    }
    return stored;
  }

  var ATTR = loadAttributionContext();

  // Sanitize a single Shopee SubID segment: strip accents, replace '-' & symbols with '_', max 40 chars
  // Keeping '-' strictly as the separator between sub_id1..5 so Shopee columns never shift.
  function sanitizeSubId(value, fallback) {
    var raw = (value || "").toString().trim();
    if (!raw || /^\{\{.*\}\}$/.test(raw)) {
      raw = (fallback || "").toString().trim();
    }
    if (!raw) return "";
    var normalized = raw
      .replace(/đ/g, "d")
      .replace(/Đ/g, "D");
    if (normalized.normalize) {
      normalized = normalized.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    }
    normalized = normalized
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "_")
      .replace(/^_+|_+$/g, "")
      .replace(/_+/g, "_")
      .slice(0, 40);
    return normalized;
  }

  function buildSubIdString(productSlug, ctaSlot) {
    var s1 = sanitizeSubId(ATTR.sub_id1 || ATTR.utm_campaign, DEFAULT_SUBS.sub_id1 || "direct");
    var s2 = sanitizeSubId(ATTR.sub_id2 || ATTR.utm_term || ATTR.adset, DEFAULT_SUBS.sub_id2 || "broad");
    var s3 = sanitizeSubId(ATTR.sub_id3 || ATTR.utm_content || ATTR.ad, DEFAULT_SUBS.sub_id3 || "main");
    var sourcePiece = ATTR.sub_id4 || (ATTR.utm_source && ATTR.utm_medium ? ATTR.utm_source + "_" + ATTR.utm_medium : ATTR.utm_source || ATTR.placement);
    var s4 = sanitizeSubId(sourcePiece, DEFAULT_SUBS.sub_id4 || "bridge");
    var slotCombo = [productSlug, ctaSlot].filter(Boolean).join("_");
    var s5 = sanitizeSubId(ATTR.sub_id5 || slotCombo, "cta");

    return [s1 || "direct", s2 || "broad", s3 || "main", s4 || "bridge", s5 || "cta"].join("-");
  }

  function buildShopeeDestinationUrl(ctaEl) {
    var originUrl = (ctaEl.getAttribute("data-origin-url") || "").trim();
    var affiliateId = (ctaEl.getAttribute("data-affiliate-id") || cfg.affiliateId || "").trim();
    var rawHref = (ctaEl.getAttribute("data-shopee-url") || ctaEl.getAttribute("href") || "").trim();
    var productSlug = (ctaEl.getAttribute("data-product-id") || DEFAULT_PRODUCT.id || "sp01").trim();
    var ctaSlot = (ctaEl.getAttribute("data-cta-slot") || "cta").trim();
    var subId = buildSubIdString(productSlug, ctaSlot);

    // Mode 1 (Recommended): Dynamic Shopee an_redir link with clean origin_link + affiliate_id
    if (originUrl && affiliateId) {
      var anUrl =
        "https://s.shopee.vn/an_redir?origin_link=" +
        encodeURIComponent(originUrl) +
        "&affiliate_id=" +
        encodeURIComponent(affiliateId) +
        "&sub_id=" +
        encodeURIComponent(subId);
      return { url: anUrl, subId: subId, mode: "an_redir" };
    }

    // Mode 2: Existing Universal Link or an_redir URL -> update sub_id query param directly
    if (rawHref && (/an_redir/i.test(rawHref) || /universal-link/i.test(rawHref) || /utm_source=an_/i.test(rawHref))) {
      try {
        var parsed = new URL(rawHref, win.location.href);
        parsed.searchParams.set("sub_id", subId);
        return { url: parsed.toString(), subId: subId, mode: "universal_update" };
      } catch (_) {}
    }

    // Mode 3: Static shortlink (e.g. s.shopee.vn/xxxx) -> keep intact to avoid breaking redirect
    return { url: rawHref || "#", subId: subId, mode: "static_passthrough" };
  }

  // Initialize Meta Pixel asynchronously
  function initMetaPixel() {
    if (!HAS_REAL_PIXEL) {
      logDebug("Pixel skipped (placeholder or missing pixelId)", PIXEL_ID);
      return;
    }
    if (win.fbq) return;
    /* eslint-disable */
    !(function (f, b, e, v, n, t, s) {
      if (f.fbq) return;
      n = f.fbq = function () {
        n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments);
      };
      if (!f._fbq) f._fbq = n;
      n.push = n;
      n.loaded = !0;
      n.version = "2.0";
      n.queue = [];
      t = b.createElement(e);
      t.async = !0;
      t.src = v;
      s = b.getElementsByTagName(e)[0];
      s.parentNode.insertBefore(t, s);
    })(win, doc, "script", "https://connect.facebook.net/en_US/fbevents.js");
    /* eslint-enable */

    win.fbq("init", PIXEL_ID, { external_id: EXTERNAL_ID });
  }

  function sendCapi(payload, useBeacon) {
    if (!ENABLE_CAPI || !CAPI_ENDPOINT) return;
    var body = JSON.stringify(payload);
    logDebug("CAPI -> " + payload.event_name, payload);

    if (useBeacon && win.navigator && typeof win.navigator.sendBeacon === "function") {
      try {
        var blob = new Blob([body], { type: "application/json" });
        if (win.navigator.sendBeacon(CAPI_ENDPOINT, blob)) {
          return;
        }
      } catch (_) {}
    }

    if (typeof win.fetch === "function") {
      win.fetch(CAPI_ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: body,
        keepalive: true,
        credentials: "same-origin"
      }).catch(function () {});
    }
  }

  function trackEvent(eventName, customData, extraUserData, isStandard, useBeacon) {
    var eventId = generateEventId(eventName.toLowerCase().slice(0, 6));
    var data = customData || {};

    if (HAS_REAL_PIXEL && typeof win.fbq === "function") {
      try {
        win.fbq(isStandard === false ? "trackCustom" : "track", eventName, data, { eventID: eventId });
      } catch (_) {}
    }

    var userData = {
      fbp: FBP,
      fbc: FBC || undefined,
      external_id: EXTERNAL_ID
    };
    if (extraUserData) {
      if (extraUserData.em) userData.em = extraUserData.em;
      if (extraUserData.ph) userData.ph = extraUserData.ph;
    }

    sendCapi(
      {
        event_name: eventName,
        event_id: eventId,
        event_time: Math.floor(Date.now() / 1000),
        event_source_url: win.location.href,
        custom_data: data,
        user_data: userData
      },
      Boolean(useBeacon)
    );

    return eventId;
  }

  // Hydrate all [data-shopee-cta] links & attach 1-tap click tracking
  function bindShopeeCtas() {
    var ctas = doc.querySelectorAll("[data-shopee-cta]");
    for (var i = 0; i < ctas.length; i++) {
      (function (el) {
        var resolved = buildShopeeDestinationUrl(el);
        if (el.tagName === "A" && resolved.url && resolved.url !== "#") {
          el.setAttribute("href", resolved.url);
        }

        el.addEventListener("click", function (evt) {
          if (el.getAttribute("data-redirecting") === "1") {
            evt.preventDefault();
            return;
          }

          var dest = buildShopeeDestinationUrl(el);
          if (!dest.url || dest.url === "#") return;

          evt.preventDefault();
          el.setAttribute("data-redirecting", "1");

          var productId = el.getAttribute("data-product-id") || DEFAULT_PRODUCT.id || "sp01";
          var productName = el.getAttribute("data-product-name") || DEFAULT_PRODUCT.name || doc.title;
          var productValue = Number(el.getAttribute("data-product-value") || DEFAULT_PRODUCT.value || 0);
          var ctaSlot = el.getAttribute("data-cta-slot") || "cta";

          var eventData = {
            content_ids: [productId],
            content_name: productName,
            content_type: "product",
            value: productValue > 0 ? productValue : undefined,
            currency: CURRENCY,
            cta_slot: ctaSlot,
            sub_id: dest.subId
          };

          trackEvent("InitiateCheckout", eventData, null, true, true);
          if (FIRE_CUSTOM_OUTBOUND) {
            trackEvent("OutboundClick_Shopee", eventData, null, false, true);
          }

          var originalText = el.textContent;
          var loadingText = el.getAttribute("data-loading-text") || "Đang mở Shopee...";
          if (el.getAttribute("data-keep-label") !== "1") {
            el.textContent = loadingText;
          }

          if (DEBUG_MODE === "dryrun") {
            logDebug("DRYRUN redirect blocked. Destination:", dest);
            setTimeout(function () {
              el.removeAttribute("data-redirecting");
              el.textContent = originalText;
            }, 600);
            return;
          }

          setTimeout(function () {
            win.location.assign(dest.url);
            setTimeout(function () {
              el.removeAttribute("data-redirecting");
              if (el.getAttribute("data-keep-label") !== "1") {
                el.textContent = originalText;
              }
            }, 1500);
          }, REDIRECT_DELAY_MS);
        });
      })(ctas[i]);
    }
  }

  // Optional voucher mini-form (only active if user explicitly enabled it in page markup)
  function bindVoucherForm() {
    var form = doc.querySelector("[data-voucher-form]");
    if (!form) return;

    form.addEventListener("submit", function (evt) {
      evt.preventDefault();
      var input = form.querySelector("[data-voucher-contact]");
      var resultBox = doc.querySelector("[data-voucher-result]");
      var raw = input ? (input.value || "").trim() : "";
      if (!raw) return;

      var extraUser = {};
      if (raw.indexOf("@") > -1) {
        extraUser.em = raw.toLowerCase();
      } else {
        var digits = raw.replace(/\D+/g, "");
        if (digits.indexOf("0") === 0 && digits.length >= 9) {
          digits = "84" + digits.slice(1);
        }
        if (digits.length >= 9) {
          extraUser.ph = digits;
        }
      }

      trackEvent(
        "Lead",
        {
          content_ids: [DEFAULT_PRODUCT.id || "sp01"],
          content_name: DEFAULT_PRODUCT.name || doc.title,
          currency: CURRENCY,
          value: Number(DEFAULT_PRODUCT.value || 0) || undefined
        },
        extraUser,
        true,
        false
      );

      if (resultBox) {
        resultBox.hidden = false;
      }
      var btn = form.querySelector("button[type='submit']");
      if (btn) {
        btn.disabled = true;
        btn.textContent = "Đã mở gợi ý mã ưu đãi";
      }
    });
  }

  // Fire ViewContent once after engagement (3s dwell OR 25% scroll)
  function scheduleViewContent() {
    var fired = false;
    function fireOnce(reason) {
      if (fired) return;
      fired = true;
      win.removeEventListener("scroll", onScroll);
      trackEvent(
        "ViewContent",
        {
          content_ids: [DEFAULT_PRODUCT.id || "sp01"],
          content_name: DEFAULT_PRODUCT.name || doc.title,
          content_type: "product",
          value: Number(DEFAULT_PRODUCT.value || 0) || undefined,
          currency: CURRENCY,
          trigger: reason
        },
        null,
        true,
        false
      );
    }

    function onScroll() {
      var docEl = doc.documentElement;
      var scrollable = Math.max(docEl.scrollHeight - win.innerHeight, 1);
      if (win.scrollY / scrollable >= 0.25) {
        fireOnce("scroll_25");
      }
    }

    win.addEventListener("scroll", onScroll, { passive: true });
    setTimeout(function () {
      fireOnce("dwell_3s");
    }, 3000);
  }

  // Boot
  initMetaPixel();
  trackEvent("PageView", { page_type: cfg.pageType || "prelander" }, null, true, false);

  function onReady() {
    bindShopeeCtas();
    bindVoucherForm();
    scheduleViewContent();
  }

  if (doc.readyState === "loading") {
    doc.addEventListener("DOMContentLoaded", onReady);
  } else {
    onReady();
  }

  // Expose minimal API for Mini-store dynamic filtering / debugging
  win.BridgeTracker = {
    trackEvent: trackEvent,
    buildSubIdString: buildSubIdString,
    buildShopeeDestinationUrl: buildShopeeDestinationUrl
  };
})(window, document);
