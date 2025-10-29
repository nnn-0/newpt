from app import app, db
from models import Category, Product, ProductImage, ProductVariant
from sqlalchemy import text

def clear_tables():
    with app.app_context():
        db.session.execute(text('TRUNCATE TABLE product_variants, product_images, products, categories RESTART IDENTITY CASCADE'))
        db.session.commit()
        print('Tables cleared')

def create_categories():
    categories = [
        {'name': "Men's Tops", 'slug': 'mens-tops', 'gender': 'mens'},
        {'name': "Men's Bottoms", 'slug': 'mens-bottoms', 'gender': 'mens'},
        {'name': "Men's Outerwear", 'slug': 'mens-outerwear', 'gender': 'mens'},
        {'name': "Women's Tops", 'slug': 'womens-tops', 'gender': 'womens'},
        {'name': "Women's Bottoms", 'slug': 'womens-bottoms', 'gender': 'womens'},
        {'name': "Women's Outerwear", 'slug': 'womens-outerwear', 'gender': 'womens'},
        {'name': 'Accessories', 'slug': 'accessories', 'gender': None},
    ]
    
    with app.app_context():
        for cat_data in categories:
            category = Category(**cat_data)
            db.session.add(category)
        
        db.session.commit()
        print(f'Created {len(categories)} categories')

def create_products():
    products_data = [
        {
            'name': 'Classic Cotton T-Shirt - White',
            'slug': 'classic-cotton-tshirt-white',
            'description': 'Premium cotton t-shirt with a modern fit. Perfect for everyday wear.',
            'base_price': 1200,
            'compare_at_price': 1500,
            'category_id': 1,
            'gender': 'mens',
            'is_new': True,
            'is_trending': True,
            'free_shipping': False,
        },
        {
            'name': 'Slim Fit Denim Jeans - Blue',
            'slug': 'slim-fit-denim-jeans-blue',
            'description': 'Classic denim jeans with a comfortable slim fit. Versatile and durable.',
            'base_price': 2500,
            'compare_at_price': 3200,
            'category_id': 2,
            'gender': 'mens',
            'is_new': True,
            'is_trending': False,
            'free_shipping': False,
        },
        {
            'name': 'Wool Blend Bomber Jacket - Black',
            'slug': 'wool-blend-bomber-jacket-black',
            'description': 'Stylish bomber jacket made from premium wool blend fabric.',
            'base_price': 4500,
            'compare_at_price': 5500,
            'category_id': 3,
            'gender': 'mens',
            'is_new': False,
            'is_trending': True,
            'free_shipping': True,
        },
        {
            'name': 'Crew Neck Sweater - Grey',
            'slug': 'crew-neck-sweater-grey',
            'description': 'Soft and cozy crew neck sweater for layering.',
            'base_price': 2200,
            'compare_at_price': None,
            'category_id': 1,
            'gender': 'mens',
            'is_new': False,
            'is_trending': False,
            'free_shipping': False,
        },
        {
            'name': 'Graphic Print T-Shirt - Bone',
            'slug': 'graphic-print-tshirt-bone',
            'description': 'Unique graphic print on premium quality cotton.',
            'base_price': 1350,
            'compare_at_price': None,
            'category_id': 1,
            'gender': 'mens',
            'is_new': True,
            'is_trending': False,
            'free_shipping': False,
        },
        {
            'name': "Women's Casual Top - Ecru",
            'slug': 'womens-casual-top-ecru',
            'description': 'Comfortable and stylish casual top for everyday wear.',
            'base_price': 1400,
            'compare_at_price': 1800,
            'category_id': 4,
            'gender': 'womens',
            'is_new': True,
            'is_trending': True,
            'free_shipping': False,
        },
        {
            'name': "Women's High Waist Jeans - Indigo",
            'slug': 'womens-high-waist-jeans-indigo',
            'description': 'Flattering high waist jeans with a comfortable fit.',
            'base_price': 2800,
            'compare_at_price': 3500,
            'category_id': 5,
            'gender': 'womens',
            'is_new': True,
            'is_trending': False,
            'free_shipping': False,
        },
        {
            'name': "Women's Knit Cardigan - Cream",
            'slug': 'womens-knit-cardigan-cream',
            'description': 'Soft knit cardigan perfect for layering.',
            'base_price': 2600,
            'compare_at_price': None,
            'category_id': 6,
            'gender': 'womens',
            'is_new': False,
            'is_trending': True,
            'free_shipping': False,
        },
        {
            'name': 'Oversized Hoodie - Charcoal',
            'slug': 'oversized-hoodie-charcoal',
            'description': 'Comfortable oversized hoodie with premium cotton blend.',
            'base_price': 2400,
            'compare_at_price': 2900,
            'category_id': 3,
            'gender': 'mens',
            'is_new': True,
            'is_trending': True,
            'free_shipping': False,
        },
        {
            'name': 'Chino Pants - Beige',
            'slug': 'chino-pants-beige',
            'description': 'Classic chino pants suitable for casual and semi-formal occasions.',
            'base_price': 2100,
            'compare_at_price': None,
            'category_id': 2,
            'gender': 'mens',
            'is_new': False,
            'is_trending': False,
            'free_shipping': False,
        },
        {
            'name': "Women's Silk Blouse - Ivory",
            'slug': 'womens-silk-blouse-ivory',
            'description': 'Elegant silk blouse for sophisticated style.',
            'base_price': 3200,
            'compare_at_price': 4000,
            'category_id': 4,
            'gender': 'womens',
            'is_new': True,
            'is_trending': False,
            'free_shipping': False,
        },
        {
            'name': 'Leather Belt - Brown',
            'slug': 'leather-belt-brown',
            'description': 'Premium leather belt with classic buckle.',
            'base_price': 1500,
            'compare_at_price': None,
            'category_id': 7,
            'gender': None,
            'is_new': False,
            'is_trending': False,
            'free_shipping': False,
        },
    ]
    
    with app.app_context():
        for product_data in products_data:
            product = Product(**product_data)
            db.session.add(product)
            db.session.flush()
            
            placeholder_image = f'/static/images/products/product-{product.id}-1.jpg'
            image1 = ProductImage(
                product_id=product.id,
                image_url=placeholder_image,
                alt_text=product.name,
                sort_order=0
            )
            db.session.add(image1)
            
            placeholder_image2 = f'/static/images/products/product-{product.id}-2.jpg'
            image2 = ProductImage(
                product_id=product.id,
                image_url=placeholder_image2,
                alt_text=f'{product.name} - alternate view',
                sort_order=1
            )
            db.session.add(image2)
            
            sizes = ['XS', 'S', 'M', 'L', 'XL', 'XXL'] if product.gender == 'mens' else ['6', '8', '10', '12', '14', '16']
            colors = ['Black', 'White', 'Grey', 'Blue', 'Beige']
            
            variant_count = 0
            for i, size in enumerate(sizes):
                for j, color in enumerate(colors[:2]):
                    variant = ProductVariant(
                        product_id=product.id,
                        size=size,
                        color=color,
                        sku=f'{product.slug}-{size}-{color}'.upper().replace(' ', '-'),
                        stock_quantity=50 - (i * 5) - (j * 3),
                        price_adjustment=0.0
                    )
                    db.session.add(variant)
                    variant_count += 1
            
            print(f'Created product: {product.name} with {variant_count} variants')
        
        db.session.commit()
        print(f'Created {len(products_data)} products')

if __name__ == '__main__':
    print('Initializing database with sample data...')
    clear_tables()
    create_categories()
    create_products()
    print('Database initialization complete!')
