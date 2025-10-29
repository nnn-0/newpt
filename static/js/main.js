document.addEventListener('DOMContentLoaded', function() {
    AOS.init({
        duration: 800,
        easing: 'ease-out',
        once: true,
        offset: 100
    });
    
    gsap.registerPlugin(ScrollTrigger);
    
    const header = document.getElementById('mainHeader');
    window.addEventListener('scroll', function() {
        if (window.scrollY > 50) {
            header.classList.add('scrolled');
        } else {
            header.classList.remove('scrolled');
        }
    });
    
    const hamburger = document.getElementById('hamburgerMenu');
    const mobileMenu = document.getElementById('mobileMenu');
    const closeMobile = document.getElementById('closeMobileMenu');
    
    if (hamburger) {
        hamburger.addEventListener('click', function() {
            this.classList.toggle('active');
            mobileMenu.classList.toggle('active');
        });
    }
    
    if (closeMobile) {
        closeMobile.addEventListener('click', function() {
            hamburger.classList.remove('active');
            mobileMenu.classList.remove('active');
        });
    }
    
    const searchToggle = document.getElementById('searchToggle');
    const searchOverlay = document.getElementById('searchOverlay');
    const closeSearch = document.getElementById('closeSearch');
    const searchInput = document.getElementById('searchInput');
    
    if (searchToggle) {
        searchToggle.addEventListener('click', function() {
            searchOverlay.classList.add('active');
            setTimeout(() => searchInput.focus(), 300);
        });
    }
    
    if (closeSearch) {
        closeSearch.addEventListener('click', function() {
            searchOverlay.classList.remove('active');
        });
    }
    
    if (searchInput) {
        let searchTimeout;
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            const query = this.value.trim();
            
            if (query.length < 2) {
                document.getElementById('searchResults').innerHTML = '';
                return;
            }
            
            searchTimeout = setTimeout(() => {
                fetch(`/api/search?q=${encodeURIComponent(query)}`)
                    .then(res => res.json())
                    .then(data => {
                        const resultsDiv = document.getElementById('searchResults');
                        
                        if (data.length === 0) {
                            resultsDiv.innerHTML = '<p class="text-muted text-center py-3">No products found</p>';
                            return;
                        }
                        
                        let html = '<div class="list-group">';
                        data.forEach(product => {
                            html += `
                                <a href="/product/${product.slug}" class="list-group-item list-group-item-action">
                                    <div class="d-flex align-items-center">
                                        <img src="${product.image}" alt="${product.name}" style="width: 50px; height: 50px; object-fit: cover; margin-right: 1rem;">
                                        <div class="flex-grow-1">
                                            <h6 class="mb-0">${product.name}</h6>
                                            <small class="text-muted">₹${product.price}</small>
                                        </div>
                                    </div>
                                </a>
                            `;
                        });
                        html += '</div>';
                        resultsDiv.innerHTML = html;
                    });
            }, 300);
        });
    }
    
    const cartToggle = document.getElementById('cartToggle');
    const cartDrawer = document.getElementById('cartDrawer');
    const closeCart = document.getElementById('closeCart');
    const cartBackdrop = document.getElementById('cartBackdrop');
    
    function openCart() {
        cartDrawer.classList.add('active');
        cartBackdrop.classList.add('active');
        loadCartDrawer();
    }
    
    function closeCartDrawer() {
        cartDrawer.classList.remove('active');
        cartBackdrop.classList.remove('active');
    }
    
    if (cartToggle) {
        cartToggle.addEventListener('click', openCart);
    }
    
    if (closeCart) {
        closeCart.addEventListener('click', closeCartDrawer);
    }
    
    if (cartBackdrop) {
        cartBackdrop.addEventListener('click', closeCartDrawer);
    }
    
    function loadCartDrawer() {
        const cartBody = document.getElementById('cartDrawerBody');
        cartBody.innerHTML = '<div class="loading text-center py-4">Loading...</div>';
        
        setTimeout(() => {
            cartBody.innerHTML = '<p class="text-center text-muted py-4">Cart loading from session...</p>';
        }, 500);
    }
    
    function updateCartCount(count) {
        const cartCount = document.getElementById('cartCount');
        const drawerCartCount = document.getElementById('drawerCartCount');
        
        if (cartCount) {
            if (count > 0) {
                cartCount.textContent = count;
                cartCount.style.display = 'block';
            } else {
                cartCount.style.display = 'none';
            }
        }
        
        if (drawerCartCount) {
            drawerCartCount.textContent = count;
        }
    }
    
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('wishlist-btn') || e.target.closest('.wishlist-btn')) {
            e.preventDefault();
            const btn = e.target.classList.contains('wishlist-btn') ? e.target : e.target.closest('.wishlist-btn');
            const productId = btn.dataset.productId;
            
            fetch('/api/wishlist/add', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ product_id: productId })
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    btn.classList.add('active');
                    btn.innerHTML = '<i class="fa-solid fa-heart"></i>';
                    
                    const wishlistCount = document.querySelector('.header-icon .fa-heart').parentElement.querySelector('.icon-badge');
                    if (wishlistCount) {
                        wishlistCount.textContent = data.wishlist_count;
                    }
                }
            })
            .catch(err => console.error('Error:', err));
        }
    });
    
    const newsletterForm = document.getElementById('newsletterForm');
    if (newsletterForm) {
        newsletterForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const email = document.getElementById('newsletterEmail').value;
            
            fetch('/api/newsletter/subscribe', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ email: email })
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    alert('Thank you for subscribing!');
                    newsletterForm.reset();
                }
            })
            .catch(err => console.error('Error:', err));
        });
    }
    
    const parallaxElements = document.querySelectorAll('.parallax-bg');
    window.addEventListener('scroll', function() {
        parallaxElements.forEach(el => {
            const scrolled = window.pageYOffset;
            const rate = scrolled * 0.5;
            el.style.transform = `translateY(${rate}px)`;
        });
    });
    
    gsap.utils.toArray('.featured-card').forEach((card, index) => {
        gsap.from(card, {
            scrollTrigger: {
                trigger: card,
                start: 'top 80%',
                end: 'top 20%',
                scrub: 1,
            },
            y: 100,
            opacity: 0,
            duration: 1
        });
    });
});

function addToCart(variantId, quantity = 1) {
    fetch('/api/cart/add', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            variant_id: variantId,
            quantity: quantity
        })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            const cartCount = document.getElementById('cartCount');
            if (cartCount) {
                cartCount.textContent = data.cart_count;
                cartCount.style.display = 'block';
            }
            
            const btn = event.target;
            const originalText = btn.textContent;
            btn.textContent = 'Added!';
            btn.style.background = '#4CAF50';
            
            setTimeout(() => {
                btn.textContent = originalText;
                btn.style.background = '';
            }, 2000);
        }
    })
    .catch(err => console.error('Error:', err));
}
