-- SQL Server Database Initialization Script
-- This script runs when the SQL Server container starts

USE master;
GO

-- Create database if it doesn't exist
IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = 'JobMarketDW')
BEGIN
    CREATE DATABASE JobMarketDW;
    PRINT 'Database JobMarketDW created successfully';
END
ELSE
BEGIN
    PRINT 'Database JobMarketDW already exists';
END
GO

USE JobMarketDW;
GO

-- Create Jobs table
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Jobs' AND xtype='U')
BEGIN
    CREATE TABLE Jobs (
        id INT PRIMARY KEY IDENTITY(1,1),
        title NVARCHAR(MAX) NOT NULL,
        company NVARCHAR(255) NOT NULL,
        location NVARCHAR(255),
        salary NVARCHAR(100),
        contract_type NVARCHAR(100) NOT NULL DEFAULT 'CDI',
        skills NVARCHAR(MAX),
        skills_extracted NVARCHAR(MAX),
        top_keywords NVARCHAR(MAX),
        language NVARCHAR(10) DEFAULT 'unknown',
        publication_date DATETIME,
        description NVARCHAR(MAX),
        source NVARCHAR(100) NOT NULL,
        url NVARCHAR(MAX) NOT NULL,
        processed_date DATETIME DEFAULT GETDATE(),
        data_quality_score NVARCHAR(20) DEFAULT 'High'
    );

    PRINT 'Jobs table created successfully';
END
ELSE
BEGIN
    PRINT 'Jobs table already exists';
END
GO

-- Create indexes for better performance
IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'IX_Jobs_Source')
BEGIN
    CREATE INDEX IX_Jobs_Source ON Jobs(source);
    PRINT 'Index IX_Jobs_Source created';
END

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'IX_Jobs_Company')
BEGIN
    CREATE INDEX IX_Jobs_Company ON Jobs(company);
    PRINT 'Index IX_Jobs_Company created';
END

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'IX_Jobs_PublicationDate')
BEGIN
    CREATE INDEX IX_Jobs_PublicationDate ON Jobs(publication_date);
    PRINT 'Index IX_Jobs_PublicationDate created';
END

-- Create analytics views
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='vw_JobsBySource' AND xtype='V')
BEGIN
    EXEC('
    CREATE VIEW vw_JobsBySource AS
    SELECT
        source,
        COUNT(*) as total_jobs,
        COUNT(DISTINCT company) as unique_companies,
        COUNT(DISTINCT location) as unique_locations
    FROM Jobs
    GROUP BY source
    ');
    PRINT 'View vw_JobsBySource created';
END

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='vw_TopCompanies' AND xtype='V')
BEGIN
    EXEC('
    CREATE VIEW vw_TopCompanies AS
    SELECT TOP 20
        company,
        COUNT(*) as job_count,
        STRING_AGG(DISTINCT source, '', '') as sources
    FROM Jobs
    GROUP BY company
    ORDER BY job_count DESC
    ');
    PRINT 'View vw_TopCompanies created';
END

PRINT 'Database initialization completed successfully';
GO