-- ============================================================================
-- FRIEND'S BRAND E-COMMERCE: COMPREHENSIVE SEED DATA (10+ RECORDS PER TABLE)
-- ============================================================================

-- 1. CATEGORIES (10 Records)
INSERT INTO categories (id, name, slug, description, image_url, is_active, created_at, updated_at) VALUES
(1, 'Kurtas & Sets', 'kurtas-sets', 'Fine Chanderi, mulmul and organic cotton suits.', 'https://images.unsplash.com/photo-1583391733956-6c78276477e2?auto=format&fit=crop&w=800&q=85', true, NOW(), NOW()),
(2, 'Soft Tailoring', 'soft-tailoring', 'Relaxed jackets, structured tunics, and linen overlayers.', 'https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?auto=format&fit=crop&w=800&q=85', true, NOW(), NOW()),
(3, 'Occasion Wear', 'occasion-wear', 'Handcrafted festive silhouettes with subtle zari luster.', 'https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=800&q=85', true, NOW(), NOW()),
(4, 'Everyday Essentials', 'everyday-essentials', 'Breathable coordinates and easy everyday tunics.', 'https://images.unsplash.com/photo-1617627143750-d86bc21e42bb?auto=format&fit=crop&w=800&q=85', true, NOW(), NOW()),
(5, 'Sarees & Drapes', 'sarees-drapes', 'Handwoven Chanderi, Tussar silk, and tissue linen sarees.', 'https://images.unsplash.com/photo-1609357605129-26f69add5d6e?auto=format&fit=crop&w=800&q=85', true, NOW(), NOW()),
(6, 'Festive Co-ords', 'festive-coords', 'Modern two-piece ethnic coordinates with delicate accents.', 'https://images.unsplash.com/photo-1550614000-4b9519e0927e?auto=format&fit=crop&w=800&q=85', true, NOW(), NOW()),
(7, 'Handspun Khadi', 'handspun-khadi', 'Artisanal handspun cottons made in remote weaver clusters.', 'https://images.unsplash.com/photo-1583391733956-6c78276477e2?auto=format&fit=crop&w=800&q=85', true, NOW(), NOW()),
(8, 'Dupattas & Stoles', 'dupattas-stoles', 'Lightweight Kota Doria, organza and silk stoles.', 'https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=800&q=85', true, NOW(), NOW()),
(9, 'Linen Overlayers', 'linen-overlayers', 'Summer dusters and textured open-front kimonos.', 'https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?auto=format&fit=crop&w=800&q=85', true, NOW(), NOW()),
(10, 'Lounge & Sleep', 'lounge-sleep', 'Airy mulmul loungewear and relaxed robes.', 'https://images.unsplash.com/photo-1617627143750-d86bc21e42bb?auto=format&fit=crop&w=800&q=85', true, NOW(), NOW())
ON CONFLICT (id) DO NOTHING;


-- 2. COLLECTIONS (10 Records)
INSERT INTO collections (id, name, slug, description, image_url, is_active, created_at, updated_at) VALUES
(1, 'New Arrivals / 2026', 'new-arrivals', 'The freshest modern expressions of Indian craftsmanship.', 'https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=900&q=85', true, NOW(), NOW()),
(2, 'The Everyday Edit', 'everyday-edit', 'Mindful coordinates designed to be worn on repeat.', 'https://images.unsplash.com/photo-1583391733956-6c78276477e2?auto=format&fit=crop&w=900&q=85', true, NOW(), NOW()),
(3, 'Quiet Luxury', 'quiet-luxury', 'Tactile textures, soft tailoring, and understated elegance.', 'https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?auto=format&fit=crop&w=900&q=85', true, NOW(), NOW()),
(4, 'Morning Dawn', 'morning-dawn', 'Warm pastel tones and airy mulmul silhouettes.', 'https://images.unsplash.com/photo-1609357605129-26f69add5d6e?auto=format&fit=crop&w=900&q=85', true, NOW(), NOW()),
(5, 'Artisan Indigo', 'artisan-indigo', 'Naturally extracted indigo resist-dyes on breathable cottons.', 'https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?auto=format&fit=crop&w=900&q=85', true, NOW(), NOW()),
(6, 'Festive Luminance', 'festive-luminance', 'Celebratory pieces with soft zari borders and lustrous silks.', 'https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=900&q=85', true, NOW(), NOW()),
(7, 'Earthy Foundations', 'earthy-foundations', 'Raw terracotta, olive and sandstone hued staples.', 'https://images.unsplash.com/photo-1550614000-4b9519e0927e?auto=format&fit=crop&w=900&q=85', true, NOW(), NOW()),
(8, 'Monotone Silhouettes', 'monotone-silhouettes', 'Minimalist black, ivory and slate monochromatic outfits.', 'https://images.unsplash.com/photo-1617627143750-d86bc21e42bb?auto=format&fit=crop&w=900&q=85', true, NOW(), NOW()),
(9, 'Summer in Jaipur', 'summer-jaipur', 'Hand block-printed breezy floral ensembles.', 'https://images.unsplash.com/photo-1583391733956-6c78276477e2?auto=format&fit=crop&w=900&q=85', true, NOW(), NOW()),
(10, 'Heirloom Silks', 'heirloom-silks', 'Timeless raw silk and tissue Chanderi garments.', 'https://images.unsplash.com/photo-1609357605129-26f69add5d6e?auto=format&fit=crop&w=900&q=85', true, NOW(), NOW())
ON CONFLICT (id) DO NOTHING;


