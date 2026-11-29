const BACKEND_URL = "http://127.0.0.1:5000";


// ============================================================
// PART 1: SESSION MANAGEMENT
// ============================================================

async function saveSessionId(sessionId) {

  if (
    typeof sessionId !== "string" ||
    !sessionId.trim()
  ) {
    throw new Error("Invalid BuyBuddy session ID");
  }

  await chrome.storage.local.set({
    buybuddy_session_id: sessionId
  });

}


async function getSessionId() {

  const stored = await chrome.storage.local.get(
    "buybuddy_session_id"
  );

  if (
    typeof stored.buybuddy_session_id === "string" &&
    stored.buybuddy_session_id.trim()
  ) {

    return stored.buybuddy_session_id;

  }

  const response = await fetch(
    `${BACKEND_URL}/api/session`,
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json"
      },

      body: JSON.stringify({})
    }
  );

  if (!response.ok) {

    throw new Error(
      "Could not create BuyBuddy session"
    );

  }

  const data = await response.json();

  await saveSessionId(data.session_id);

  return data.session_id;

}


// ============================================================
// PART 2: SEND CHAT REQUEST
// ============================================================

async function sendChatMessage(request) {

  const sessionId = await getSessionId();

  const response = await fetch(
    `${BACKEND_URL}/api/chat`,
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json"
      },

      body: JSON.stringify({

        message: request.message,

        session_id: sessionId,

        products: Array.isArray(request.products)
          ? request.products
          : []

      })
    }
  );

  if (!response.ok) {

    throw new Error(
      `Backend returned status ${response.status}`
    );

  }

  const data = await response.json();


  // IMPORTANT:
  // Always synchronize the latest backend session ID.

  await saveSessionId(data.session_id);


  // Forward the complete backend response
  // to the frontend.

  return {

    ok: true,

    session_id: data.session_id,

    intent: data.intent,

    reply: data.reply,

    mascot_state: data.mascot_state || "happy",

    recommendations: data.recommendations || [],

    preferences: data.preferences || {},

    comparison: data.comparison || null,

    conversation_history:
      data.conversation_history || [],

    products_received:
      data.products_received ?? 0,

    products_analyzed:
      data.products_analyzed ?? 0,

    product_source:
      data.product_source || "website"

  };

}


// ============================================================
// PART 3: RESET CONVERSATION
// ============================================================

async function resetConversation() {

  const sessionId = await getSessionId();

  const response = await fetch(
    `${BACKEND_URL}/api/reset`,
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json"
      },

      body: JSON.stringify({

        session_id: sessionId

      })
    }
  );

  if (!response.ok) {

    throw new Error(
      "Could not reset BuyBuddy conversation"
    );

  }

  const data = await response.json();

  await saveSessionId(data.session_id);

  return {

    ok: true,

    session_id: data.session_id,

    message: data.message,

    preferences: data.preferences || {},

    conversation_history:
      data.conversation_history || [],

    mascot_state:
      data.mascot_state || "happy"

  };

}


// ============================================================
// PART 4: SERIALIZE SESSION REQUESTS
// ============================================================

// Prevent simultaneous requests from accidentally
// creating or overwriting different session IDs.

let sessionQueue = Promise.resolve();

function enqueueSessionTask(task) {

  const result = sessionQueue.then(task);

  sessionQueue = result.catch(() => {});

  return result;

}


// ============================================================
// PART 5: CHROME MESSAGE LISTENER
// ============================================================

chrome.runtime.onMessage.addListener(
  (request, sender, sendResponse) => {

    // --------------------------------------------------------
    // LOAD WIDGET CSS
    // --------------------------------------------------------

    if (request.type === "GET_CSS") {

      fetch(chrome.runtime.getURL("widget.css"))

        .then((response) => {

          if (!response.ok) {

            throw new Error(
              "Could not load widget CSS"
            );

          }

          return response.text();

        })

        .then((css) => {

          sendResponse({
            ok: true,
            css: css
          });

        })

        .catch((error) => {

          sendResponse({
            ok: false,
            error: error.message
          });

        });

      return true;

    }


    // --------------------------------------------------------
    // CHAT REQUEST
    // --------------------------------------------------------

    if (request.type === "CHAT") {

      enqueueSessionTask(
        () => sendChatMessage(request)
      )

        .then((result) => {

          sendResponse(result);

        })

        .catch((error) => {

          console.error(
            "BuyBuddy chat error:",
            error
          );

          sendResponse({

            ok: false,

            error: error.message

          });

        });

      return true;

    }


    // --------------------------------------------------------
    // RESET REQUEST
    // --------------------------------------------------------

    if (request.type === "RESET") {

      enqueueSessionTask(
        () => resetConversation()
      )

        .then((result) => {

          sendResponse(result);

        })

        .catch((error) => {

          console.error(
            "BuyBuddy reset error:",
            error
          );

          sendResponse({

            ok: false,

            error: error.message

          });

        });

      return true;

    }

  }
);