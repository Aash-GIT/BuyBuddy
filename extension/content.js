console.log("BuyBuddy extension loaded!");

// ============================================================
// PART 1: READ ONE PRODUCT (PRODUCT PAGE)
// ============================================================

function getText(selectors) {
  for (const selector of selectors) {
    const value = document.querySelector(selector)?.textContent?.trim();
    if (value) return value;
  }
  return null;
}

// Reads structured product data from the page
function getStructuredProduct() {
  const scripts = document.querySelectorAll('script[type="application/ld+json"]');

  for (const s of scripts) {
    try {
      const data = JSON.parse(s.textContent);
      const list = Array.isArray(data) ? data : [data];

      for (const entry of list) {
        const items = entry["@graph"] || [entry];

        for (const item of items) {
          const type = item["@type"];
          const isProduct =
            type === "Product" ||
            (Array.isArray(type) && type.includes("Product"));

          if (isProduct) return item;
        }
      }
    } catch (e) {
      // Ignore invalid JSON-LD blocks
    }
  }

  return null;
}

function getProduct() {
  const ld = getStructuredProduct();
  const offer = Array.isArray(ld?.offers) ? ld.offers[0] : ld?.offers;
  const meta = (name) =>
    document.querySelector(`meta[property="${name}"]`)?.content || null;
  const isFlipkartProduct = location.pathname.includes("/p/");

  const ldPrice = offer?.price
    ? (offer.priceCurrency === "INR" ? "₹" : "") + offer.price
    : null;

  const ldRating = ld?.aggregateRating?.ratingValue
    ? ld.aggregateRating.ratingValue + " out of 5"
    : null;

  const ldImage = Array.isArray(ld?.image) ? ld.image[0] : ld?.image;

  return {
    title:
      getText(["#productTitle"]) ||
      ld?.name ||
      (isFlipkartProduct ? meta("og:title") : null),

    price:
      getText([
        "#corePrice_feature_div .a-offscreen",
        "#corePriceDisplay_desktop_feature_div .a-offscreen",
        "#apex_desktop .a-offscreen",
        ".priceToPay .a-offscreen",
        ".a-price .a-offscreen",
        "#priceblock_ourprice",
        "#priceblock_dealprice",
        "#price_inside_buybox",
        ".a-price-whole"
      ]) || ldPrice,

    rating:
      getText([
        '[data-hook="rating-out-of-text"]',
        "#acrPopover .a-icon-alt"
      ]) || ldRating,

    image:
      document.querySelector("#landingImage")?.src ||
      document.querySelector("#imgTagWrapperId img")?.src ||
      ldImage ||
      (isFlipkartProduct ? meta("og:image") : null),

    url: window.location.href
  };
}

// ============================================================
// PART 2: READ MANY PRODUCTS (SEARCH RESULTS)
// ============================================================

const MAX_LISTINGS = 10;

// ---------- AMAZON ----------

function getAmazonListings() {
  const cards = document.querySelectorAll('[data-component-type="s-search-result"]');
  const out = [];

  for (const card of cards) {
    if (out.length >= MAX_LISTINGS) break;

    const h2 = card.querySelector("h2");
    const title = h2?.textContent?.trim();
    const price = card.querySelector(".a-price .a-offscreen")?.textContent?.trim() || null;

    // Skip cards that do not have enough product information
    if (!title || !price) continue;

    // Best choice: a clean link built from the product ID
    const asin = card.getAttribute("data-asin");
    let url = asin ? "https://www.amazon.in/dp/" + asin : null;

    // Backup: the link on the page
    if (!url) {
      url =
        h2?.closest("a")?.href ||
        h2?.querySelector("a")?.href ||
        card.querySelector('a[href*="/dp/"]')?.href ||
        null;
    }

    out.push({
      title: title,
      price: price,
      rating: card.querySelector(".a-icon-alt")?.textContent?.trim() || null,
      image: card.querySelector("img.s-image")?.src || null,
      url: url
    });
  }

  return out;
}

// ---------- FLIPKART ----------