-- 3. USERS (10 Records - 1 Admin, 1 Staff, 8 Customers)
-- Password for all users is: password123
INSERT INTO users (id, name, email, password_hash, phone, role, is_active, created_at, updated_at) VALUES
(1, 'Savan Admin', 'admin@friendsbrand.com', '$argon2id$v=19$m=65536,t=3,p=4$6VOTQgJniTk3HotmezatOQ$BQKnbWB/2iXJQkRvkcbfxVCwsYWiFja7dzCKsaZDaUU', '+91 98765 43210', 'admin', true, NOW(), NOW()),
(2, 'Asha Rao', 'customer@example.com', '$argon2id$v=19$m=65536,t=3,p=4$6VOTQgJniTk3HotmezatOQ$BQKnbWB/2iXJQkRvkcbfxVCwsYWiFja7dzCKsaZDaUU', '+91 98234 56789', 'customer', true, NOW(), NOW()),
(3, 'Priya Sharma', 'priya.sharma@example.com', '$argon2id$v=19$m=65536,t=3,p=4$6VOTQgJniTk3HotmezatOQ$BQKnbWB/2iXJQkRvkcbfxVCwsYWiFja7dzCKsaZDaUU', '+91 99887 76655', 'customer', true, NOW(), NOW()),
(4, 'Rohan Varma', 'rohan.varma@example.com', '$argon2id$v=19$m=65536,t=3,p=4$6VOTQgJniTk3HotmezatOQ$BQKnbWB/2iXJQkRvkcbfxVCwsYWiFja7dzCKsaZDaUU', '+91 98111 22334', 'customer', true, NOW(), NOW()),
(5, 'Ananya Iyer', 'ananya.iyer@example.com', '$argon2id$v=19$m=65536,t=3,p=4$6VOTQgJniTk3HotmezatOQ$BQKnbWB/2iXJQkRvkcbfxVCwsYWiFja7dzCKsaZDaUU', '+91 97444 55667', 'customer', true, NOW(), NOW()),
(6, 'Vikram Mehta', 'vikram.mehta@example.com', '$argon2id$v=19$m=65536,t=3,p=4$6VOTQgJniTk3HotmezatOQ$BQKnbWB/2iXJQkRvkcbfxVCwsYWiFja7dzCKsaZDaUU', '+91 91234 56780', 'customer', true, NOW(), NOW()),
(7, 'Meera Kapoor', 'meera.kapoor@example.com', '$argon2id$v=19$m=65536,t=3,p=4$6VOTQgJniTk3HotmezatOQ$BQKnbWB/2iXJQkRvkcbfxVCwsYWiFja7dzCKsaZDaUU', '+91 98333 44556', 'customer', true, NOW(), NOW()),
(8, 'Kabir Sen', 'kabir.sen@example.com', '$argon2id$v=19$m=65536,t=3,p=4$6VOTQgJniTk3HotmezatOQ$BQKnbWB/2iXJQkRvkcbfxVCwsYWiFja7dzCKsaZDaUU', '+91 98222 33445', 'customer', true, NOW(), NOW()),
(9, 'Sunita Menon', 'sunita.menon@example.com', '$argon2id$v=19$m=65536,t=3,p=4$6VOTQgJniTk3HotmezatOQ$BQKnbWB/2iXJQkRvkcbfxVCwsYWiFja7dzCKsaZDaUU', '+91 97111 88990', 'customer', true, NOW(), NOW()),
(10, 'Devika Staff', 'staff@friendsbrand.com', '$argon2id$v=19$m=65536,t=3,p=4$6VOTQgJniTk3HotmezatOQ$BQKnbWB/2iXJQkRvkcbfxVCwsYWiFja7dzCKsaZDaUU', '+91 98999 11223', 'staff', true, NOW(), NOW())
ON CONFLICT (id) DO NOTHING;


