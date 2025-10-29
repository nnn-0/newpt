# PTSquad E-Commerce Platform

## Overview
PTSquad is a complete e-commerce fashion platform - an exact replica of Pand.co rebranded for the Indian market. Built with Python Flask backend and HTML/CSS/JavaScript frontend.

## Project Status
**Initial Version Complete** - The foundation is in place with core e-commerce functionality, product catalog, shopping cart, user authentication, admin dashboard, and beautiful animations.

## Tech Stack

### Backend
- Python 3.11 with Flask 3.0
- PostgreSQL database
- Flask-SQLAlchemy for ORM
- Flask-Login for authentication
- Stripe for payments (integration ready)
- Flask-Admin for admin panel

### Frontend
- HTML5, CSS3, JavaScript (ES6+)
- Bootstrap 5.3 for responsive layout
- GSAP for scroll animations
- AOS (Animate On Scroll) library
- Swiper.js for carousels
- Font Awesome icons
- Google Fonts (Inter)

## Current Features

### Customer-Facing
- ✅ Homepage with hero sections and product showcases
- ✅ Product catalog with filtering and sorting
- ✅ Individual product detail pages with variant selection
- ✅ Shopping cart with session persistence
- ✅ User authentication (register/login/logout)
- ✅ Wishlist functionality
- ✅ Real-time search with suggestions
- ✅ Loyalty/rewards program page
- ✅ Newsletter subscription
- ✅ Responsive mobile design
- ✅ Smooth scroll animations throughout

### Admin Dashboard
- ✅ Admin login (admin@ptsquad.com / admin123)
- ✅ Sales overview dashboard
- ✅ Product management interface
- ✅ Order management with status updates
- ✅ Inventory tracking
- ✅ Low stock alerts

### Animations & UX
- ✅ Sticky header with scroll effects
- ✅ Animated hamburger menu
- ✅ Search overlay with fade-in
- ✅ Cart drawer slide-in from right
- ✅ Product card hover effects with image swap
- ✅ Parallax scrolling on hero sections
- ✅ AOS fade-in animations on scroll
- ✅ GSAP scroll-triggered animations
- ✅ Loading states and transitions

## Database Schema

### Main Tables
- **users** - Customer accounts and admin users
- **products** - Product catalog
- **product_images** - Multiple images per product
- **product_variants** - Size/color combinations with stock
- **categories** - Product categories (Men's/Women's/Goods)
- **orders** - Customer orders
- **order_items** - Items in each order
- **wishlist_items** - Saved products per user
- **addresses** - Saved shipping addresses
- **newsletter_subscribers** - Email signups

## Sample Data
- 7 product categories
- 12 sample products (clothing items)
- 144 product variants (sizes & colors)
- 1 admin user (admin@ptsquad.com / admin123)

## Branding - PTSquad
- Currency: ₹ (INR - Indian Rupees)
- Free shipping threshold: ₹5000
- Standard shipping: ₹200
- Target market: India
- Color scheme: Black & White primary
- Typography: Inter font family

## Project Structure
```
/
├── app.py                  # Main Flask application
├── models.py              # Database models
├── config.py              # Configuration settings
├── init_data.py           # Sample data initializer
├── requirements.txt       # Python dependencies
├── static/
│   ├── css/
│   │   └── style.css     # Main stylesheet with animations
│   ├── js/
│   │   └── main.js       # Frontend JavaScript
│   └── images/
│       ├── products/      # Product images
│       └── banners/       # Hero & promotional images
└── templates/
    ├── base.html          # Base template with nav/footer
    ├── index.html         # Homepage
    ├── shop/              # Shopping pages
    ├── auth/              # Login/register
    ├── account/           # User dashboard
    ├── admin/             # Admin interface
    └── errors/            # Error pages
```

## Running the Project
The Flask application runs on port 5000 with debug mode enabled.

## Admin Access
- Email: admin@ptsquad.com
- Password: admin123

## Latest Features Added
- ✅ Newsletter popup modal with cookie-based persistence (shows once per session after 5 seconds)
- ✅ Size guide modal with men's and women's sizing charts
- ✅ Product quick view modal for fast shopping
- ✅ Size guide button on product detail pages
- ✅ Stripe integration ready (requires API keys - see STRIPE_SETUP.md)

## Next Development Phase
Priority features to build:
1. Admin product creation/edit with multi-image upload functionality
2. Product reviews and ratings system
3. Order confirmation emails via Flask-Mail
4. Enhanced mobile menu with subcategories
5. Advanced filtering (price range, multiple categories)
6. Order tracking dashboard for customers
7. Product image zoom on hover
8. Related products carousel with Swiper.js
9. Abandoned cart recovery emails
10. Customer testimonials section

## Recent Changes
- **2025-10-29 (Update 2)**: Enhanced user experience with modals and integrations
  - Added newsletter popup modal with cookie persistence
  - Created size guide modal with comprehensive sizing charts
  - Implemented product quick view modal
  - Added Stripe payment integration (ready for API keys)
  - Created setup documentation for Stripe
  - Enhanced product detail pages with size guide button
  - All modals with smooth animations and transitions

- **2025-10-29 (Initial)**: Initial project setup with full e-commerce infrastructure
  - Created all database models
  - Built homepage with hero sections and product grids
  - Implemented product catalog with filtering
  - Added shopping cart with drawer UI
  - Created user authentication system
  - Built admin dashboard
  - Added scroll animations with GSAP and AOS
  - Populated database with sample products
  - Created all essential templates and pages

## Notes
- Cache is disabled (Cache-Control: no-store) for development to ensure changes are visible immediately
- Placeholder images are used for products currently
- Payment integration is ready but requires Stripe API keys
- All features are rebranded from Pand.co to PTSquad
- Built specifically for the Indian market with INR currency
