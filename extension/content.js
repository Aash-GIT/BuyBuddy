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
  const scripts = document.querySelectorAll(
    'script[type="application/ld+json"]'
  );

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

          if (isProduct) {
            return item;
          }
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

  const offer = Array.isArray(ld?.offers)
    ? ld.offers[0]
    : ld?.offers;

  const meta = (name) =>
    document.querySelector(`meta[property="${name}"]`)?.content || null;

  const isFlipkartProduct = location.pathname.includes("/p/");

  const ldPrice = offer?.price
    ? (offer.priceCurrency === "INR" ? "₹" : "") + offer.price
    : null;

  const ldRating = ld?.aggregateRating?.ratingValue
    ? ld.aggregateRating.ratingValue + " out of 5"
    : null;

  const ldImage = Array.isArray(ld?.image)
    ? ld.image[0]
    : ld?.image;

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
  const cards = document.querySelectorAll(
    '[data-component-type="s-search-result"]'
  );

  const out = [];

  for (const card of cards) {
    if (out.length >= MAX_LISTINGS) break;

    const title =
      card.querySelector("h2")?.textContent?.trim();

    const price =
      card.querySelector(".a-price .a-offscreen")
        ?.textContent?.trim() || null;

    // Skip cards that do not have enough product information
    if (!title || !price) continue;

    out.push({
      title: title,

      price: price,

      rating:
        card.querySelector(".a-icon-alt")
          ?.textContent?.trim() || null,

      image:
        card.querySelector("img.s-image")?.src || null,

      url:
        card.querySelector("h2 a")?.href || null
    });
  }

  return out;
}


// ---------- FLIPKART ----------

function getFlipkartListings() {
  const out = [];
  const seen = new Set();

  const links = document.querySelectorAll(
    'a[href*="/p/"]'
  );

  for (const a of links) {
    if (out.length >= MAX_LISTINGS) break;

    if (seen.has(a.pathname)) continue;

    // Climb up to find the product card
    let card = a;

    for (
      let i = 0;
      i < 6 && card.parentElement;
      i++
    ) {
      card = card.parentElement;

      if (
        card.textContent.includes("₹") &&
        card.querySelector("img")
      ) {
        break;
      }
    }

    const text = card.textContent || "";

    const price =
      (text.match(/₹\s?[\d,]+/) || [null])[0];

    if (!price) continue;

    const title =
      a.getAttribute("title") ||
      card.querySelector("img")?.alt ||
      a.textContent.trim();

    if (!title) continue;

    const ratingMatch =
      text.match(/\b([1-5]\.\d)\b/);

    seen.add(a.pathname);

    out.push({
      title: title,

      price: price,

      rating:
        ratingMatch
          ? ratingMatch[1] + " out of 5"
          : null,

      image:
        card.querySelector("img")?.src || null,

      url: a.href
    });
  }

  return out;
}


// ============================================================
// PART 3: GET PRODUCTS
// ============================================================

function getProducts() {
  const single = getProduct();

  // Product page
  if (single.title) {
    return [single];
  }

  // Amazon search page
  if (location.hostname.includes("amazon")) {
    return getAmazonListings();
  }

  // Flipkart search page
  if (location.hostname.includes("flipkart")) {
    return getFlipkartListings();
  }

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
    console.log(
      "BuyBuddy extracted products:",
      products
    );
  } else {
    setTimeout(extractProducts, 1000);
  }
}

extractProducts();


// ============================================================
// PART 5: BUYBUDDY WIDGET
// ============================================================

const ASSET = (name) =>
  chrome.runtime.getURL("assets/" + name);