-- 4. ADDRESSES (10 Records)
INSERT INTO addresses (id, user_id, full_name, phone, address_line1, address_line2, city, state, postal_code, country, is_default, created_at, updated_at) VALUES
(1, 1, 'Savan Admin', '+91 98765 43210', '101, Brand Atelier, Linking Road', 'Bandra West', 'Mumbai', 'Maharashtra', '400050', 'India', true, NOW(), NOW()),
(2, 2, 'Asha Rao', '+91 98234 56789', '402, Lotus Enclave, 12th Main', 'Indiranagar', 'Bengaluru', 'Karnataka', '560038', 'India', true, NOW(), NOW()),
(3, 3, 'Priya Sharma', '+91 99887 76655', 'C-14, Green Park Extension', 'Near Uphaar Cinema', 'New Delhi', 'Delhi', '110016', 'India', true, NOW(), NOW()),
(4, 4, 'Rohan Varma', '+91 98111 22334', '74, Koregaon Park Road 3', 'North Main Road', 'Pune', 'Maharashtra', '411001', 'India', true, NOW(), NOW()),
(5, 5, 'Ananya Iyer', '+91 97444 55667', '21, Kasturi Ranga Road', 'Alwarpet', 'Chennai', 'Tamil Nadu', '600018', 'India', true, NOW(), NOW()),
(6, 6, 'Vikram Mehta', '+91 91234 56780', 'B-302, Satellite Towers', 'Bodakdev', 'Ahmedabad', 'Gujarat', '380054', 'India', true, NOW(), NOW()),
(7, 7, 'Meera Kapoor', '+91 98333 44556', '55, Ballygunge Circular Road', 'Near Ice Skating Rink', 'Kolkata', 'West Bengal', '700019', 'India', true, NOW(), NOW()),
(8, 8, 'Kabir Sen', '+91 98222 33445', '12, Jubilee Hills Road 36', 'Near Peddamma Temple', 'Hyderabad', 'Telangana', '500033', 'India', true, NOW(), NOW()),
(9, 9, 'Sunita Menon', '+91 97111 88990', 'G-8, Panampilly Nagar', 'Main Avenue', 'Kochi', 'Kerala', '682036', 'India', true, NOW(), NOW()),
(10, 2, 'Asha Rao (Office)', '+91 98234 56789', 'WeWork Galaxy, 43 Residency Rd', 'Shanthala Nagar', 'Bengaluru', 'Karnataka', '560025', 'India', false, NOW(), NOW())
ON CONFLICT (id) DO NOTHING;


-- 5. PRODUCTS (10 Records)
INSERT INTO products (id, category_id, name, slug, description, short_description, brand, base_price, sale_price, sku, gender, is_featured, is_active, created_at, updated_at) VALUES
(1, 1, 'Dawn Pleat Kurta Set', 'dawn-pleat-kurta-set', 'Airy two-piece set crafted from fine Chanderi silk with pin-tucks on the bodice and straight pants.', 'Chanderi silk-cotton blend with delicate pleating and matching straight pants.', 'Friend''s Brand', 3850.00, 3250.00, 'FB-DPK-001', 'women', true, true, NOW(), NOW()),
(2, 1, 'Marigold Studio Kurta', 'marigold-studio-kurta', 'Handspun organic cotton kurta naturally dyed in warm saffron tones. Features a mandarin collar.', 'Naturally dyed organic cotton kurta with hand-stitched detailing.', 'Friend''s Brand', 2850.00, NULL, 'FB-MSK-002', 'women', true, true, NOW(), NOW()),
(3, 2, 'Indigo Evening Overlayer', 'indigo-evening-overlayer', 'Structured yet soft linen jacket with deep pockets and an unstructured drape.', 'Pure linen unstructured overlayer jacket in rich deep indigo.', 'Friend''s Brand', 4450.00, 3950.00, 'FB-IEO-003', 'unisex', true, true, NOW(), NOW()),
(4, 3, 'Gulabi Silk Anarkali Set', 'gulabi-silk-anarkali-set', 'Graceful flowy Anarkali kurta in raw silk blend with subtle zari border work, with Kota Doria dupatta.', 'Raw silk blend Anarkali with zari details and handcrafted dupatta.', 'Friend''s Brand', 6200.00, 5400.00, 'FB-GSA-004', 'women', true, true, NOW(), NOW()),
(5, 4, 'Earthy Khadi Co-ord Set', 'earthy-khadi-coord-set', 'Relaxed silhouette tunic with cropped wide-leg trousers in handwoven khadi cotton.', 'Handwoven khadi cotton relaxed top and wide-leg trouser set.', 'Friend''s Brand', 3100.00, NULL, 'FB-EKC-005', 'women', false, true, NOW(), NOW()),
(6, 3, 'Chanderi Zari Angrakha Set', 'chanderi-zari-angrakha-set', 'Royal Angrakha kurta in handwoven emerald Chanderi silk with antique gold accents.', 'Emerald green Chanderi Angrakha set with antique zari borders.', 'Friend''s Brand', 4950.00, 4250.00, 'FB-CZA-006', 'women', true, true, NOW(), NOW()),
(7, 1, 'Ivory Block Print Tunic', 'ivory-block-print-tunic', 'Hand-block printed floral motifs on pure mulmul with hand-stitched pearl buttons.', 'Breathable ivory cotton tunic with natural botanical dye prints.', 'Friend''s Brand', 2450.00, NULL, 'FB-IBT-007', 'women', false, true, NOW(), NOW()),
(8, 2, 'Oatmeal Linen Duster', 'oatmeal-linen-duster', 'Unlined, breezy linen duster with side slits and clean French seams.', 'Longline pure linen summer coat in neutral oatmeal tone.', 'Friend''s Brand', 4100.00, 3600.00, 'FB-OLD-008', 'unisex', true, true, NOW(), NOW()),
(9, 5, 'Midnight Tussar Saree', 'midnight-tussar-saree', 'Handwoven textured Tussar silk saree with subtle copper zari palla and unstitched blouse.', 'Handwoven Tussar silk saree in deep midnight blue with metallic palla.', 'Friend''s Brand', 7800.00, 6900.00, 'FB-MTS-009', 'women', true, true, NOW(), NOW()),
(10, 4, 'Sage Mulmul Lounge Kaftan', 'sage-mulmul-lounge-kaftan', 'Featherlight mulmul kaftan with adjustable drawstring waist and delicate tassels.', 'Ultra-soft hand-dyed sage green mulmul kaftan dress.', 'Friend''s Brand', 2650.00, NULL, 'FB-SMK-010', 'women', false, true, NOW(), NOW())
ON CONFLICT (id) DO NOTHING;


