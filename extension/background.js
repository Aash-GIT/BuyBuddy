const BACKEND_URL = "http://127.0.0.1:5000";

async function getSessionId() {
  const stored = await chrome.storage.local.get("buybuddy_session_id");

  if (stored.buybuddy_session_id) {
    return stored.buybuddy_session_id;
  }

  const response = await fetch(`${BACKEND_URL}/api/session`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    }
  });

  if (!response.ok) {
    throw new Error("Could not create BuyBuddy session");
  }

  const data = await response.json();

  await chrome.storage.local.set({
    buybuddy_session_id: data.session_id
  });

  return data.session_id;
}

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {

  // Gives the widget its design file (Person 3's CSS)
  if (request.type === "GET_CSS") {
    fetch(chrome.runtime.getURL("widget.css"))
      .then((res) => res.text())
      .then((css) => sendResponse({ ok: true, css: css }))
      .catch((err) => sendResponse({ ok: false, error: err.message }));
    return true;
  }

  // Sends the chat message to the backend
  if (request.type === "CHAT") {
    async function sendChatMessage() {
      try {
        const sessionId = await getSessionId();

        const response = await fetch(`${BACKEND_URL}/api/chat`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            message: request.message,
            session_id: sessionId,
            products: request.product ? [request.product] : []
          })
        });

        if (!response.ok) {
          throw new Error(`Backend returned status ${response.status}`);
        }

        const data = await response.json();

        sendResponse({
          ok: true,
          reply: data.reply,
          mascot_state: data.mascot_state,
          recommendations: data.recommendations || [],
          preferences: data.preferences || {},
          session_id: data.session_id
        });

      } catch (error) {
        console.error("BuyBuddy error:", error);

        sendResponse({
          ok: false,
          error: error.message
        });
      }
    }

    sendChatMessage();
    return true;
  }
});