
/* =========================================
   BUYBUDDY API SERVICE
   Frontend ↔ Flask Backend
========================================= */

const BuyBuddyAPI = (() => {

    const BASE_URL = "http://127.0.0.1:5000";

    // 1. Common API request function
    async function request(endpoint, options = {}) {

        const response = await fetch(
            `${BASE_URL}${endpoint}`,
            {
                ...options,
                headers: {
                    "Content-Type": "application/json",
                    ...options.headers
                }
            }
        );

        const data = await response.json().catch(() => ({}));

        if (!response.ok) {
            throw new Error(
                data.error || `Server error: ${response.status}`
            );
        }

        return data;
    }

    // 2. Check Flask backend connection
    async function checkBackend() {

        try {
            const data = await request("/");

            return {
                online: true,
                message: data.message
            };

        } catch (error) {

            return {
                online: false,
                message: error.message
            };

        }
    }

    // 3. Send message to Flask chatbot
    async function sendMessage(message, products = []) {

        if (!message || !message.trim()) {
            throw new Error("Please enter a message.");
        }

        const data = await request("/api/chat", {

            method: "POST",

            body: JSON.stringify({
                message: message,
                products: products
            })

        });

        return data;
    }

    // 4. Expose API functions
    return {
        checkBackend,
        sendMessage
    };

})();

window.BuyBuddyAPI = BuyBuddyAPI;