-- 6. PRODUCT COLLECTIONS ASSOCIATION (10 Records)
INSERT INTO product_collections (product_id, collection_id) VALUES
(1, 1), (1, 2),
(2, 1), (2, 3),
(3, 2), (3, 3),
(4, 1), (4, 6),
(5, 2), (5, 7),
(6, 1), (6, 6),
(7, 2), (7, 9),
(8, 3), (8, 8),
(9, 6), (9, 10),
(10, 4), (10, 7)
ON CONFLICT (product_id, collection_id) DO NOTHING;


-- 7. PRODUCT IMAGES (10 Records)
INSERT INTO product_images (id, product_id, image_url, alt_text, sort_order, is_primary, created_at) VALUES
(1, 1, 'https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=900&q=85', 'Dawn Pleat Kurta Set in Sand', 0, true, NOW()),
(2, 1, 'https://images.unsplash.com/photo-1583391733956-6c78276477e2?auto=format&fit=crop&w=900&q=85', 'Dawn Pleat Kurta fabric closeup', 1, false, NOW()),
(3, 2, 'https://images.unsplash.com/photo-1583391733956-6c78276477e2?auto=format&fit=crop&w=900&q=85', 'Marigold Studio Kurta in Saffron', 0, true, NOW()),
(4, 3, 'https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?auto=format&fit=crop&w=900&q=85', 'Indigo Evening Overlayer jacket', 0, true, NOW()),
(5, 4, 'https://images.unsplash.com/photo-1609357605129-26f69add5d6e?auto=format&fit=crop&w=900&q=85', 'Gulabi Silk Anarkali Set in Rose', 0, true, NOW()),
(6, 5, 'https://images.unsplash.com/photo-1550614000-4b9519e0927e?auto=format&fit=crop&w=900&q=85', 'Earthy Khadi Co-ord Set in Olive', 0, true, NOW()),
(7, 6, 'https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=900&q=85', 'Chanderi Zari Angrakha Set in Emerald', 0, true, NOW()),
(8, 7, 'https://images.unsplash.com/photo-1617627143750-d86bc21e42bb?auto=format&fit=crop&w=900&q=85', 'Ivory Block Print Tunic', 0, true, NOW()),
(9, 8, 'https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?auto=format&fit=crop&w=900&q=85', 'Oatmeal Linen Duster model view', 0, true, NOW()),
(10, 9, 'https://images.unsplash.com/photo-1609357605129-26f69add5d6e?auto=format&fit=crop&w=900&q=85', 'Midnight Tussar Saree drape', 0, true, NOW())
ON CONFLICT (id) DO NOTHING;


-- 8. PRODUCT VARIANTS (20 Records)
INSERT INTO product_variants (id, product_id, sku, size, color, price, sale_price, stock_quantity, is_active, created_at, updated_at) VALUES
(1, 1, 'FB-DPK-SAND-S', 'S', 'Sand', 3850.00, 3250.00, 14, true, NOW(), NOW()),
(2, 1, 'FB-DPK-SAND-M', 'M', 'Sand', 3850.00, 3250.00, 12, true, NOW(), NOW()),
(3, 1, 'FB-DPK-SAND-L', 'L', 'Sand', 3850.00, 3250.00, 4, true, NOW(), NOW()),
(4, 2, 'FB-MSK-SAFF-S', 'S', 'Saffron', 2850.00, NULL, 10, true, NOW(), NOW()),
(5, 2, 'FB-MSK-SAFF-M', 'M', 'Saffron', 2850.00, NULL, 15, true, NOW(), NOW()),
(6, 2, 'FB-MSK-SAFF-L', 'L', 'Saffron', 2850.00, NULL, 3, true, NOW(), NOW()),
(7, 3, 'FB-IEO-IND-S', 'S', 'Midnight', 4450.00, 3950.00, 8, true, NOW(), NOW()),
(8, 3, 'FB-IEO-IND-M', 'M', 'Midnight', 4450.00, 3950.00, 9, true, NOW(), NOW()),
(9, 4, 'FB-GSA-ROSE-S', 'S', 'Rose', 6200.00, 5400.00, 6, true, NOW(), NOW()),
(10, 4, 'FB-GSA-ROSE-M', 'M', 'Rose', 6200.00, 5400.00, 2, true, NOW(), NOW()),
(11, 5, 'FB-EKC-OLV-M', 'M', 'Olive', 3100.00, NULL, 11, true, NOW(), NOW()),
(12, 5, 'FB-EKC-OLV-L', 'L', 'Olive', 3100.00, NULL, 7, true, NOW(), NOW()),
(13, 6, 'FB-CZA-EMR-S', 'S', 'Emerald', 4950.00, 4250.00, 12, true, NOW(), NOW()),
(14, 6, 'FB-CZA-EMR-M', 'M', 'Emerald', 4950.00, 4250.00, 14, true, NOW(), NOW()),
(15, 7, 'FB-IBT-IVR-M', 'M', 'Ivory', 2450.00, NULL, 18, true, NOW(), NOW()),
(16, 7, 'FB-IBT-IVR-L', 'L', 'Ivory', 2450.00, NULL, 5, true, NOW(), NOW()),
(17, 8, 'FB-OLD-OAT-M', 'M', 'Oatmeal', 4100.00, 3600.00, 8, true, NOW(), NOW()),
(18, 9, 'FB-MTS-FREE', 'Free Size', 'Midnight', 7800.00, 6900.00, 4, true, NOW(), NOW()),
(19, 10, 'FB-SMK-SAGE-M', 'M', 'Sage', 2650.00, NULL, 16, true, NOW(), NOW()),
(20, 10, 'FB-SMK-SAGE-L', 'L', 'Sage', 2650.00, NULL, 12, true, NOW(), NOW())
ON CONFLICT (id) DO NOTHING;