function getFlipkartListings() {
  const out = [];
  const seen = new Set();
  const links = document.querySelectorAll('a[href*="/p/"]');

  for (const a of links) {
    if (out.length >= MAX_LISTINGS) break;
    if (seen.has(a.pathname)) continue;

    // Climb up to find the product card
    let card = a;
    for (let i = 0; i < 6 && card.parentElement; i++) {
      card = card.parentElement;
      if (card.textContent.includes("₹") && card.querySelector("img")) break;
    }

    const text = card.textContent || "";
    const price = (text.match(/₹\s?[\d,]+/) || [null])[0];
    if (!price) continue;

    const title =
      a.getAttribute("title") ||
      card.querySelector("img")?.alt ||
      a.textContent.trim();
    if (!title) continue;

    const ratingMatch = text.match(/\b([1-5]\.\d)\b/);

    seen.add(a.pathname);
    out.push({
      title: title,
      price: price,
      rating: ratingMatch ? ratingMatch[1] + " out of 5" : null,
      image: card.querySelector("img")?.src || null,
      url: a.href
    });
  }

  return out;
}

// ============================================================
// PART 3: GET PRODUCTS (always gives a list)
// ============================================================

function getProducts() {
  const single = getProduct();

  // Product page
  if (single.title) return [single];

  // Search pages
  if (location.hostname.includes("amazon")) return getAmazonListings();
  if (location.hostname.includes("flipkart")) return getFlipkartListings();

  return [];
}

// ============================================================
// PART 4: WAIT FOR PRODUCTS TO LOAD
// ============================================================

let tries = 0;

function extractProducts() {
  const products = getProducts();
  tries++;

  if (products.length > 0 || tries >= 5) {
    console.log("BuyBuddy extracted products:", products);
  } else {
    setTimeout(extractProducts, 1000);
  }
}

extractProducts();

// ============================================================
// PART 5: BRIDGE TO THE BACKEND (used by Person 3's chat code)
// Her chat calls window.BuyBuddyAPI. Inside the extension, the
// messages travel through background.js instead of going
// straight to Flask, and the products are added automatically.
// ============================================================

window.BuyBuddyAPI = {
  checkBackend() {
    return new Promise((resolve) => {
      try {
        chrome.runtime.sendMessage({ type: "CHECK" }, (res) => {
          if (chrome.runtime.lastError) {
            resolve({ online: false });
            return;
          }
          resolve({ online: !!(res && res.online) });
        });
      } catch (e) {
        resolve({ online: false });
      }
    });
  },

  sendMessage(message) {
    return new Promise((resolve, reject) => {
      try {
        chrome.runtime.sendMessage(
          { type: "CHAT", message: message, products: getProducts() },
          (res) => {
            if (chrome.runtime.lastError || !res || !res.ok) {
              reject(new Error((res && res.error) || "Could not reach the backend"));
            } else {
              resolve(res);
            }
          }
        );
      } catch (e) {
        reject(e);
      }
    });
  }
};

// ============================================================
// PART 6: THE BUYBUDDY WIDGET (built by Person 3's code)
// ============================================================

const ASSET = (name) => chrome.runtime.getURL("assets/" + name);

// Adds a BuyBuddy chat bubble (same structure as Person 3's design)
function addBotMessage(chatMessages, text, before) {
  const messageDiv = document.createElement("div");
  messageDiv.className = "message bot-message";

  const avatar = document.createElement("div");
  avatar.className = "message-avatar";
  const img = document.createElement("img");
  img.src = ASSET("mascot-happy.png");
  img.alt = "BuyBuddy";
  avatar.appendChild(img);
  messageDiv.appendChild(avatar);

  const content = document.createElement("div");
  content.className = "message-content";
  const p = document.createElement("p");
  p.textContent = text;
  content.appendChild(p);
  messageDiv.appendChild(content);

  if (before && before.parentNode === chatMessages) {
    chatMessages.insertBefore(messageDiv, before);
  } else {
    chatMessages.appendChild(messageDiv);
  }
  chatMessages.scrollTop = chatMessages.scrollHeight;
  return messageDiv;
}

