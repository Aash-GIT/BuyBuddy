
// ======================================
// BUYBUDDY PRODUCT COMPARISON
// ======================================

let selectedProducts = [];

// ======================================
// 1. ADD A PRODUCT TO COMPARISON
// ======================================

function addProductToComparison(productId, root = document) {

    const products = window.mockProducts || [];

    const product = products.find(
        p => p.id === productId
    );

    if (!product) {
        if (window.showError) {
            window.showError("Product not found.", root);
        }
        return;
    }

    // Prevent duplicate products
    if (selectedProducts.some(p => p.id === productId)) {

        if (window.showError) {
            window.showError("This product is already selected.", root);
        }

        return;
    }

    // Maximum 3 products
    if (selectedProducts.length >= 3) {

        if (window.showError) {
            window.showError("You can compare a maximum of 3 products.", root);
        }

        return;
    }

    selectedProducts.push(product);

    showComparison(root);
}


// ======================================
// 2. REMOVE A PRODUCT
// ======================================

function removeProductFromComparison(productId, root = document) {

    selectedProducts = selectedProducts.filter(
        p => p.id !== productId
    );

    showComparison(root);
}


// ======================================
// 3. DISPLAY PRODUCT COMPARISON
// ======================================

function showComparison(root = document) {

    const chatMessages = root.querySelector("#chatMessages");

    if (!chatMessages) return;

    // Remove previous comparison panel
    const oldComparison = root.querySelector("#comparisonPanel");

    if (oldComparison) {
        oldComparison.remove();
    }

    // Nothing to compare
    if (selectedProducts.length === 0) return;

    // Create comparison panel
    const panel = document.createElement("div");

    panel.id = "comparisonPanel";
    panel.className = "comparison-panel";

    // Heading
    const heading = document.createElement("h3");

    heading.textContent = "⭐ Product Comparison";

    panel.appendChild(heading);


    // ======================================
    // DISPLAY SELECTED PRODUCTS
    // ======================================

    selectedProducts.forEach(product => {

        const item = document.createElement("div");

        item.className = "comparison-item";

        // Product name
        const name = document.createElement("h4");

        name.textContent = product.name;


        // Price
        const price = document.createElement("p");

        price.textContent =
            "Price: ₹" + Number(product.price).toLocaleString("en-IN");


        // Battery
        const battery = document.createElement("p");

        battery.textContent =
            "Battery: " + (product.battery || "Not specified");


        // Rating
        const rating = document.createElement("p");

        rating.textContent =
            "Rating: " + (product.rating ?? "Not available") + "/5";


        // Noise cancellation
        const anc = document.createElement("p");

        anc.textContent =
            "Noise Cancellation: " +
            (product.noiseCancellation ? "Yes" : "No");


        // Features
        const features = document.createElement("p");

        features.textContent =
            "Features: " +
            (Array.isArray(product.features)
                ? product.features.join(", ")
                : "Not specified");


        // Remove button
        const removeButton = document.createElement("button");

        removeButton.textContent = "Remove";

        removeButton.className = "remove-comparison-button";

        removeButton.addEventListener("click", () => {

            removeProductFromComparison(product.id, root);

        });


        // Add elements
        item.appendChild(name);
        item.appendChild(price);
        item.appendChild(battery);
        item.appendChild(rating);
        item.appendChild(anc);
        item.appendChild(features);
        item.appendChild(removeButton);

        panel.appendChild(item);

    });


    // ======================================
    // 4. BUYBUDDY RECOMMENDATION
    // ======================================

    if (selectedProducts.length >= 2) {

        const bestProduct = [...selectedProducts].sort(
            (a, b) => {

                const scoreA =
                    (Number(a.rating) || 0) * 10 +
                    (a.noiseCancellation ? 5 : 0) -
                    (Number(a.price) || 0) / 1000;

                const scoreB =
                    (Number(b.rating) || 0) * 10 +
                    (b.noiseCancellation ? 5 : 0) -
                    (Number(b.price) || 0) / 1000;

                return scoreB - scoreA;

            }
        )[0];


        const recommendation = document.createElement("p");

        recommendation.className = "best-product";

        recommendation.textContent =
            "✨ BuyBuddy's suggested choice: " +
            bestProduct.name;

        panel.appendChild(recommendation);

    }


    // ======================================
    // 5. CLEAR COMPARISON
    // ======================================

    const clearButton = document.createElement("button");

    clearButton.textContent = "Clear Comparison";

    clearButton.className = "clear-comparison-button";

    clearButton.addEventListener("click", () => {

        selectedProducts = [];

        showComparison(root);

    });

    panel.appendChild(clearButton);


    // Add panel to chat
    chatMessages.appendChild(panel);

    chatMessages.scrollTop = chatMessages.scrollHeight;

}


// ======================================
// 6. RESET COMPARISON
// ======================================

function resetComparison(root = document) {

    selectedProducts = [];

    const panel = root.querySelector("#comparisonPanel");

    if (panel) {
        panel.remove();
    }

}


// ======================================
// 7. EXPOSE FUNCTIONS FOR OTHER FILES
// ======================================

window.addProductToComparison = addProductToComparison;

window.removeProductFromComparison = removeProductFromComparison;

window.showComparison = showComparison;

window.resetComparison = resetComparison;
