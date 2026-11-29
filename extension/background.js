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

  // Is the backend running? (shows Online / Offline in the chat header)
  if (request.type === "CHECK") {
    fetch(`${BACKEND_URL}/`)
      .then((res) => sendResponse({ online: res.ok }))
      .catch(() => sendResponse({ online: false }));
    return true;
  }

  // New chat: forget the old conversation memory
  if (request.type === "NEW_CHAT") {
    chrome.storage.local
      .remove("buybuddy_session_id")
      .then(() => sendResponse({ ok: true }))
      .catch(() => sendResponse({ ok: false }));
    return true;
  }

  // Send the chat message to the backend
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
            products: request.products || []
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