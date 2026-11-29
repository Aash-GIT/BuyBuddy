console.log("BuyBuddy extension loaded!");

// ---------- PART 1: Read the product ----------

function getText(selectors) {
  for (const selector of selectors) {
    const value = document.querySelector(selector)?.textContent?.trim();
    if (value) return value;
  }
  return null;
}

// Reads the product data that shopping sites hide in the page for Google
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
            type === "Product" || (Array.isArray(type) && type.includes("Product"));
          if (isProduct) return item;
        }
      }
    } catch (e) {}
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

let currentProduct = getProduct();
let tries = 0;

function extractProduct() {
  currentProduct = getProduct();
  tries++;

  if (currentProduct.price || tries >= 5) {
    console.log("BuyBuddy extracted product:", currentProduct);
  } else {
    setTimeout(extractProduct, 1000);
  }
}

extractProduct();

// ---------- PART 2: Floating fox and chat window ----------

const foxUrl = chrome.runtime.getURL("fox.png");

const style = document.createElement("style");
style.textContent = `
  #bb-fox {
    position: fixed; bottom: 20px; right: 20px;
    width: 75px; height: auto; cursor: pointer;
    border-radius: 20px;
    box-shadow: 0 4px 14px rgba(0,0,0,0.3);
    z-index: 2147483647;
    transition: transform 0.2s;
  }
  #bb-fox:hover { transform: scale(1.1); }

  #bb-chat {
    position: fixed; bottom: 120px; right: 20px;
    width: 330px; height: 460px;
    background: white; border-radius: 16px;
    box-shadow: 0 8px 30px rgba(0,0,0,0.3);
    z-index: 2147483647;
    display: none; flex-direction: column;
    font-family: Arial, sans-serif; overflow: hidden;
  }
  #bb-chat.open { display: flex; }

  #bb-header {
    background: #ede7fb; padding: 10px 12px;
    display: flex; align-items: center; gap: 10px;
    color: #3b2a7a;
  }
  #bb-header img {
    width: 40px; height: 40px; border-radius: 50%;
    object-fit: cover; object-position: top;
  }
  #bb-header div { flex: 1; font-size: 15px; }
  #bb-header small { color: #2e9e4f; font-size: 12px; }
  #bb-close { cursor: pointer; font-size: 18px; }

  #bb-messages {
    flex: 1; overflow-y: auto; padding: 12px;
    background: #faf8ff;
  }
  .bb-msg {
    padding: 10px 12px; margin-bottom: 10px;
    border-radius: 12px; font-size: 14px;
    max-width: 85%; line-height: 1.4; color: #222;
    white-space: pre-wrap;
  }
  .bb-bot { background: #ede7fb; }
  .bb-user { background: #7c4dff; color: white; margin-left: auto; }

  #bb-buttons { padding: 0 12px 8px; background: #faf8ff; }
  .bb-quick {
    display: block; width: 100%; margin-bottom: 6px;
    padding: 8px; border: 1px solid #d6ccf5;
    background: white; border-radius: 10px;
    cursor: pointer; font-size: 13px; color: #3b2a7a;
  }
  .bb-quick:hover { background: #ede7fb; }

  #bb-inputbar {
    display: flex; gap: 6px; padding: 10px;
    border-top: 1px solid #eee; background: white;
  }
  #bb-input {
    flex: 1; padding: 8px 10px; border: 1px solid #ccc;
    border-radius: 10px; font-size: 14px; color: #222;
  }
  #bb-send {
    background: #7c4dff; color: white; border: none;
    border-radius: 10px; padding: 0 14px;
    cursor: pointer; font-size: 16px;
  }
`;
document.head.appendChild(style);

// The fox
const fox = document.createElement("img");
fox.id = "bb-fox";
fox.src = foxUrl;
document.body.appendChild(fox);

// The chat window
const chat = document.createElement("div");
chat.id = "bb-chat";
chat.innerHTML = `
  <div id="bb-header">
    <img src="${foxUrl}">
    <div><b>BuyBuddy</b><br><small>● Online</small></div>
    <span id="bb-close">✕</span>
  </div>
  <div id="bb-messages"></div>
  <div id="bb-buttons">
    <button class="bb-quick" data-q="Tell me about this product">🔍 About this product</button>
    <button class="bb-quick" data-q="Is this worth buying?">⭐ Is this worth buying?</button>
  </div>
  <div id="bb-inputbar">
    <input id="bb-input" placeholder="Ask me anything...">
    <button id="bb-send">➤</button>
  </div>
`;
document.body.appendChild(chat);

const messages = chat.querySelector("#bb-messages");
const input = chat.querySelector("#bb-input");

function addMessage(text, who) {
  const div = document.createElement("div");
  div.className = "bb-msg " + (who === "user" ? "bb-user" : "bb-bot");
  div.textContent = text;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
  return div;
}

function showProductInfo() {
  currentProduct = getProduct();
  const p = currentProduct;
  if (p.title) {
    addMessage(
      "I found this product:\n\n" +
      "📦 " + p.title + "\n" +
      "💰 " + (p.price || "Price not found") + "\n" +
      "⭐ " + (p.rating || "No rating"),
      "bot"
    );
  } else {
    addMessage("Open a product page and I can tell you about it!", "bot");
  }
}

// ---------- PART 3: Talk to the Flask server ----------

function handleQuestion(question) {
  addMessage(question, "user");
  const thinking = addMessage("Thinking... 🦊", "bot");

  chrome.runtime.sendMessage(
    { type: "CHAT", message: question, product: getProduct() },
    (response) => {
      thinking.remove();
      if (chrome.runtime.lastError || !response || !response.ok) {
        addMessage("Oops! I couldn't reach the server. Is Flask running? 😢", "bot");
      } else {
        addMessage(response.reply, "bot");
      }
    }
  );
}

// Open and close
let firstOpen = true;

fox.addEventListener("click", () => {
  chat.classList.toggle("open");
  if (chat.classList.contains("open") && firstOpen) {
    firstOpen = false;
    addMessage("Hi! I'm BuyBuddy! 👋 How can I help you find the perfect product today?", "bot");
    showProductInfo();
  }
});

chat.querySelector("#bb-close").addEventListener("click", () => {
  chat.classList.remove("open");
});

// Quick buttons
chat.querySelectorAll(".bb-quick").forEach((btn) => {
  btn.addEventListener("click", () => handleQuestion(btn.dataset.q));
});

// Send button and Enter key
function sendMessage() {
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  handleQuestion(text);
}

chat.querySelector("#bb-send").addEventListener("click", sendMessage);
input.addEventListener("keydown", (e) => {
  if (e.key === "Enter") sendMessage();
});