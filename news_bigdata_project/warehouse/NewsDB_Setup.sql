-- =============================================
-- NEWS DATA WAREHOUSE - SQL SERVER SETUP
-- Database: NewsDW
-- =============================================

-- Drop database if it exists (optional)
-- DROP DATABASE IF EXISTS NewsDW;
-- GO

-- Create database
CREATE DATABASE NewsDW;
GO

-- Use the new database
USE NewsDW;
GO

-- =============================================
-- Create Articles Table
-- =============================================

CREATE TABLE Articles (
    id INT PRIMARY KEY IDENTITY(1,1),
    title NVARCHAR(MAX) NOT NULL,
    author NVARCHAR(200),
    category NVARCHAR(100),
    content NVARCHAR(MAX),
    publication_date DATETIME,
    url NVARCHAR(MAX),
    source NVARCHAR(100),
    created_at DATETIME DEFAULT GETDATE(),
    updated_at DATETIME DEFAULT GETDATE()
);

-- =============================================
-- Create Indexes
-- =============================================

-- Index on source and publication_date for better query performance
CREATE INDEX idx_source_date 
ON Articles(source, publication_date);
GO

-- Index on category for filtering
CREATE INDEX idx_category 
ON Articles(category);
GO

-- Index on publication_date for time-based queries
CREATE INDEX idx_publication_date 
ON Articles(publication_date);
GO

-- =============================================
-- Create Views
-- =============================================

-- View: Articles by Source
CREATE VIEW v_articles_by_source AS
SELECT 
    source,
    COUNT(*) as article_count,
    MAX(publication_date) as last_article_date
FROM Articles
GROUP BY source;
GO

-- View: Articles by Category
CREATE VIEW v_articles_by_category AS
SELECT 
    category,
    COUNT(*) as article_count,
    COUNT(DISTINCT source) as source_count
FROM Articles
WHERE category IS NOT NULL AND category != ''
GROUP BY category;
GO

-- View: Articles Timeline
CREATE VIEW v_articles_timeline AS
SELECT 
    CAST(publication_date AS DATE) as publication_date,
    COUNT(*) as article_count,
    COUNT(DISTINCT source) as unique_sources
FROM Articles
WHERE publication_date IS NOT NULL
GROUP BY CAST(publication_date AS DATE);
GO

-- =============================================
-- Create Stored Procedures
-- =============================================

-- Procedure: Get Articles by Source
CREATE PROCEDURE sp_get_articles_by_source
    @source NVARCHAR(100) = NULL
AS
BEGIN
    SELECT 
        id,
        title,
        author,
        category,
        publication_date,
        url,
        source
    FROM Articles
    WHERE (@source IS NULL OR source = @source)
    ORDER BY publication_date DESC;
END;
GO

-- Procedure: Get Articles by Category
CREATE PROCEDURE sp_get_articles_by_category
    @category NVARCHAR(100) = NULL
AS
BEGIN
    SELECT 
        id,
        title,
        author,
        category,
        publication_date,
        url,
        source
    FROM Articles
    WHERE (@category IS NULL OR category = @category)
    ORDER BY publication_date DESC;
END;
GO

-- Procedure: Get Top Authors
CREATE PROCEDURE sp_get_top_authors
    @limit INT = 10
AS
BEGIN
    SELECT TOP (@limit)
        author,
        COUNT(*) as article_count,
        COUNT(DISTINCT source) as sources
    FROM Articles
    WHERE author IS NOT NULL AND author != ''
    GROUP BY author
    ORDER BY article_count DESC;
END;
GO

-- =============================================
-- Insert Sample Data
-- =============================================

INSERT INTO Articles (title, author, category, content, publication_date, url, source)
VALUES 
(
    'Breaking: Market Rally Continues',
    'John Doe',
    'Business',
    'Markets reached new highs today as investor sentiment improves...',
    '2026-05-11',
    'https://www.cnn.com/article1',
    'CNN'
),
(
    'Technology: AI Advances Rapidly',
    'Jane Smith',
    'Technology',
    'New AI models show promise in various applications...',
    '2026-05-11',
    'https://www.hespress.com/article2',
    'Hespress'
),
(
    'Sports: Championship Game Tomorrow',
    'Mike Johnson',
    'Sports',
    'Teams prepare for final match in the championship series...',
    '2026-05-10',
    'https://www.cnn.com/article3',
    'CNN'
);

-- =============================================
-- Verification Queries
-- =============================================

-- Check database structure
SELECT 'Total Articles' as metric, COUNT(*) as value FROM Articles
UNION ALL
SELECT 'Unique Sources', COUNT(DISTINCT source) FROM Articles
UNION ALL
SELECT 'Unique Categories', COUNT(DISTINCT category) FROM Articles
UNION ALL
SELECT 'Unique Authors', COUNT(DISTINCT author) FROM Articles;

-- =============================================
-- Summary
-- =============================================
-- Database: NewsDW
-- Tables: Articles
-- Views: v_articles_by_source, v_articles_by_category, v_articles_timeline
-- Procedures: sp_get_articles_by_source, sp_get_articles_by_category, sp_get_top_authors
-- Status: Ready for data loading
-- =============================================
