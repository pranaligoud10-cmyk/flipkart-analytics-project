-- Q1: Total number of product listings and average customer rating
SELECT COUNT(*) AS total_listings,
       ROUND(AVG(rating), 2) AS avg_rating
FROM flipkart_other_products;

-- Q2: Minimum, maximum and average retail price
SELECT MIN(retail_price) AS min_price,
       MAX(retail_price) AS max_price,
       ROUND(AVG(retail_price), 2) AS avg_price
FROM flipkart_other_products;

-- Q3: Minimum, maximum and average calculated discount percentage
SELECT MIN(discount_percentage) AS min_discount,
       MAX(discount_percentage) AS max_discount,
       ROUND(AVG(discount_percentage), 2) AS avg_discount
FROM flipkart_other_products;

-- Q4: Products with a discount percentage greater than 30%
SELECT product_id, product_name, category, brand,
       retail_price, discount_price, discount_percentage
FROM flipkart_other_products
WHERE discount_percentage > 30
ORDER BY discount_percentage DESC;

-- Q5: Products with a customer rating of 4.0 or higher
SELECT product_id, product_name, category, brand, rating, num_reviews
FROM flipkart_other_products
WHERE rating >= 4.0
ORDER BY rating DESC;

-- Q6: Number of product listings in each category and sub-category
SELECT category, sub_category, COUNT(*) AS total_listings
FROM flipkart_other_products
GROUP BY category, sub_category
ORDER BY total_listings DESC;

-- Q7: Average calculated discount percentage for each category
SELECT category, ROUND(AVG(discount_percentage), 2) AS avg_discount_pct
FROM flipkart_other_products
GROUP BY category
ORDER BY avg_discount_pct DESC;

-- Q8: Categories having more than 100 product listings
SELECT category, COUNT(*) AS total_listings
FROM flipkart_other_products
GROUP BY category
HAVING COUNT(*) > 100;

-- Q9: Brands having more than 10 product listings
SELECT brand, COUNT(*) AS total_listings
FROM flipkart_other_products
GROUP BY brand
HAVING COUNT(*) > 10
ORDER BY total_listings DESC;

-- Q10: Top 10 products with the highest calculated discount percentage
SELECT product_id, product_name, category, brand,
       retail_price, discount_price, discount_percentage
FROM flipkart_other_products
ORDER BY discount_percentage DESC
LIMIT 10;

-- Q11: Compare sellers by average product rating and total customer review count
SELECT seller_name,
       ROUND(AVG(rating), 2) AS avg_rating,
       SUM(num_reviews) AS total_reviews
FROM seller_performance
GROUP BY seller_name
ORDER BY avg_rating DESC;

-- Q12: Sellers whose listed products have more than 10,000 customer reviews in total
SELECT seller_name,
       SUM(num_reviews) AS total_reviews
FROM seller_performance
GROUP BY seller_name
HAVING SUM(num_reviews) > 10000
ORDER BY total_reviews DESC;

-- Q13: Products whose discount price is higher than the average discount price (subquery)
SELECT product_id, product_name, category, brand, discount_price
FROM flipkart_other_products
WHERE discount_price > (SELECT AVG(discount_price) FROM flipkart_other_products)
ORDER BY discount_price DESC;

-- Q14: Combine records from all three tables using UNION ALL
SELECT product_id, product_name, category, sub_category, brand,
       retail_price, discount_price, discount_percentage,
       rating, num_reviews, seller_name, stock_status,
       'flipkart_other_products' AS source_table
FROM flipkart_other_products

UNION ALL

SELECT product_id, product_name, category, sub_category, brand,
       retail_price, discount_price, discount_percentage,
       rating, num_reviews, NULL, NULL,
       'category_catalog'
FROM category_catalog

UNION ALL

SELECT product_id, product_name, NULL, NULL, NULL,
       NULL, NULL, NULL,
       rating, num_reviews, seller_name, stock_status,
       'seller_performance'
FROM seller_performance;

SELECT source_table, COUNT(*) AS total_rows
FROM (
    SELECT 'flipkart_other_products' AS source_table FROM flipkart_other_products
    UNION ALL
    SELECT 'category_catalog' FROM category_catalog
    UNION ALL
    SELECT 'seller_performance' FROM seller_performance
) AS combined
GROUP BY source_table;

-- Q15 (part 1): Seller summary view
CREATE OR REPLACE VIEW seller_summary AS
SELECT seller_name,
       ROUND(AVG(rating), 2) AS seller_avg_rating,
       SUM(num_reviews) AS seller_total_reviews
FROM seller_performance
GROUP BY seller_name;
