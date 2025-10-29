# Stripe Payment Integration Setup

## Overview
PTSquad is configured to accept payments via Stripe. The integration is ready but requires your Stripe API keys.

## Setup Instructions

### 1. Get Stripe API Keys

1. Sign up for a Stripe account at https://stripe.com
2. Navigate to Developers > API Keys
3. Copy your **Publishable key** and **Secret key**

### 2. Configure Environment Variables

Add these environment variables to your Replit project:

```
STRIPE_PUBLIC_KEY=pk_test_...
STRIPE_SECRET_KEY=sk_test_...
```

**For Production:**
- Use live mode keys (starts with `pk_live_` and `sk_live_`)
- Enable webhook endpoints
- Test thoroughly before going live

### 3. Test the Integration

1. Restart the Flask application after adding keys
2. Add products to cart
3. Go to checkout
4. Use Stripe test cards:
   - Success: 4242 4242 4242 4242
   - Decline: 4000 0000 0000 0002
   - Requires authentication: 4000 0025 0000 3155

### 4. Webhook Configuration (Production)

For production deployment, configure webhooks:

1. Go to Stripe Dashboard > Developers > Webhooks
2. Add endpoint: `https://yourdomain.com/api/stripe/webhook`
3. Select events:
   - payment_intent.succeeded
   - payment_intent.payment_failed
   - charge.refunded
4. Copy webhook secret and add to environment:
   ```
   STRIPE_WEBHOOK_SECRET=whsec_...
   ```

## Current Implementation

### Payment Flow

1. **Cart to Checkout**: User proceeds from cart to checkout page
2. **Shipping Info**: User enters shipping details
3. **Create Payment Intent**: Frontend requests payment intent from backend
4. **Stripe Elements**: User enters card details via Stripe's secure form
5. **Process Payment**: Stripe processes the payment
6. **Order Creation**: Backend creates order record
7. **Confirmation**: User sees order confirmation page

### Backend Routes

- `POST /api/checkout/create-payment-intent` - Creates Stripe Payment Intent
- `POST /api/checkout/complete` - Finalizes order after successful payment

### Files Involved

- `app.py` - Payment intent creation and order processing
- `config.py` - Stripe API key configuration
- `templates/shop/checkout.html` - Checkout page with Stripe Elements
- `templates/shop/order_confirmation.html` - Success page

## Security Notes

- Never commit API keys to version control
- Always use environment variables for secrets
- Use test mode keys for development
- Implement proper error handling for failed payments
- Log all payment transactions
- Implement webhook signature verification

## Troubleshooting

### Payment Intent Creation Fails
- Check that STRIPE_SECRET_KEY is set correctly
- Verify amount is in correct format (cents, not rupees)
- Check Flask logs for detailed error messages

### Payment Success But Order Not Created
- Check database connection
- Verify session cart data exists
- Check order creation logic in `/api/checkout/complete`

### Webhook Not Working
- Verify webhook secret is correct
- Check webhook endpoint is publicly accessible
- Review Stripe webhook logs for delivery status

## Currency Configuration

PTSquad is configured for Indian Rupees (INR):
- All prices are in ₹
- Stripe amounts are multiplied by 100 (₹100 = 10000 paise)
- Minimum charge: ₹0.50

## Support

For Stripe-specific issues:
- Stripe Documentation: https://stripe.com/docs
- Stripe Support: https://support.stripe.com

For PTSquad integration issues:
- Check application logs
- Review error messages
- Verify API key configuration
