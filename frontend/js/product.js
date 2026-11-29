
// ======================================
// BUYBUDDY PRODUCT RECOMMENDATIONS
// Shadow DOM Compatible
// ======================================


// 1. SAMPLE PRODUCT DATA

window.mockProducts = [

    {
        id: 1,

        name: "Wireless Headphones A",

        price: 2499,

        rating: 4.3,

        battery: "40 hours",

        noiseCancellation: true,

        features: [
            "Active Noise Cancellation",
            "Bluetooth Connectivity",
            "40-hour battery"
        ],

        image: "assets/headphones-a.png",

        source: "Amazon",

        link: "https://www.amazon.in/"

    },

    {
        id: 2,

        name: "Wireless Headphones B",

        price: 2799,

        rating: 4.5,

        battery: "35 hours",

        noiseCancellation: true,

        features: [
            "Active Noise Cancellation",
            "Fast Charging",
            "35-hour battery"
        ],

        image: "assets/headphones-b.png",

        source: "Flipkart",

        link: "https://www.flipkart.com/"

    },

    {
        id: 3,

        name: "Wireless Headphones C",

        price: 1999,

        rating: 4.1,

        battery: "30 hours",

        noiseCancellation: false,

        features: [
            "Bluetooth Connectivity",
            "Lightweight Design",
            "30-hour battery"
        ],

        image: "assets/headphones-c.png",

        source: "Amazon",

        link: "https://www.amazon.in/"

    }

];


// 2. PRODUCT ASSET PATH

function getProductAssetPath(path, root) {

    if (!path) return "";

    // Keep external image URLs unchanged

    if (/^(https?:|data:|chrome-extension:)/i.test(path)) {

        return path;

    }

    const baseUrl =
        root.dataset?.assetBaseUrl || "assets/";

    const filename =
        path.replace(/^assets\//, "");

    return baseUrl + filename;

}


// 3. DISPLAY PRODUCT CARDS

function renderProductCards(products, root = document) {

    const chatMessages =
        root.querySelector("#chatMessages");

    if (!chatMessages) {

        console.error(
            "BuyBuddy: Chat message container not found."
        );

        return;

    }

    if (!Array.isArray(products) || products.length === 0) {

        return;

    }


    const doc = root.ownerDocument || document;


    // Main wrapper

    const wrapper =
        doc.createElement("div");

    wrapper.className = "product-results";


    // Heading

    const heading =
        doc.createElement("h3");

    heading.textContent =
        "✨ Recommended Products";

    wrapper.appendChild(heading);


    // Generate individual product cards

    products.forEach(product => {

        const card =
            doc.createElement("div");

        card.className = "product-card";


        // Product image

        const image =
            doc.createElement("img");

        image.className = "product-image";

        image.src =
            getProductAssetPath(product.image, root);

        image.alt =
            product.name || "Recommended product";


        // Fallback image

        image.onerror = () => {

            image.onerror = null;

            image.src =
                getProductAssetPath("assets/logo.png", root);

        };


        // Product details

        const details =
            doc.createElement("div");

        details.className = "product-details";


        // Product name

        const name =
            doc.createElement("h4");

        name.textContent =
            product.name || "Unnamed Product";


        // Product price

        const price =
            doc.createElement("h3");

        const numericPrice = Number(product.price);

        price.textContent =
            Number.isFinite(numericPrice)
                ? "₹" + numericPrice.toLocaleString("en-IN")
                : "Price unavailable";


        // Product rating

        const rating =
            doc.createElement("p");

        rating.textContent =
            product.rating != null
                ? "⭐ " + product.rating + "/5"
                : "Rating unavailable";


        // Product source

        const source =
            doc.createElement("p");

        source.className = "product-source";

        source.textContent =
            "Available on: " + (product.source || "Unknown retailer");


        // Product features

        const features =
            doc.createElement("ul");

        features.className = "product-features";

        (Array.isArray(product.features) ? product.features : [])
            .forEach(feature => {

                const li =
                    doc.createElement("li");

                li.textContent = feature;

                features.appendChild(li);

            });


        // Product actions

        const actions =
            doc.createElement("div");

        actions.className = "product-actions";


        // View Product button

        const viewButton =
            doc.createElement("a");

        viewButton.textContent = "View Product";

        viewButton.href =
            product.link || "#";

        viewButton.target = "_blank";

        viewButton.rel =
            "noopener noreferrer";


        // Compare button

        const compareButton =
            doc.createElement("button");

        compareButton.textContent = "Compare";

        compareButton.type = "button";


        compareButton.addEventListener("click", () => {

            if (
                typeof window.addProductToComparison === "function"
            ) {

                window.addProductToComparison(
                    product.id,
                    root
                );

            } else {

                console.warn(
                    "BuyBuddy: Comparison component is not available."
                );

            }

        });


        // Assemble actions

        actions.appendChild(viewButton);

        actions.appendChild(compareButton);


        // Assemble product details

        details.appendChild(name);

        details.appendChild(price);

        details.appendChild(rating);

        details.appendChild(source);

        details.appendChild(features);

        details.appendChild(actions);


        // Assemble card

        card.appendChild(image);

        card.appendChild(details);

        wrapper.appendChild(card);

    });


    // Add cards to chat

    chatMessages.appendChild(wrapper);

    chatMessages.scrollTop =
        chatMessages.scrollHeight;

}


// 4. EXPOSE PRODUCT FUNCTIONS

window.renderProductCards = renderProductCards;
