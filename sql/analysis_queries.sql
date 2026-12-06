-- Biznes sualı: Ümumi satış gəliri, qaytarılmalardan sonrakı xalis gəlir və qaytarılma faizi nə qədərdir?
SELECT
    SUM(Total_Amount_AZN) AS Gross_Revenue_AZN,
    SUM(CASE WHEN Is_Returned = 'Yes' THEN Total_Amount_AZN ELSE 0 END) AS Return_Loss_AZN,
    SUM(CASE WHEN Is_Returned = 'No' THEN Total_Amount_AZN ELSE 0 END) AS Net_Revenue_AZN,
    ROUND(100 * SUM(CASE WHEN Is_Returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS Return_Rate_Pct
FROM electronics_sales_returns;

-- Biznes sualı: Hər filial və məhsul kateqoriyası üzrə qaytarılma faizi necə dəyişir?
SELECT
    Branch,
    Product_Category,
    COUNT(*) AS Transaction_Count,
    SUM(CASE WHEN Is_Returned = 'Yes' THEN 1 ELSE 0 END) AS Return_Count,
    ROUND(100 * SUM(CASE WHEN Is_Returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS Return_Rate_Pct
FROM electronics_sales_returns
GROUP BY Branch, Product_Category
ORDER BY Return_Rate_Pct DESC, Branch, Product_Category;

-- Biznes sualı: Qaytarılmaların əsas səbəbləri hansılardır və hər səbəb üzrə maliyyə itkisi nə qədərdir?
SELECT
    Return_Reason,
    COUNT(*) AS Return_Count,
    SUM(Total_Amount_AZN) AS Financial_Loss_AZN
FROM electronics_sales_returns
WHERE Is_Returned = 'Yes'
GROUP BY Return_Reason
ORDER BY Financial_Loss_AZN DESC;

-- Biznes sualı: Aylıq satış və qaytarılma göstəriciləri əvvəlki aya nəzərən necə dəyişir?
WITH Monthly_Results AS (
    SELECT
        TRUNC(Order_Date, 'MM') AS Sales_Month,
        SUM(Total_Amount_AZN) AS Gross_Revenue_AZN,
        SUM(CASE WHEN Is_Returned = 'Yes' THEN Total_Amount_AZN ELSE 0 END) AS Return_Loss_AZN,
        SUM(CASE WHEN Is_Returned = 'Yes' THEN 1 ELSE 0 END) AS Return_Count
    FROM electronics_sales_returns
    GROUP BY TRUNC(Order_Date, 'MM')
)
SELECT
    Sales_Month,
    Gross_Revenue_AZN,
    Return_Loss_AZN,
    Return_Count,
    LAG(Gross_Revenue_AZN) OVER (ORDER BY Sales_Month) AS Previous_Month_Revenue_AZN,
    Gross_Revenue_AZN - LAG(Gross_Revenue_AZN) OVER (ORDER BY Sales_Month) AS Revenue_Change_AZN,
    LAG(Return_Count) OVER (ORDER BY Sales_Month) AS Previous_Month_Return_Count,
    Return_Count - LAG(Return_Count) OVER (ORDER BY Sales_Month) AS Return_Count_Change
FROM Monthly_Results
ORDER BY Sales_Month;

-- Biznes sualı: Qaytarılma faizi 15%-dən yüksək olan kateqoriyalar və brendlər hansılardır?
SELECT
    Risk_Level,
    Product_Name,
    Transaction_Count,
    Return_Count,
    Return_Rate_Pct
FROM (
    SELECT
        'Category' AS Risk_Level,
        Product_Category AS Product_Name,
        COUNT(*) AS Transaction_Count,
        SUM(CASE WHEN Is_Returned = 'Yes' THEN 1 ELSE 0 END) AS Return_Count,
        ROUND(100 * SUM(CASE WHEN Is_Returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS Return_Rate_Pct
    FROM electronics_sales_returns
    GROUP BY Product_Category
    UNION ALL
    SELECT
        'Brand' AS Risk_Level,
        Brand AS Product_Name,
        COUNT(*) AS Transaction_Count,
        SUM(CASE WHEN Is_Returned = 'Yes' THEN 1 ELSE 0 END) AS Return_Count,
        ROUND(100 * SUM(CASE WHEN Is_Returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS Return_Rate_Pct
    FROM electronics_sales_returns
    GROUP BY Brand
)
WHERE Return_Rate_Pct > 15
ORDER BY Return_Rate_Pct DESC, Risk_Level, Product_Name;