-- 9. INVENTORY (20 Records)
INSERT INTO inventory (id, product_variant_id, quantity, reserved_quantity, reorder_level, updated_at) VALUES
(1, 1, 14, 0, 5, NOW()),
(2, 2, 12, 0, 5, NOW()),
(3, 3, 4, 0, 5, NOW()),
(4, 4, 10, 0, 5, NOW()),
(5, 5, 15, 0, 5, NOW()),
(6, 6, 3, 0, 5, NOW()),
(7, 7, 8, 0, 5, NOW()),
(8, 8, 9, 0, 5, NOW()),
(9, 9, 6, 0, 5, NOW()),
(10, 10, 2, 0, 5, NOW()),
(11, 11, 11, 0, 5, NOW()),
(12, 12, 7, 0, 5, NOW()),
(13, 13, 12, 0, 5, NOW()),
(14, 14, 14, 0, 5, NOW()),
(15, 15, 18, 0, 5, NOW()),
(16, 16, 5, 0, 5, NOW()),
(17, 17, 8, 0, 5, NOW()),
(18, 18, 4, 0, 5, NOW()),
(19, 19, 16, 0, 5, NOW()),
(20, 20, 12, 0, 5, NOW())
ON CONFLICT (id) DO NOTHING;


-- 10. COUPONS (10 Records)
INSERT INTO coupons (id, code, discount_type, discount_value, minimum_order_amount, maximum_discount, usage_limit, used_count, start_date, expiry_date, is_active, created_at, updated_at) VALUES
(1, 'FIRSTLIGHT', 'percentage', 15.00, 2500.00, 1500.00, 500, 42, CURRENT_DATE - 10, CURRENT_DATE + 365, true, NOW(), NOW()),
(2, 'WELCOME10', 'percentage', 10.00, 1000.00, 500.00, 1000, 118, CURRENT_DATE - 10, CURRENT_DATE + 365, true, NOW(), NOW()),
(3, 'FESTIVE500', 'fixed', 500.00, 3000.00, NULL, 200, 35, CURRENT_DATE - 10, CURRENT_DATE + 180, true, NOW(), NOW()),
(4, 'DIWALI20', 'percentage', 20.00, 4000.00, 2000.00, 300, 14, CURRENT_DATE - 5, CURRENT_DATE + 90, true, NOW(), NOW()),
(5, 'SUMMER25', 'percentage', 25.00, 5000.00, 2500.00, 150, 8, CURRENT_DATE - 2, CURRENT_DATE + 60, true, NOW(), NOW()),
(6, 'FLAT1000', 'fixed', 1000.00, 8000.00, NULL, 100, 19, CURRENT_DATE - 15, CURRENT_DATE + 120, true, NOW(), NOW()),
(7, 'ETHNIC15', 'percentage', 15.00, 2000.00, 1000.00, 400, 60, CURRENT_DATE - 20, CURRENT_DATE + 200, true, NOW(), NOW()),
(8, 'MONSOON10', 'percentage', 10.00, 1500.00, 750.00, 500, 2, CURRENT_DATE - 1, CURRENT_DATE + 45, true, NOW(), NOW()),
(9, 'VIPMEMBER', 'percentage', 30.00, 6000.00, 3000.00, 50, 11, CURRENT_DATE - 30, CURRENT_DATE + 300, true, NOW(), NOW()),
(10, 'EXPIRED50', 'percentage', 50.00, 10000.00, 5000.00, 20, 20, CURRENT_DATE - 90, CURRENT_DATE - 10, false, NOW(), NOW())
ON CONFLICT (id) DO NOTHING;


