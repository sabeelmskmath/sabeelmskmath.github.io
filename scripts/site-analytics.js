/* Optional Google Analytics for the academic website. */
(() => {
  "use strict";
  const id = "G-EHWT2LEB9M";
  const key = "sabeel-analytics-consent-v1";
  const disabled = "ga-disable-" + id;
  let choice = null;
  try {
    choice = localStorage.getItem(key);
  } catch (_) {}
  let started = false;
  let banner = null;

  function remember(value) {
    choice = value;
    try { localStorage.setItem(key, value); } catch (_) {}
  }

  function startAnalytics() {
    if (started || choice !== "allow") return;
    started = true;
    window[disabled] = false;
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
    const gtag = window.gtag;
    gtag("consent", "default", {
      analytics_storage: "denied", ad_storage: "denied",
      ad_user_data: "denied", ad_personalization: "denied"
    });
    gtag("consent", "update", { analytics_storage: "granted" });
    gtag("js", new Date());
    gtag("config", id, {
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
      page_location: location.origin + location.pathname
    });
    const script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    document.head.appendChild(script);
  }

  function decline() {
    remember("decline");
    window[disabled] = true;
    if (started) {
      for (const item of document.cookie.split(";")) {
        const name = item.split("=")[0].trim();
        if (/^_ga(?:_|$)/.test(name)) {
          document.cookie = name + "=; Max-Age=0; Path=/";
          document.cookie = name + "=; Max-Age=0; Path=/; Domain=" + location.hostname;
        }
      }
      // Reload with the Google tag entirely blocked.
      location.reload();
    }
    closeBanner();
  }

  function closeBanner() {
    if (banner) { banner.remove(); banner = null; }
  }

  function button(label, fn) {
    const el = document.createElement("button");
    el.type = "button";
    el.textContent = label;
    el.addEventListener("click", fn);
    el.style.cssText = "font:inherit;line-height:1.4;padding:.5rem .8rem;border:1px solid currentColor;border-radius:.4rem;cursor:pointer;background:#fff;color:#173454";
    return el;
  }

  function showBanner() {
    if (banner) return;
    banner = document.createElement("section");
    banner.setAttribute("role", "region");
    banner.setAttribute("aria-label", "Website analytics preferences");
    banner.style.cssText = "position:fixed;bottom:1rem;right:1rem;z-index:10000;width:min(390px,calc(100vw - 2rem));box-sizing:border-box;padding:1rem;background:#fff;color:#173454;border:1px solid #b8c6d5;border-radius:.7rem;box-shadow:0 4px 20px #0003;font:14px/1.5 system-ui,sans-serif";
    const heading = document.createElement("strong");
    heading.textContent = "Optional website analytics";
    const body = document.createElement("p");
    body.style.margin = ".5rem 0";
    body.textContent = "Allow Google Analytics to help understand page visits and clicks on PDF resources. Analytics uses cookies; advertising personalization is disabled in this integration. You can change your choice anytime.";
    const privacy = document.createElement("a");
    privacy.href = "https://policies.google.com/privacy";
    privacy.textContent = "Google privacy policy";
    privacy.target = "_blank";
    privacy.rel = "noopener noreferrer";
    privacy.style.color = "#174c91";
    const actions = document.createElement("div");
    actions.style.cssText = "display:flex;flex-wrap:wrap;gap:.5rem;margin-top:.75rem";
    actions.append(button("Allow analytics", () => {
      remember("allow");
      closeBanner();
      startAnalytics();
    }), button("Decline", decline));
    banner.append(heading, body, privacy, actions);
    document.body.appendChild(banner);
  }

  function init() {
    const preference = button("Analytics preferences", showBanner);
    preference.style.cssText = "font:inherit;font-size:.85rem;text-decoration:underline;background:transparent;border:0;color:inherit;cursor:pointer;padding:.35rem";
    preference.setAttribute("aria-label", "Change website analytics preferences");
    const footer = document.querySelector("footer") || document.body;
    footer.appendChild(preference);
    // The tag never loads for undecided or declined visitors.
    if (choice === "allow") startAnalytics();
    else if (choice !== "decline") showBanner();

    // A distinct event avoids duplicating GA4's automatic file_download event.
    document.addEventListener("click", (event) => {
      if (choice !== "allow" || !started || typeof window.gtag !== "function") return;
      const anchor = event.target instanceof Element ? event.target.closest("a[href]") : null;
      if (!anchor) return;
      let url;
      try { url = new URL(anchor.href, location.href); } catch (_) { return; }
      // Send only the path of local PDF links, not form text, query parameters, or fragments.
      if (url.origin !== location.origin || !/\.pdf$/i.test(url.pathname)) return;
      window.gtag("event", "academic_pdf_open", {
        file_name: url.pathname.split("/").pop(),
        link_url: url.origin + url.pathname,
        page_location: location.origin + location.pathname
      });
    }, true);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init, { once: true });
  else init();
})();
