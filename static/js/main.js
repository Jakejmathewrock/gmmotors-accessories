// GM Motors Accessories - Core JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Bootstrap Toast initialization
    const toastElList = [].slice.call(document.querySelectorAll('.toast'));
    toastElList.map(function (toastEl) {
        return new bootstrap.Toast(toastEl, { delay: 4000 });
    });

    // Custom Toast function
    window.showToast = function(message, type = 'success') {
        const container = document.getElementById('toast-container-custom');
        if (!container) return;

        const toast = document.createElement('div');
        toast.className = `toast-custom ${type === 'danger' ? 'toast-danger' : ''} p-3 d-flex justify-content-between align-items-center animate__animated animate__fadeInRight`;
        
        let borderGlow = type === 'danger' ? 'var(--secondary)' : 'var(--primary)';
        toast.style.borderLeftColor = borderGlow;
        toast.style.boxShadow = `0 5px 15px rgba(0, 0, 0, 0.4), 0 0 10px ${type === 'danger' ? 'var(--secondary-glow)' : 'var(--primary-glow)'}`;

        toast.innerHTML = `
            <div class="d-flex align-items-center">
                <i class="fas ${type === 'danger' ? 'fa-exclamation-triangle text-danger' : 'fa-check-circle text-info'} me-2"></i>
                <span>${message}</span>
            </div>
            <button type="button" class="btn-close btn-close-white ms-2" onclick="this.parentElement.remove()"></button>
        `;

        container.appendChild(toast);

        // Auto remove
        setTimeout(() => {
            toast.classList.remove('animate__fadeInRight');
            toast.classList.add('animate__fadeOutRight');
            setTimeout(() => {
                toast.remove();
            }, 500);
        }, 4000);
    };

    // AJAX Add to Cart
    const addToCartBtns = document.querySelectorAll('.ajax-add-to-cart');
    addToCartBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const productId = this.dataset.productId;
            const quantity = this.dataset.qty || 1;
            const url = this.dataset.url;
            const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]')?.value;

            if (!url) return;

            fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-CSRFToken': csrfToken
                },
                body: `product_id=${productId}&quantity=${quantity}`
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    showToast(data.message, 'success');
                    // Update global count
                    const cartCountBadge = document.getElementById('cart-count-badge');
                    if (cartCountBadge) {
                        cartCountBadge.textContent = data.cart_count;
                        cartCountBadge.classList.remove('d-none');
                    }
                } else {
                    showToast(data.message || 'Error adding item to cart.', 'danger');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showToast('Something went wrong. Please try again.', 'danger');
            });
        });
    });

    // AJAX Toggle Wishlist
    const wishlistBtns = document.querySelectorAll('.ajax-toggle-wishlist');
    wishlistBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const productId = this.dataset.productId;
            const url = this.dataset.url;
            const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]')?.value;

            if (!url) return;

            fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-CSRFToken': csrfToken
                },
                body: `product_id=${productId}`
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    showToast(data.message, 'success');
                    // Toggle heart classes
                    const icon = this.querySelector('i');
                    if (icon) {
                        if (data.in_wishlist) {
                            icon.className = 'fas fa-heart text-danger';
                        } else {
                            icon.className = 'far fa-heart';
                        }
                    }
                } else {
                    showToast(data.message || 'Error updating wishlist.', 'danger');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showToast('Please login to use Wishlist.', 'danger');
            });
        });
    });
});