-- 11. ORDERS (10 Records)
INSERT INTO orders (id, order_number, user_id, shipping_address_id, subtotal, discount, shipping_charge, tax, total_amount, status, payment_method, payment_status, created_at, updated_at) VALUES
(1, 'ORD-2026-0001', 2, 2, 3250.00, 487.50, 0.00, 138.13, 2900.63, 'delivered', 'cod', 'paid', NOW() - INTERVAL '6 days', NOW() - INTERVAL '2 days'),
(2, 'ORD-2026-0002', 3, 3, 2850.00, 285.00, 0.00, 128.25, 2693.25, 'shipped', 'razorpay', 'paid', NOW() - INTERVAL '5 days', NOW() - INTERVAL '1 days'),
(3, 'ORD-2026-0003', 4, 4, 3950.00, 500.00, 0.00, 172.50, 3622.50, 'processing', 'razorpay', 'paid', NOW() - INTERVAL '4 days', NOW()),
(4, 'ORD-2026-0004', 5, 5, 5400.00, 810.00, 0.00, 229.50, 4819.50, 'confirmed', 'cod', 'pending', NOW() - INTERVAL '3 days', NOW()),
(5, 'ORD-2026-0005', 6, 6, 3100.00, 310.00, 0.00, 139.50, 2929.50, 'pending', 'cod', 'pending', NOW() - INTERVAL '2 days', NOW()),
(6, 'ORD-2026-0006', 7, 7, 4250.00, 500.00, 0.00, 187.50, 3937.50, 'delivered', 'razorpay', 'paid', NOW() - INTERVAL '8 days', NOW() - INTERVAL '3 days'),
(7, 'ORD-2026-0007', 8, 8, 2450.00, 0.00, 100.00, 122.50, 2672.50, 'shipped', 'cod', 'pending', NOW() - INTERVAL '1 days', NOW()),
(8, 'ORD-2026-0008', 9, 9, 3600.00, 540.00, 0.00, 153.00, 3213.00, 'processing', 'razorpay', 'paid', NOW() - INTERVAL '12 hours', NOW()),
(9, 'ORD-2026-0009', 2, 2, 6900.00, 1035.00, 0.00, 293.25, 6158.25, 'confirmed', 'razorpay', 'paid', NOW() - INTERVAL '4 hours', NOW()),
(10, 'ORD-2026-0010', 3, 3, 2650.00, 265.00, 0.00, 119.25, 2504.25, 'pending', 'cod', 'pending', NOW() - INTERVAL '1 hours', NOW())
ON CONFLICT (id) DO NOTHING;


-- 12. ORDER ITEMS (10 Records)
INSERT INTO order_items (id, order_id, product_variant_id, product_name, sku, price, quantity, subtotal, created_at) VALUES
(1, 1, 1, 'Dawn Pleat Kurta Set', 'FB-DPK-SAND-S', 3250.00, 1, 3250.00, NOW() - INTERVAL '6 days'),
(2, 2, 4, 'Marigold Studio Kurta', 'FB-MSK-SAFF-S', 2850.00, 1, 2850.00, NOW() - INTERVAL '5 days'),
(3, 3, 7, 'Indigo Evening Overlayer', 'FB-IEO-IND-S', 3950.00, 1, 3950.00, NOW() - INTERVAL '4 days'),
(4, 4, 9, 'Gulabi Silk Anarkali Set', 'FB-GSA-ROSE-S', 5400.00, 1, 5400.00, NOW() - INTERVAL '3 days'),
(5, 5, 11, 'Earthy Khadi Co-ord Set', 'FB-EKC-OLV-M', 3100.00, 1, 3100.00, NOW() - INTERVAL '2 days'),
(6, 6, 13, 'Chanderi Zari Angrakha Set', 'FB-CZA-EMR-S', 4250.00, 1, 4250.00, NOW() - INTERVAL '8 days'),
(7, 7, 15, 'Ivory Block Print Tunic', 'FB-IBT-IVR-M', 2450.00, 1, 2450.00, NOW() - INTERVAL '1 days'),
(8, 8, 17, 'Oatmeal Linen Duster', 'FB-OLD-OAT-M', 3600.00, 1, 3600.00, NOW() - INTERVAL '12 hours'),
(9, 9, 18, 'Midnight Tussar Saree', 'FB-MTS-FREE', 6900.00, 1, 6900.00, NOW() - INTERVAL '4 hours'),
(10, 10, 19, 'Sage Mulmul Lounge Kaftan', 'FB-SMK-SAGE-M', 2650.00, 1, 2650.00, NOW() - INTERVAL '1 hours')
ON CONFLICT (id) DO NOTHING;


