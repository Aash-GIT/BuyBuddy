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

// ---------- PART 2: The BuyBuddy widget (design by Person 3) ----------

const ASSET = (name) => chrome.runtime.getURL("assets/" + name);

async function createWidget() {
  if (document.getElementById("buybuddy-host")) return;

  // A protected box, so Amazon and Flipkart styles can't change our design
  const host = document.createElement("div");
  host.id = "buybuddy-host";
  host.style.cssText = "position:fixed;bottom:0;right:0;z-index:2147483647;";
  const shadow = host.attachShadow({ mode: "open" });

  // Load Person 3's CSS (through background.js)
  let css = "";
  try {
    const res = await chrome.runtime.sendMessage({ type: "GET_CSS" });
    if (res && res.ok) {
      css = res.css.replace(/:root/g, ":host");
    } else {
      console.error("BuyBuddy: could not load widget.css", res && res.error);
    }
  } catch (e) {
    console.error("BuyBuddy: could not load widget.css", e);
  }

  const style = document.createElement("style");
  style.textContent =
    ":host { all: initial; font-family: 'Nunito', Arial, sans-serif; }\n" +
    css +
    "\n.hidden { display: none !important; }" +
    "\n.message-content p { white-space: pre-wrap; }";
  shadow.appendChild(style);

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
      { type: "CHAT", message: text, product: getProduct() },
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

createWidget();