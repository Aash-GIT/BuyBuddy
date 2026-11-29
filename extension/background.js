const BACKEND_URL = "http://localhost:5000/chat";

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.type === "CHAT") {
    fetch(BACKEND_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: request.message,
        product: request.product
      })
    })
      .then((res) => res.json())
      .then((data) => sendResponse({ ok: true, reply: data.reply }))
      .catch((err) => sendResponse({ ok: false, error: err.message }));

    return true; // keeps the connection open for the reply
  }
});