-- 13. REVIEWS & CUSTOMER FEEDBACK (10 Records)
INSERT INTO reviews (id, user_id, product_id, order_id, rating, title, comment, is_verified_purchase, is_approved, created_at, updated_at) VALUES
(1, 2, 1, 1, 5, 'Exquisite drape and fabric quality', 'I wore this set for a family gathering and received so many compliments. The mulmul lining makes it completely breathable. Worth every rupee!', true, true, NOW() - INTERVAL '5 days', NOW()),
(2, 3, 2, 2, 5, 'Warm and vibrant botanical color', 'The natural saffron color is even more beautiful in daylight. Fits true to size with room to breathe.', true, true, NOW() - INTERVAL '4 days', NOW()),
(3, 4, 3, 3, 5, 'Versatile everyday layer', 'I wear this over my linen trousers and kurtas alike. The deep pockets are genuinely useful.', true, true, NOW() - INTERVAL '3 days', NOW()),
(4, 5, 4, 4, 4, 'Royal look, slightly snug on shoulders', 'The zari detailing is subtle and tasteful. Had to steam it lightly before wearing. Overall stunning piece.', true, true, NOW() - INTERVAL '2 days', NOW()),
(5, 6, 5, 5, 5, 'Best khadi set I own', 'Softened up beautifully after the first cold water wash. Highly recommended for mindful dressers.', true, true, NOW() - INTERVAL '1 days', NOW()),
(6, 7, 6, 6, 5, 'Emerald green is mesmerizing', 'Such a graceful Angrakha cut. The gold ties and tassels are so well made.', true, true, NOW() - INTERVAL '7 days', NOW()),
(7, 8, 7, 7, 4, 'Comfortable summer piece', 'Light as air. Pairs well with palazzos and straight pants.', true, false, NOW() - INTERVAL '12 hours', NOW()),
(8, 9, 8, 8, 5, 'Minimalist luxury at its finest', 'The oatmeal shade is timeless and pairs with almost anything in my capsule wardrobe.', true, true, NOW() - INTERVAL '6 hours', NOW()),
(9, 2, 9, 9, 5, 'Heirloom quality Tussar drape', 'The weight and fall of the saree is magnificent. Truly feels like an artisan treasure.', true, true, NOW() - INTERVAL '2 hours', NOW()),
(10, 3, 10, 10, 5, 'Cloud-like comfort', 'Cannot take this kaftan off on Sunday mornings. Softest mulmul ever.', true, false, NOW(), NOW())
ON CONFLICT (id) DO NOTHING;


-- 14. CONTACT MESSAGES & SUPPORT QUERIES (10 Records)
INSERT INTO contact_messages (id, name, email, phone, subject, message, admin_reply, status, created_at, updated_at) VALUES
(1, 'Pooja Sharma', 'pooja.sharma@example.com', '+91 99887 76655', 'Size guidance for Dawn Set', 'Hi, I am usually between sizes S and M in ethnic wear. Should I size up or down for this set?', 'Hello Pooja, our Dawn Set has a relaxed silhouette. We recommend selecting size S for a tailored fit.', 'resolved', NOW() - INTERVAL '3 days', NOW()),
(2, 'Vikram Mehta', 'vikram.mehta@example.com', '+91 91234 56780', 'Custom sleeve length inquiry', 'Do you offer custom sleeve lengths for the Indigo Overlayer jacket?', 'Hi Vikram, yes! We can customize sleeve length by +/- 2 inches. Please email us your order number after placing it.', 'resolved', NOW() - INTERVAL '2 days', NOW()),
(3, 'Nisha Aggarwal', 'nisha.a@example.com', '+91 98450 11223', 'Restock query for Saffron Kurta size L', 'When will the Marigold Studio Kurta in size L be back in stock?', NULL, 'new', NOW() - INTERVAL '1 days', NOW()),
(4, 'Arjun Pillai', 'arjun.p@example.com', '+91 97400 99887', 'International shipping to Singapore', 'Do you ship directly to Singapore and what are the delivery timelines?', 'Hello Arjun, yes we ship to Singapore via DHL Express within 5-7 business days.', 'resolved', NOW() - INTERVAL '18 hours', NOW()),
(5, 'Sangeeta Roy', 'sangeeta.roy@example.com', '+91 98310 44556', 'Bulk order for bridal party', 'We need 6 pieces of the Gulabi Silk Anarkali set for bridesmaids. Is there a group discount?', NULL, 'in_progress', NOW() - INTERVAL '14 hours', NOW()),
(6, 'Ritu Bhargava', 'ritu.b@example.com', '+91 99100 22334', 'Fabric swatch request', 'Can I receive a fabric swatch for the Midnight Tussar silk saree before ordering?', NULL, 'new', NOW() - INTERVAL '8 hours', NOW()),
(7, 'Deepak Chawla', 'deepak.c@example.com', '+91 98200 33445', 'Payment failed but amount deducted', 'My UPI payment deducted Rs. 3,622 but order shows pending. Please verify.', 'Dear Deepak, your payment was confirmed and order #ORD-2026-0003 is now processing.', 'resolved', NOW() - INTERVAL '4 hours', NOW()),
(8, 'Kavita Joshi', 'kavita.j@example.com', '+91 98711 66778', 'Washing instructions for Chanderi Angrakha', 'Can this be handwashed at home with mild detergent or does it require dry cleaning?', NULL, 'new', NOW() - INTERVAL '3 hours', NOW()),
(9, 'Tanvi Saxena', 'tanvi.s@example.com', '+91 98490 88990', 'Gift packaging & handwritten note request', 'I am buying this as an anniversary gift for my mother. Can you add a handwritten card?', 'Hello Tanvi, absolutely! We provide complimentary gift wrapping with a handwritten note.', 'resolved', NOW() - INTERVAL '2 hours', NOW()),
(10, 'Bhavna Kulkarni', 'bhavna.k@example.com', '+91 98220 55667', 'Exchange request for size M to L', 'Received my Dawn set today, fits lovely but want to exchange size M for L for extra comfort.', NULL, 'new', NOW() - INTERVAL '30 minutes', NOW())
ON CONFLICT (id) DO NOTHING;


