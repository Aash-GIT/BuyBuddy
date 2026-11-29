
document.addEventListener("DOMContentLoaded", () => {

    // =================================
    // 1. GET HTML ELEMENTS
    // =================================

    const mascotButton = document.getElementById("mascotButton");
    const chatWindow = document.getElementById("chatWindow");

    const closeButton = document.getElementById("closeButton");
    const minimizeButton = document.getElementById("minimizeButton");

    const sendButton = document.getElementById("sendButton");
    const userInput = document.getElementById("userInput");

    const chatMessages = document.getElementById("chatMessages");
    const mascotFace = document.getElementById("mascotFace");


    // =================================
    // 2. CHECK HTML ELEMENTS
    // =================================

    if (
        !mascotButton ||
        !chatWindow ||
        !closeButton ||
        !minimizeButton ||
        !sendButton ||
        !userInput ||
        !chatMessages ||
        !mascotFace
    ) {
        console.error("BuyBuddy: One or more HTML elements are missing.");
        return;
    }


    // =================================
    // 3. UPDATE MASCOT EMOTIONS
    // =================================

    function updateMascot(state) {

        const expressions = {

            happy: "assets/mascot-happy.png",

            thinking: "assets/mascot-thinking.png",

            excited: "assets/mascot-excited.png",

            curious: "assets/mascot-curious.png",

            confused: "assets/mascot-confused.png",

            sleeping: "assets/mascot-sleeping.png"

        };

        if (expressions[state]) {

            mascotFace.src = expressions[state];

            mascotFace.alt = "BuyBuddy " + state + " expression";

            mascotFace.onerror = () => {
                console.error(
                    "BuyBuddy mascot image not found:",
                    expressions[state]
                );
            };

        }

    }


    // Initial mascot expression
function updateMascot(state) {

    const expressions = {

        happy: "assets/mascot-happy.png",

        thinking: "assets/mascot-thinking.png",

        excited: "assets/mascot-excited.png",

        curious: "assets/mascot-curious.png",

        confused: "assets/mascot-confused.png",

        sleeping: "assets/mascot-sleeping.png"

    };

    if (expressions[state]) {

        // Floating mascot
        mascotFace.src = expressions[state];

        // Chat header mascot
        const headerMascot =
            document.getElementById("mascotHeaderFace");

        if (headerMascot) {
            headerMascot.src = expressions[state];
        }

    }

}

    // =================================
    // 4. OPEN CHATBOT
    // =================================

    mascotButton.addEventListener("click", () => {

        chatWindow.classList.remove("hidden");

        mascotButton.style.display = "none";

        updateMascot("happy");

        userInput.focus();

    });


    // =================================
    // 5. CLOSE CHATBOT
    // =================================

    closeButton.addEventListener("click", () => {

        chatWindow.classList.add("hidden");

        mascotButton.style.display = "flex";

        updateMascot("happy");

    });


    // =================================
    // 6. MINIMIZE CHATBOT
    // =================================

    minimizeButton.addEventListener("click", () => {

        chatWindow.classList.add("hidden");

        mascotButton.style.display = "flex";

        updateMascot("sleeping");

    });


    // =================================
    // 7. ADD CHAT MESSAGES
    // =================================

    function addMessage(message, sender) {

        const messageDiv = document.createElement("div");

        messageDiv.classList.add("message");


        // User or Bot message
        if (sender === "user") {

            messageDiv.classList.add("user-message");

        } else {

            const avatar = document.createElement("div");

            avatar.className = "message-avatar";

            const avatarImage = document.createElement("img");

            avatarImage.src = "assets/mascot-happy.png";
            avatarImage.alt = "BuyBuddy";

            avatar.appendChild(avatarImage);
            
            messageDiv.appendChild(avatar);

        }


        // Message content
        const content = document.createElement("div");

        content.className = "message-content";


        const paragraph = document.createElement("p");

        paragraph.textContent = message;

        content.appendChild(paragraph);


        messageDiv.appendChild(content);

        chatMessages.appendChild(messageDiv);


        // Automatically scroll to latest message
        chatMessages.scrollTop = chatMessages.scrollHeight;

    }


    // =================================
    // 8. SAMPLE BOT RESPONSES
    // =================================

    function botResponse(userMessage) {

        const message = userMessage.toLowerCase();

        let reply;

        let emotion = "curious";


        if (message.includes("headphone")) {

            reply = "Let's find some amazing headphones! What is your budget? 🎧";

            emotion = "excited";

        }

        else if (message.includes("laptop")) {

            reply = "Sure! Are you looking for a laptop for gaming, programming or everyday use? 💻";

            emotion = "curious";

        }

        else if (message.includes("compare")) {

            reply = "Absolutely! Select the products you want me to compare. ⭐";

            emotion = "excited";

        }

        else if (message.includes("deal")) {

            reply = "Let's hunt for the best shopping deals! 🏷️";

            emotion = "excited";

        }

        else if (message.includes("hello") || message.includes("hi")) {

            reply = "Hey there! Welcome to BuyBuddy. What would you like to shop for? 💜";

            emotion = "happy";

        }

        else if (message.includes("budget")) {

            reply = "Great! Tell me which product category you're interested in and I'll help you find options.";

            emotion = "curious";

        }

        else {

            reply = "I'd love to help! Tell me the product category, budget and features you're looking for. ✨";

            emotion = "confused";

        }


        // Display bot response after a short delay
        setTimeout(() => {

            addMessage(reply, "bot");

            updateMascot(emotion);

        }, 700);

    }


    // =================================
    // 9. SEND USER MESSAGE
    // =================================

    function sendMessage() {

        const message = userInput.value.trim();

        if (!message) return;


        // Display user message
        addMessage(message, "user");


        // Clear input
        userInput.value = "";


        // Show thinking expression
        updateMascot("thinking");


        // Generate bot response
        botResponse(message);

    }


    // =================================
    // 10. SEND BUTTON
    // =================================

    sendButton.addEventListener("click", sendMessage);


    // =================================
    // 11. ENTER KEY SUPPORT
    // =================================

    userInput.addEventListener("keydown", (event) => {

        if (event.key === "Enter") {

            event.preventDefault();

            sendMessage();

        }

    });


    // =================================
    // 12. QUICK SUGGESTION BUTTONS
    // =================================

    chatMessages.addEventListener("click", (event) => {

        const button = event.target.closest(".suggestion-btn");

        if (!button) return;


        userInput.value = button.textContent
            .replace(/^[^\w]+/, "")
            .trim();


        sendMessage();

    });


    // =================================
    // 13. INITIALIZATION MESSAGE
    // =================================

    console.log("BuyBuddy chatbot initialized successfully!");


});