// Short text about the products on the current page
function describeProducts(products) {
  if (products.length === 1) {
    const p = products[0];
    return (
      "I found this product:\n\n" +
      "📦 " + p.title + "\n" +
      "💰 " + (p.price || "Price not found") + "\n" +
      "⭐ " + (p.rating || "No rating")
    );
  }

  if (products.length > 1) {
    let text = "I can see " + products.length + " products on this page:\n";
    products.slice(0, 3).forEach((p, i) => {
      const shortTitle = p.title.length > 50 ? p.title.slice(0, 50) + "..." : p.title;
      text += "\n" + (i + 1) + ". " + shortTitle + " - " + p.price;
    });
    if (products.length > 3) text += "\n...and " + (products.length - 3) + " more!";
    return text;
  }

  return null;
}

function createWidget() {
  // Prevent duplicate widgets
  if (document.getElementById("buybuddy-host")) return;

  // Protected box, so Amazon and Flipkart styles can't change our design
  const host = document.createElement("div");
  host.id = "buybuddy-host";
  host.style.cssText = "position:fixed;bottom:0;right:0;z-index:2147483647;";
  const shadow = host.attachShadow({ mode: "open" });

  // Person 3's CSS (loaded from widget_css.js)
  const rawCss = window.BB_CSS;
  let css = typeof rawCss === "string" ? rawCss : (rawCss && rawCss.value) || "";
  if (!css) console.error("BuyBuddy: widget CSS is missing");
  css = css.replace(/:root/g, ":host");

  const style = document.createElement("style");
  style.textContent =
    ":host { all: initial; font-family: 'Nunito', Arial, sans-serif; }\n" +
    css +
    "\n.hidden { display: none !important; }" +
    "\n.message-content p { white-space: pre-wrap; }" +
    "\n#mascotFace { max-width: 100px; max-height: 100px; object-fit: contain; }";
  shadow.appendChild(style);

  document.body.appendChild(host);

  // Person 3's widget.js builds the mascot and chat window
  if (!window.BuyBuddy || typeof window.BuyBuddy.mount !== "function") {
    console.error("BuyBuddy: widget files did not load. Check manifest.json.");
    return;
  }

  window.BuyBuddy.mount(shadow, {
    assetBaseUrl: chrome.runtime.getURL("assets/")
  });

  const container = shadow.querySelector(".buybuddy-root");
  if (!container) return;

  const chatMessages = container.querySelector("#chatMessages");
  const mascotButton = container.querySelector("#mascotButton");
  const newChatButton = container.querySelector("#newChatButton");

  // Give the mascot picture its design class, plus the glow and dot
  // from Person 3's original design
  container.querySelector("#mascotFace")?.classList.add("mascot-face");

  if (mascotButton) {
    const glow = document.createElement("span");
    glow.className = "mascot-glow";
    mascotButton.insertBefore(glow, mascotButton.firstChild);

    const dot = document.createElement("span");
    dot.className = "notification-dot";
    mascotButton.appendChild(dot);
  }

  // Welcome message and quick suggestions
  const suggestions = document.createElement("div");
  suggestions.className = "suggestions";
  suggestions.innerHTML =
    "<p>QUICK SUGGESTIONS</p>" +
    '<button type="button" class="suggestion-btn">🔍 Find products</button>' +
    '<button type="button" class="suggestion-btn">⭐ Compare products</button>' +
    '<button type="button" class="suggestion-btn">🏷️ Find best deals</button>';

  addBotMessage(
    chatMessages,
    "Hi there! I'm BuyBuddy! ✨\n\nYour little shopping companion is here! What are we looking for today?"
  );
  chatMessages.appendChild(suggestions);

  // The first time the chat opens, tell the person what products we see
  mascotButton.addEventListener(
    "click",
    () => {
      const text = describeProducts(getProducts());
      if (text) addBotMessage(chatMessages, text, suggestions);
    },
    { once: true }
  );

  // "+" button: start a fresh conversation in the backend too
  if (newChatButton) {
    newChatButton.addEventListener("click", () => {
      try {
        chrome.runtime.sendMessage({ type: "NEW_CHAT" });
      } catch (e) {}
    });
  }

  // Show Online / Offline in the chat header
  async function refreshStatus() {
    try {
      const res = await window.BuyBuddyAPI.checkBackend();
      if (typeof window.updateConnectionStatus === "function") {
        window.updateConnectionStatus(res.online, container);
      }
    } catch (e) {}
  }

  refreshStatus();
  setInterval(refreshStatus, 15000);
}

createWidget();