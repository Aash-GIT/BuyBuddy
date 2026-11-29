
/* =========================================
   BUYBUDDY WIDGET ENTRY POINT
   Used by Chrome Extension
========================================= */

(function () {

    window.BuyBuddy = window.BuyBuddy || {};


    // Mount BuyBuddy inside a supplied root

    window.BuyBuddy.mount = function (
        root,
        options = {}
    ) {

        if (!root) {

            console.error(
                "BuyBuddy: Mount root is missing."
            );

            return;

        }


        // Prevent duplicate mounting

        if (root.querySelector(".buybuddy-root")) {

            console.warn(
                "BuyBuddy is already mounted."
            );

            return;

        }


        // Create main container

        const container =
            document.createElement("div");

        container.className = "buybuddy-root";

        container.dataset.assetBaseUrl =
        options.assetBaseUrl || "assets/";
        
        // Render the UI

        container.innerHTML = `

            <div class="buybuddy-widget">

                <button
                    class="mascot-button"
                    id="mascotButton"
                    aria-label="Open BuyBuddy">

                    <img
                        id="mascotFace"
                        src="${options.assetBaseUrl || "assets/"}mascot-happy.png"
                        alt="BuyBuddy mascot">

                </button>


                <section
                    class="chat-window hidden"
                    id="chatWindow">

                    <header class="chat-header">

                        <div class="bot-profile">

                            <div class="bot-avatar">
                                <img
                                    src="${options.assetBaseUrl || "assets/"}mascot-happy.png"
                                    alt="BuyBuddy">
                            </div>

                            <div>
                                <h3>BuyBuddy</h3>

                                <span class="online-status">
                                    <span id="statusDot"></span>
                                    <span id="statusText">
                                        Connecting...
                                    </span>
                                </span>
                            </div>

                        </div>

                        <div class="header-actions">

                            <button id="newChatButton"
                                aria-label="New chat">+</button>

                            <button id="minimizeButton"
                                aria-label="Minimize">−</button>

                            <button id="closeButton"
                                aria-label="Close">×</button>

                        </div>

                    </header>


                    <div
                        class="chat-messages"
                        id="chatMessages">

                    </div>


                    <footer class="chat-input-area">

                        <input
                            id="userInput"
                            type="text"
                            placeholder="Ask me anything...">

                        <button
                            id="sendButton"
                            aria-label="Send">➤</button>

                    </footer>

                </section>

            </div>

        `;


        root.appendChild(container);


        // Initialize the frontend

        if (typeof initializeBuyBuddy === "function") {

            initializeBuyBuddy(
                container,
                options
            );

        } else {

            console.error(
                "BuyBuddy: initializeBuyBuddy is missing."
            );

        }


        // Return mounted container

        return {

            element: container,

            destroy() {

                container.remove();

            }

        };

    };


    console.log(
        "BuyBuddy mounting system loaded!"
    );

})();