// Create the widget
async function createWidget() {

  // Prevent duplicate widgets
  if (document.getElementById("buybuddy-host")) {
    return;
  }


  // ----------------------------------------------------------
  // CREATE SHADOW DOM HOST
  // ----------------------------------------------------------

  const host = document.createElement("div");

  host.id = "buybuddy-host";

  host.style.cssText =
    "position:fixed;" +
    "bottom:0;" +
    "right:0;" +
    "z-index:2147483647;";


  const shadow = host.attachShadow({
    mode: "open"
  });


  // ----------------------------------------------------------
  // LOAD THE REAL widget.css
  // ----------------------------------------------------------

  let css = "";

  try {

    const cssUrl =
      chrome.runtime.getURL("widget.css");

    const response =
      await fetch(cssUrl);

    if (!response.ok) {
      throw new Error(
        "HTTP " + response.status
      );
    }

    css = await response.text();

    // Make :root styles work inside Shadow DOM
    css = css.replace(
      /:root/g,
      ":host"
    );

  } catch (error) {

    console.error(
      "BuyBuddy: could not load widget.css",
      error
    );
  }


  // ----------------------------------------------------------
  // ADD CSS TO SHADOW DOM
  // ----------------------------------------------------------

  const style =
    document.createElement("style");

  style.textContent =
    ":host {" +
    "all: initial;" +
    "font-family: 'Nunito', Arial, sans-serif;" +
    "}" +
    css +
    "\n.hidden {" +
    "display: none !important;" +
    "}" +
    "\n.message-content p {" +
    "white-space: pre-wrap;" +
    "}";

  shadow.appendChild(style);


  // ----------------------------------------------------------
  // CREATE WIDGET HTML
  // ----------------------------------------------------------

  const wrapper =
    document.createElement("div");

  wrapper.innerHTML = `

    <div class="buybuddy-widget">

      <!-- FLOATING MASCOT -->

      <button
        type="button"
        id="mascotButton"
        class="mascot-button"
        aria-label="Open BuyBuddy assistant"
      >

        <span class="mascot-glow"></span>

        <img
          id="mascotFace"
          class="mascot-face"
          src="${ASSET("mascot-happy.png")}"
          alt="BuyBuddy mascot"
        >

        <span class="notification-dot"></span>

      </button>


      <!-- CHAT WINDOW -->

      <section
        id="chatWindow"
        class="chat-window hidden"
        aria-label="BuyBuddy chat assistant"
      >

        <!-- HEADER -->

        <header class="chat-header">

          <div class="bot-profile">

            <div class="bot-avatar">

              <img
                id="mascotHeaderFace"
                src="${ASSET("mascot-happy.png")}"
                alt="BuyBuddy"
              >

            </div>

            <div>

              <h3>BuyBuddy</h3>

              <span class="online-status">
                <span></span>
                Online &amp; ready to help
              </span>

            </div>

          </div>


          <div class="header-actions">

            <button
              type="button"
              id="minimizeButton"
              aria-label="Minimize chat"
              title="Minimize"
            >
              −
            </button>

            <button
              type="button"
              id="closeButton"
              aria-label="Close chat"
              title="Close"
            >
              ×
            </button>

          </div>

        </header>


        <!-- MESSAGES -->

        <div
          id="chatMessages"
          class="chat-messages"
        >

          <div class="message bot-message">

            <div class="message-avatar">

              <img
                src="${ASSET("mascot-happy.png")}"
                alt="BuyBuddy"
              >

            </div>


            <div class="message-content">

              <p>
                Hi there! I'm
                <strong>BuyBuddy</strong>! ✨
              </p>

              <p>
                Your little shopping companion is here!
                What are we looking for today?
              </p>

              <span class="message-time">
                Just now
              </span>

            </div>

          </div>


          <!-- QUICK SUGGESTIONS -->

          <div class="suggestions">

            <p>QUICK SUGGESTIONS</p>

            <button
              type="button"
              class="suggestion-btn"
            >
              🔍 Find products
            </button>

            <button
              type="button"
              class="suggestion-btn"
            >
              ⭐ Compare products
            </button>

            <button
              type="button"
              class="suggestion-btn"
            >
              🏷️ Find best deals
            </button>

          </div>

        </div>


        <!-- INPUT -->

        <footer class="chat-input-area">

          <input
            type="text"
            id="userInput"
            placeholder="Ask me anything..."
            autocomplete="off"
            aria-label="Enter your message"
          >

          <button
            type="button"
            id="sendButton"
            aria-label="Send message"
          >
            ➤
          </button>

        </footer>


        <div class="chat-footer">
          Made with 💜 by BuyBuddy
        </div>

      </section>

    </div>
  `;


  // Add widget to Shadow DOM
  shadow.appendChild(wrapper);

  // Add host to page
  document.body.appendChild(host);


  // ==========================================================
  // FIND ELEMENTS
  // ==========================================================

  const $ = (id) =>
    shadow.getElementById(id);

  const mascotButton =
    $("mascotButton");

  const mascotFace =
    $("mascotFace");

  const mascotHeaderFace =
    $("mascotHeaderFace");

  const chatWindow =
    $("chatWindow");

  const chatMessages =
    $("chatMessages");

  const userInput =
    $("userInput");


  // ==========================================================
  // MASCOT EXPRESSIONS
  // ==========================================================

  const expressions = {

    happy: "mascot-happy.png",

    thinking: "mascot-thinking.png",

    excited: "mascot-excited.png",

    curious: "mascot-curious.png",

    confused: "mascot-confused.png",

    sleeping: "mascot-sleeping.png"

  };


  function updateMascot(state) {

    if (!expressions[state]) {
      return;
    }

    mascotFace.src =
      ASSET(expressions[state]);

    mascotHeaderFace.src =
      ASSET(expressions[state]);

  }


  // ==========================================================
  // ADD CHAT MESSAGE
  // ==========================================================

  function addMessage(text, sender) {

    const messageDiv =
      document.createElement("div");

    messageDiv.classList.add(
      "message"
    );


    // User message
    if (sender === "user") {

      messageDiv.classList.add(
        "user-message"
      );

    }

    // BuyBuddy message
    else {

      const avatar =
        document.createElement("div");

      avatar.className =
        "message-avatar";


      const img =
        document.createElement("img");

      img.src =
        ASSET("mascot-happy.png");

      img.alt =
        "BuyBuddy";


      avatar.appendChild(img);

      messageDiv.appendChild(avatar);
    }


    const content =
      document.createElement("div");

    content.className =
      "message-content";


    const p =
      document.createElement("p");

    p.textContent =
      text;


    content.appendChild(p);

    messageDiv.appendChild(content);

    chatMessages.appendChild(
      messageDiv
    );


    chatMessages.scrollTop =
      chatMessages.scrollHeight;


    return messageDiv;
  }


  // ==========================================================
  // SHOW PRODUCT INFORMATION
  // ==========================================================

  function showProductInfo() {

    const products =
      getProducts();


    // One product
    if (products.length === 1) {

      const p =
        products[0];

      addMessage(

        "I found this product:\n\n" +

        "📦 " +
        p.title +
        "\n" +

        "💰 " +
        (p.price ||
          "Price not found") +
        "\n" +

        "⭐ " +
        (p.rating ||
          "No rating"),

        "bot"
      );

    }


    // Multiple products
    else if (products.length > 1) {

      let text =
        "I can see " +
        products.length +
        " products on this page:\n";


      products
        .slice(0, 3)
        .forEach((p, i) => {

          const shortTitle =
            p.title.length > 50
              ? p.title.slice(0, 50) + "..."
              : p.title;


          text +=
            "\n" +
            (i + 1) +
            ". " +
            shortTitle +
            " - " +
            p.price;

        });


      if (products.length > 3) {

        text +=
          "\n...and " +
          (products.length - 3) +
          " more!";

      }


      addMessage(
        text,
        "bot"
      );
    }
  }


  // ==========================================================
  // OPEN / CLOSE / MINIMIZE
  // ==========================================================

  let firstOpen = true;


  mascotButton.addEventListener(
    "click",
    () => {

      chatWindow.classList.remove(
        "hidden"
      );

      mascotButton.style.display =
        "none";

      updateMascot("happy");

      userInput.focus();


      if (firstOpen) {

        firstOpen = false;

        showProductInfo();

      }

    }
  );


  // CLOSE
  $("closeButton").addEventListener(
    "click",
    () => {

      chatWindow.classList.add(
        "hidden"
      );

      mascotButton.style.display =
        "flex";

      updateMascot("happy");

    }
  );


  // MINIMIZE
  $("minimizeButton").addEventListener(
    "click",
    () => {

      chatWindow.classList.add(
        "hidden"
      );

      mascotButton.style.display =
        "flex";

      updateMascot("sleeping");

    }
  );


  // ==========================================================
  // SEND MESSAGE TO BACKEND
  // ==========================================================

  function sendMessage() {

    const text =
      userInput.value.trim();


    if (!text) {
      return;
    }


    // Add user message
    addMessage(
      text,
      "user"
    );


    userInput.value = "";


    // Thinking state
    updateMascot(
      "thinking"
    );


    const thinking =
      addMessage(
        "Thinking... 🦊",
        "bot"
      );


    // Send to Flask backend
    chrome.runtime.sendMessage(

      {
        type: "CHAT",
        message: text,
        products: getProducts()
      },

      (response) => {

        thinking.remove();


        if (
          chrome.runtime.lastError ||
          !response ||
          !response.ok
        ) {

          addMessage(
            "Oops! I couldn't reach the server. Is the backend running? 😢",
            "bot"
          );

          updateMascot(
            "confused"
          );

        }

        else {

          addMessage(
            response.reply,
            "bot"
          );

          updateMascot(
            response.mascot_state ||
            "happy"
          );

        }

      }
    );
  }


  // SEND BUTTON
  $("sendButton").addEventListener(
    "click",
    sendMessage
  );


  // ENTER KEY
  userInput.addEventListener(
    "keydown",
    (e) => {

      if (e.key === "Enter") {

        e.preventDefault();

        sendMessage();

      }

    }
  );


  // ==========================================================
  // QUICK SUGGESTIONS
  // ==========================================================

  chatMessages.addEventListener(
    "click",
    (e) => {

      const button =
        e.target.closest(
          ".suggestion-btn"
        );

      if (!button) {
        return;
      }


      userInput.value =
        button.textContent
          .replace(/^[^\w]+/, "")
          .trim();


      sendMessage();

    }
  );

}


// ============================================================
// START BUYBUDDY
// ============================================================

createWidget();