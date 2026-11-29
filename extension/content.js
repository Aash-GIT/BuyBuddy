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

    // Find the product link: around the title, inside it, or any /dp/ link
    let url =
      h2?.closest("a")?.href ||
      h2?.querySelector("a")?.href ||
      card.querySelector('a[href*="/dp/"]')?.href ||
      null;

    // Backup: build a clean link from the product ID
    const asin = card.getAttribute("data-asin");
    if (!url && asin) {
      url = "https://www.amazon.in/dp/" + asin;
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
// PART 5: BUYBUDDY WIDGET (design by Person 3)
// ============================================================

const ASSET = (name) => chrome.runtime.getURL("assets/" + name);

async function createWidget() {
  // Prevent duplicate widgets
  if (document.getElementById("buybuddy-host")) return;

  // Protected box, so Amazon and Flipkart styles can't change our design
  const host = document.createElement("div");
  host.id = "buybuddy-host";
  host.style.cssText = "position:fixed;bottom:0;right:0;z-index:2147483647;";
  const shadow = host.attachShadow({ mode: "open" });

  // ---------- Load Person 3's CSS ----------
  // First choice: widget_css.js (loaded by manifest.json)
  let css = "";
  const raw = window.BB_CSS;
  if (typeof raw === "string") {
    css = raw;
  } else if (raw && typeof raw.value === "string") {
    css = raw.value;
  }

  // Second choice: read widget.css directly
  if (!css) {
    try {
      const response = await fetch(chrome.runtime.getURL("widget.css"));
      if (!response.ok) throw new Error("HTTP " + response.status);
      css = await response.text();
    } catch (error) {
      console.error("BuyBuddy: could not load widget CSS", error);
    }
  }

  css = css.replace(/:root/g, ":host");

  const style = document.createElement("style");
  style.textContent =
    ":host { all: initial; font-family: 'Nunito', Arial, sans-serif; }\n" +
    css +
    "\n.hidden { display: none !important; }" +
    "\n.message-content p { white-space: pre-wrap; }";
  shadow.appendChild(style);

  // ---------- Widget HTML ----------
  const wrapper = document.createElement("div");
  wrapper.innerHTML = `
    <div class="buybuddy-widget">

      <button type="button" id="mascotButton" class="mascot-button" aria-label="Open BuyBuddy assistant">
        <span class="mascot-glow"></span>
        <img id="mascotFace" class="mascot-face" src="${ASSET("mascot-happy.png")}" alt="BuyBuddy mascot">
        <span class="notification-dot"></span>
      </button>

      <section id="chatWindow" class="chat-window hidden" aria-label="BuyBuddy chat assistant">

        <header class="chat-header">
          <div class="bot-profile">
            <div class="bot-avatar">
              <img id="mascotHeaderFace" src="${ASSET("mascot-happy.png")}" alt="BuyBuddy">
            </div>
            <div>
              <h3>BuyBuddy</h3>
              <span class="online-status"><span></span>Online &amp; ready to help</span>
            </div>
          </div>
          <div class="header-actions">
            <button type="button" id="minimizeButton" aria-label="Minimize chat" title="Minimize">−</button>
            <button type="button" id="closeButton" aria-label="Close chat" title="Close">×</button>
          </div>
        </header>

        <div id="chatMessages" class="chat-messages">
          <div class="message bot-message">
            <div class="message-avatar">
              <img src="${ASSET("mascot-happy.png")}" alt="BuyBuddy">
            </div>
            <div class="message-content">
              <p>Hi there! I'm <strong>BuyBuddy</strong>! ✨</p>
              <p>Your little shopping companion is here! What are we looking for today?</p>
              <span class="message-time">Just now</span>
            </div>
          </div>

          <div class="suggestions">
            <p>QUICK SUGGESTIONS</p>
            <button type="button" class="suggestion-btn">🔍 Find products</button>
            <button type="button" class="suggestion-btn">⭐ Compare products</button>
            <button type="button" class="suggestion-btn">🏷️ Find best deals</button>
          </div>
        </div>

        <footer class="chat-input-area">
          <input type="text" id="userInput" placeholder="Ask me anything..."
                 autocomplete="off" aria-label="Enter your message">
          <button type="button" id="sendButton" aria-label="Send message">➤</button>
        </footer>

        <div class="chat-footer">Made with 💜 by BuyBuddy</div>
      </section>
    </div>
  `;

  shadow.appendChild(wrapper);
  document.body.appendChild(host);

  // ---------- Find the elements ----------
  const $ = (id) => shadow.getElementById(id);
  const mascotButton = $("mascotButton");
  const mascotFace = $("mascotFace");
  const mascotHeaderFace = $("mascotHeaderFace");
  const chatWindow = $("chatWindow");
  const chatMessages = $("chatMessages");
  const userInput = $("userInput");

  // ---------- Mascot moods ----------
  const expressions = {
    happy: "mascot-happy.png",
    thinking: "mascot-thinking.png",
    excited: "mascot-excited.png",
    curious: "mascot-curious.png",
    confused: "mascot-confused.png",
    sleeping: "mascot-sleeping.png"
  };

  function updateMascot(state) {
    if (!expressions[state]) return;
    mascotFace.src = ASSET(expressions[state]);
    mascotHeaderFace.src = ASSET(expressions[state]);
  }

  // ---------- Messages ----------
  function addMessage(text, sender) {
    const messageDiv = document.createElement("div");
    messageDiv.classList.add("message");

    if (sender === "user") {
      messageDiv.classList.add("user-message");
    } else {
      const avatar = document.createElement("div");
      avatar.className = "message-avatar";
      const img = document.createElement("img");
      img.src = ASSET("mascot-happy.png");
      img.alt = "BuyBuddy";
      avatar.appendChild(img);
      messageDiv.appendChild(avatar);
    }

    const content = document.createElement("div");
    content.className = "message-content";
    const p = document.createElement("p");
    p.textContent = text;
    content.appendChild(p);
    messageDiv.appendChild(content);

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return messageDiv;
  }

  function showProductInfo() {
    const products = getProducts();

    if (products.length === 1) {
      const p = products[0];
      addMessage(
        "I found this product:\n\n" +
        "📦 " + p.title + "\n" +
        "💰 " + (p.price || "Price not found") + "\n" +
        "⭐ " + (p.rating || "No rating"),
        "bot"
      );
    } else if (products.length > 1) {
      let text = "I can see " + products.length + " products on this page:\n";
      products.slice(0, 3).forEach((p, i) => {
        const shortTitle = p.title.length > 50 ? p.title.slice(0, 50) + "..." : p.title;
        text += "\n" + (i + 1) + ". " + shortTitle + " - " + p.price;
      });
      if (products.length > 3) text += "\n...and " + (products.length - 3) + " more!";
      addMessage(text, "bot");
    }
  }

  // ---------- Open, close, minimize ----------
  let firstOpen = true;

  mascotButton.addEventListener("click", () => {
    chatWindow.classList.remove("hidden");
    mascotButton.style.display = "none";
    updateMascot("happy");
    userInput.focus();
    if (firstOpen) {
      firstOpen = false;
      showProductInfo();
    }
  });

  $("closeButton").addEventListener("click", () => {
    chatWindow.classList.add("hidden");
    mascotButton.style.display = "flex";
    updateMascot("happy");
  });

  $("minimizeButton").addEventListener("click", () => {
    chatWindow.classList.add("hidden");
    mascotButton.style.display = "flex";
    updateMascot("sleeping");
  });

  // ---------- Send a message to the backend ----------
  function sendMessage() {
    const text = userInput.value.trim();
    if (!text) return;

    addMessage(text, "user");
    userInput.value = "";
    updateMascot("thinking");
    const thinking = addMessage("Thinking... 🦊", "bot");

    chrome.runtime.sendMessage(
      { type: "CHAT", message: text, products: getProducts() },
      (response) => {
        thinking.remove();
        if (chrome.runtime.lastError || !response || !response.ok) {
          addMessage("Oops! I couldn't reach the server. Is the backend running? 😢", "bot");
          updateMascot("confused");
        } else {
          addMessage(response.reply, "bot");
          updateMascot(response.mascot_state || "happy");
        }
      }
    );
  }

  $("sendButton").addEventListener("click", sendMessage);

  userInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      sendMessage();
    }
  });

  // Quick suggestion buttons
  chatMessages.addEventListener("click", (e) => {
    const button = e.target.closest(".suggestion-btn");
    if (!button) return;
    userInput.value = button.textContent.replace(/^[^\w]+/, "").trim();
    sendMessage();
  });
}

// ============================================================
// START BUYBUDDY
// ============================================================

createWidget();