
// ======================================
// BUYBUDDY UI FUNCTIONS
// Shadow DOM Compatible
// ======================================

const initializedConnectionRoots = new WeakSet();

// 1. SHOW TYPING INDICATOR

function showTypingIndicator(root = document) {

    const chatMessages =
        root.querySelector("#chatMessages");

    if (!chatMessages) return;

    removeTypingIndicator(root);


    const baseUrl =
        root.dataset?.assetBaseUrl || "assets/";


    const typing =
        document.createElement("div");

    typing.id = "typingIndicator";

    typing.className =
        "message bot-message typing-message";


    typing.innerHTML = `

        <div class="message-avatar">

            <img
                src="${baseUrl}mascot-thinking.png"
                alt="BuyBuddy">

        </div>


        <div class="message-content typing-bubble">

            <span class="typing-dot"></span>

            <span class="typing-dot"></span>

            <span class="typing-dot"></span>

            <span>Thinking...</span>

        </div>

    `;


    chatMessages.appendChild(typing);

    chatMessages.scrollTop =
        chatMessages.scrollHeight;

}


// 2. REMOVE TYPING INDICATOR

function removeTypingIndicator(root = document) {

    const typing =
        root.querySelector("#typingIndicator");

    if (typing) {

        typing.remove();

    }

}


// 3. DISPLAY ERROR MESSAGES

function showError(message, root = document) {

    const chatMessages =
        root.querySelector("#chatMessages");

    if (!chatMessages) return;


    const error =
        document.createElement("div");

    error.className = "error-message";

    error.textContent = "⚠️ " + message;


    chatMessages.appendChild(error);

    chatMessages.scrollTop =
        chatMessages.scrollHeight;

}


// 4. UPDATE CONNECTION STATUS

function updateConnectionStatus(isOnline, root = document) {

    const statusText =
        root.querySelector("#statusText");

    const statusDot =
        root.querySelector("#statusDot");

    if (!statusText || !statusDot) return;


    if (isOnline) {

        statusText.textContent = "Online";

        statusDot.className = "status-online";

    } else {

        statusText.textContent = "Offline";

        statusDot.className = "status-offline";

    }

}


// 5. INITIALIZE CONNECTION STATUS

function initializeConnectionStatus(root = document) {

    // Set initial status

    updateConnectionStatus(navigator.onLine, root);


    // Prevent duplicate event listeners

    if (initializedConnectionRoots.has(root)) {

        return;

    }

    initializedConnectionRoots.add(root);


    // Browser comes online

    window.addEventListener("online", () => {

        updateConnectionStatus(true, root);

    });


    // Browser goes offline

    window.addEventListener("offline", () => {

        updateConnectionStatus(false, root);

    });

}


// 6. EXPOSE FUNCTIONS

window.showTypingIndicator = showTypingIndicator;

window.removeTypingIndicator = removeTypingIndicator;

window.showError = showError;

window.updateConnectionStatus = updateConnectionStatus;

window.initializeConnectionStatus =
    initializeConnectionStatus;
