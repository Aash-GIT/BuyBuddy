
// ======================================
// BUYBUDDY MAIN CHATBOT
// ======================================

function initializeBuyBuddy(root, options = {}) {

    // ======================================
    // 1. GET HTML ELEMENTS
    // ======================================

    const mascotButton = root.querySelector("#mascotButton");
    const mascotFace = root.querySelector("#mascotFace");
    const chatWindow = root.querySelector("#chatWindow");

    const closeButton = root.querySelector("#closeButton");
    const minimizeButton = root.querySelector("#minimizeButton");
    const newChatButton = root.querySelector("#newChatButton");

    const sendButton = root.querySelector("#sendButton");
    const userInput = root.querySelector("#userInput");
    const chatMessages = root.querySelector("#chatMessages");

    const doc = root.ownerDocument || document;


    // ======================================
    // 2. CHECK REQUIRED HTML ELEMENTS
    // ======================================

    if (
        !mascotButton ||
        !mascotFace ||
        !chatWindow ||
        !closeButton ||
        !minimizeButton ||
        !sendButton ||
        !userInput ||
        !chatMessages
    ) {

        console.error(
            "BuyBuddy: Required HTML elements are missing."
        );

        return;

    }


    // ======================================
    // 3. HELPER FUNCTIONS
    // ======================================

    function changeMascot(state) {

        if (typeof window.updateMascot === "function") {

            window.updateMascot(state, root);

        } else {

            const expressions = {
                happy: "mascot-happy.png",
                thinking: "mascot-thinking.png",
                excited: "mascot-excited.png",
                curious: "mascot-curious.png",
                confused: "mascot-confused.png",
                sleeping: "mascot-sleeping.png"
            };

            if (expressions[state]) {

                mascotFace.src =
                    `${options.assetBaseUrl || "assets/"}${expressions[state]}`;

            }

        }

    }


    function showErrorMessage(message) {

        if (typeof window.showError === "function") {

            window.showError(message, root);

        } else {

            addMessage("⚠️ " + message, "bot");

        }

    }


    // ======================================
    // 4. INITIALIZE CONNECTION STATUS
    // ======================================

    if (typeof window.initializeConnectionStatus === "function") {

        window.initializeConnectionStatus(root);

    }


    // ======================================
    // 5. OPEN CHATBOT
    // ======================================

    mascotButton.addEventListener("click", () => {

        chatWindow.classList.remove("hidden");

        mascotButton.style.display = "none";

        changeMascot("happy");

        userInput.focus();

    });


    // ======================================
    // 6. CLOSE CHATBOT
    // ======================================

    closeButton.addEventListener("click", () => {

        chatWindow.classList.add("hidden");

        mascotButton.style.display = "flex";

        changeMascot("happy");

    });


    // ======================================
    // 7. MINIMIZE CHATBOT
    // ======================================

    minimizeButton.addEventListener("click", () => {

        chatWindow.classList.add("hidden");

        mascotButton.style.display = "flex";

        changeMascot("sleeping");

    });


    // ======================================
    // 8. ADD MESSAGES TO CHAT
    // ======================================

    function addMessage(message, sender) {

        const messageDiv = doc.createElement("div");

        messageDiv.classList.add("message");


        if (sender === "user") {

            messageDiv.classList.add("user-message");

        } else {

            messageDiv.classList.add("bot-message");

            const avatar = doc.createElement("div");

            avatar.className = "message-avatar";

            const image = doc.createElement("img");

            image.src =
                `${options.assetBaseUrl || "assets/"}mascot-happy.png`;

            image.alt = "BuyBuddy";

            avatar.appendChild(image);

            messageDiv.appendChild(avatar);

        }


        const content = doc.createElement("div");

        content.className = "message-content";

        const paragraph = doc.createElement("p");

        paragraph.textContent = message;

        content.appendChild(paragraph);

        messageDiv.appendChild(content);

        chatMessages.appendChild(messageDiv);

        chatMessages.scrollTop = chatMessages.scrollHeight;

    }


    // ======================================
    // 9. MOCK BOT RESPONSE
    // ======================================

    
// ======================================
// 9. REAL AI BACKEND RESPONSE
// ======================================

async function botResponse(userMessage) {

    // Show thinking expression
    changeMascot("thinking");

    // Show typing indicator
    if (typeof window.showTypingIndicator === "function") {
        window.showTypingIndicator(root);
    }

    try {

        // Call Flask backend
        const response = await window.BuyBuddyAPI.sendMessage(
            userMessage
        );

        // Remove typing indicator
        if (typeof window.removeTypingIndicator === "function") {
            window.removeTypingIndicator(root);
        }

        // Display AI-generated response
        addMessage(
            response.reply || "I couldn't generate a response.",
            "bot"
        );

        // Update mascot expression
        changeMascot(response.mascot_state || "happy");

        // Display actual backend recommendations
        if (
            Array.isArray(response.recommendations) &&
            response.recommendations.length > 0
        ) {

            if (typeof window.renderProductCards === "function") {

                window.renderProductCards(
                    response.recommendations,
                    root
                );

            }

        }

    } catch (error) {

        // Remove typing indicator
        if (typeof window.removeTypingIndicator === "function") {
            window.removeTypingIndicator(root);
        }

        changeMascot("confused");

        console.error("BuyBuddy API Error:", error);

        showErrorMessage(
            "I'm having trouble connecting to my AI brain. Please check whether the backend is running."
        );

    }

}


    
// ======================================
// 10. SEND MESSAGE
// ======================================

async function sendMessage() {

    const message = userInput.value.trim();

    if (!message) return;

    if (!navigator.onLine) {

        showErrorMessage(
            "You appear to be offline. Please check your internet connection."
        );

        return;
    }

    // Display user message
    addMessage(message, "user");

    userInput.value = "";

    // Prevent multiple simultaneous messages
    sendButton.disabled = true;

    try {

        await botResponse(message);

    } finally {

        sendButton.disabled = false;
        userInput.focus();

    }

}


    // ======================================
    // 11. SEND BUTTON
    // ======================================

    sendButton.addEventListener("click", sendMessage);


    // ======================================
    // 12. ENTER KEY
    // ======================================

    userInput.addEventListener("keydown", (event) => {

        if (event.key === "Enter") {

            event.preventDefault();

            sendMessage();

        }

    });


    // ======================================
    // 13. QUICK SUGGESTIONS
    // ======================================

    chatMessages.addEventListener("click", (event) => {

        const target = event.target;

        const button = target.closest
            ? target.closest(".suggestion-btn")
            : null;

        if (!button || !chatMessages.contains(button)) return;

        const suggestion = button.textContent.trim();

        userInput.value = suggestion;

        sendMessage();

    });


    // ======================================
    // 14. NEW CHAT
    // ======================================

    if (newChatButton) {

        newChatButton.addEventListener("click", () => {

            // Clear previous messages

            chatMessages.innerHTML = "";


            // Reset product comparison

            if (typeof window.resetComparison === "function") {

                window.resetComparison(root);

            }


            // Reset mascot expression

            changeMascot("happy");


            // Add welcome message

            addMessage(
                "Hi there! I'm BuyBuddy! ✨ What are we shopping for today?",
                "bot"
            );


            // Restore quick suggestions

            const suggestions = doc.createElement("div");

            suggestions.className = "suggestions";

            suggestions.innerHTML = `
                <p>QUICK SUGGESTIONS</p>

                <button class="suggestion-btn">
                    🔍 Find products
                </button>

                <button class="suggestion-btn">
                    ⭐ Compare products
                </button>

                <button class="suggestion-btn">
                    🏷️ Find best deals
                </button>
            `;

            chatMessages.appendChild(suggestions);


            // Clear input

            userInput.value = "";

            userInput.focus();

            chatMessages.scrollTop = chatMessages.scrollHeight;

        });

    }


    // ======================================
    // 15. INITIAL STATE
    // ======================================

    changeMascot("happy");

    console.log(
        "BuyBuddy frontend initialized successfully!"
    );


    // Return useful methods for future integration

    return {
        sendMessage,
        addMessage,
        reset: () => {
            chatMessages.innerHTML = "";
            userInput.value = "";
            changeMascot("happy");
        }
    };

}


// ======================================
// 16. EXPOSE INITIALIZER FOR EXTENSION
// ======================================

window.initializeBuyBuddy = initializeBuyBuddy;


// ======================================
// 17. STANDALONE WEBSITE INITIALIZATION
// ======================================

document.addEventListener("DOMContentLoaded", () => {

    // Initialize only when the standalone HTML
    // contains the BuyBuddy elements in the main document.

    if (document.getElementById("mascotButton")) {

        initializeBuyBuddy(document);

    }

});
