
// ======================================
// BUYBUDDY MASCOT SYSTEM
// Shadow DOM Compatible
// ======================================


// 1. MASCOT EXPRESSIONS

const mascotExpressions = {

    happy: "mascot-happy.png",
    thinking: "mascot-thinking.png",
    excited: "mascot-excited.png",
    curious: "mascot-curious.png",
    confused: "mascot-confused.png",
    sleeping: "mascot-sleeping.png"

};


// 2. GET ASSET PATH

function getMascotAssetPath(state, root) {

    const filename = mascotExpressions[state];

    if (!filename) return null;

    const baseUrl =
        root?.dataset?.assetBaseUrl || "assets/";

    return baseUrl + filename;

}


// 3. CHANGE MASCOT EXPRESSION

function updateMascot(state, root = document) {

    const mascot =
        root.querySelector("#mascotFace");

    const headerMascot =
        root.querySelector("#headerMascot") ||
        root.querySelector(".bot-avatar img");

    if (!mascot) return;

    const image = getMascotAssetPath(state, root);

    if (!image) return;


    // Change floating mascot

    mascot.src = image;

    mascot.dataset.emotion = state;
    
    mascot.classList.add("mascot-floating");

    // Change header mascot

    if (headerMascot) {

        headerMascot.src = image;

    }

}


// 4. INITIALIZE MASCOT

function initializeMascot(root = document) {

    updateMascot("happy", root);

    const mascot =
        root.querySelector("#mascotFace");

    if (mascot) {

        mascot.classList.add("mascot-floating");

    }

}


// 5. RESET MASCOT

function resetMascot(root = document) {

    updateMascot("happy", root);

}


// 6. EXPOSE FUNCTIONS FOR OTHER FILES

window.updateMascot = updateMascot;

window.initializeMascot = initializeMascot;

window.resetMascot = resetMascot;
