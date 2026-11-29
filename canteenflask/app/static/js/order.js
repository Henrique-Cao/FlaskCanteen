async function refreshMenuControls() {
    const response = await fetch('/api/cart/get_cart');

    if (!response.ok) {
        throw new Error(`Could not load cart: ${response.status}`);
    }

    const cart = await response.json();
    const quantities = new Map(
        cart.items.map(item => [String(item.id), item.quantity])
    );

    document.querySelectorAll('.menu-item-controls').forEach(control => {
        const quantity = quantities.get(control.dataset.itemId) ?? 0;

        control.querySelector('.menu-add-btn')
            .classList.toggle('d-none', quantity > 0);

        control.querySelector('.menu-stepper')
            .classList.toggle('d-none', quantity === 0);

        control.querySelector('.menu-quantity').textContent = quantity;
    });
}

document.body.addEventListener('cartUpdated', () => {
    refreshMenuControls().catch(error => {
        console.error('Failed to refresh menu quantities:', error);
        // Show a visible error message in the menu.
    });
});