-- 15. TESTIMONIALS (10 Records)
INSERT INTO testimonials (id, customer_name, rating, message, image_url, sort_order, is_active, created_at, updated_at) VALUES
(1, 'Meera K. (Mumbai)', 5, 'The kind of clothes that make getting dressed feel like a small ritual. Exceptional tailoring and comfort.', NULL, 1, true, NOW(), NOW()),
(2, 'Anika S. (Delhi)', 5, 'Beautifully made, easy to wear, and somehow looks even better after a long day of work.', NULL, 2, true, NOW(), NOW()),
(3, 'Rhea M. (Bengaluru)', 5, 'I wore the Dawn set to a wedding and then kept it in my weekly rotation. Timeless Indian wear.', NULL, 3, true, NOW(), NOW()),
(4, 'Sujata P. (Pune)', 5, 'The breathable mulmul lining is a lifesaver in Indian summers. Such thoughtful craftsmanship.', NULL, 4, true, NOW(), NOW()),
(5, 'Dr. Aruna V. (Chennai)', 5, 'Pure natural fabrics that respect your skin and the artisans who weave them. Rare to find this purity today.', NULL, 5, true, NOW(), NOW()),
(6, 'Tanya B. (Hyderabad)', 5, 'The fit is graceful and effortless without feeling restrictive. My go-to brand for festive gatherings.', NULL, 6, true, NOW(), NOW()),
(7, 'Geeta R. (Kolkata)', 5, 'The Tussar silk drape feels so rich yet featherlight. Received endless compliments.', NULL, 7, true, NOW(), NOW()),
(8, 'Pallavi N. (Jaipur)', 5, 'Honest tailoring and prompt customer support. A brand that truly cares about details.', NULL, 8, true, NOW(), NOW()),
(9, 'Radhika S. (Ahmedabad)', 5, 'The linen overlayer is the most versatile piece in my closet. Wears beautifully across seasons.', NULL, 9, true, NOW(), NOW()),
(10, 'Malini C. (Kochi)', 5, 'Delivery was fast, packaging was plastic-free and elegant, and the garment exceeded expectations.', NULL, 10, true, NOW(), NOW())
ON CONFLICT (id) DO NOTHING;


-- 16. BANNERS (10 Records)
INSERT INTO banners (id, title, subtitle, image_url, button_text, button_url, position, is_active, created_at, updated_at) VALUES
(1, 'Modern Indian Craftsmanship', 'Textiles that breathe, move, and soften with time.', 'https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=1400&q=85', 'Explore Current Edit', '/products', 'home_hero', true, NOW(), NOW()),
(2, 'The Festive 2026 Capsule', 'Subtle zari borders, raw silks, and royal Angrakha cuts.', 'https://images.unsplash.com/photo-1609357605129-26f69add5d6e?auto=format&fit=crop&w=1400&q=85', 'Shop Festive Edit', '/collections', 'home_banner', true, NOW(), NOW()),
(3, 'Considered Everyday Wear', 'Coordinated sets and handspun khadi tunics for all-day living.', 'https://images.unsplash.com/photo-1583391733956-6c78276477e2?auto=format&fit=crop&w=1400&q=85', 'Discover Staples', '/products?category_id=4', 'home_banner', true, NOW(), NOW()),
(4, 'Soft Tailoring & Layers', 'Unstructured linen jackets and lightweight coats.', 'https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?auto=format&fit=crop&w=1400&q=85', 'Shop Tailoring', '/products?category_id=2', 'catalog_header', true, NOW(), NOW()),
(5, 'Complimentary Express Shipping', 'On all orders above Rs. 2,500 across India.', 'https://images.unsplash.com/photo-1550614000-4b9519e0927e?auto=format&fit=crop&w=1400&q=85', 'Learn More', '/about', 'top_announcement', true, NOW(), NOW()),
(6, 'Pure Botanical Dyes', 'Ethically extracted saffron, indigo, and madder root colors.', 'https://images.unsplash.com/photo-1617627143750-d86bc21e42bb?auto=format&fit=crop&w=1400&q=85', 'Read Our Story', '/about', 'story_banner', true, NOW(), NOW()),
(7, 'Handloom Heritage Sarees', 'Woven in remote artisanal clusters across Chanderi & Varanasi.', 'https://images.unsplash.com/photo-1609357605129-26f69add5d6e?auto=format&fit=crop&w=1400&q=85', 'Explore Sarees', '/products?category_id=5', 'category_hero', true, NOW(), NOW()),
(8, 'First Order Welcome Offer', 'Enjoy 15% off your first purchase with code FIRSTLIGHT.', 'https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=1400&q=85', 'Shop Now', '/products', 'popup_offer', true, NOW(), NOW()),
(9, 'Summer In Jaipur', 'Breathable hand block-printed mulmul kurtas.', 'https://images.unsplash.com/photo-1583391733956-6c78276477e2?auto=format&fit=crop&w=1400&q=85', 'View Collection', '/collections', 'collection_spotlight', true, NOW(), NOW()),
(10, 'Join The Circle', 'Subscribe for private access to small-batch launches.', 'https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?auto=format&fit=crop&w=1400&q=85', 'Sign Up', '/register', 'footer_banner', true, NOW(), NOW())
ON CONFLICT (id) DO NOTHING;

-- Admin: admin@friendsbrand.com / admin123456
-- Customer: customer@example.com / customer123456
-- Staff : staff@friendsbrand.com / password123