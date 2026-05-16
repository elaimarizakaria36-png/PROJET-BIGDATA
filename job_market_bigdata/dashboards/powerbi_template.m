// Power BI Template - Job Market Analytics
// Import this M query into Power BI to connect to SQL Server database

// SQL Server Connection Parameters
let
    // Update these parameters according to your environment
    ServerName = "localhost",  // or your SQL Server container name
    DatabaseName = "JobMarketDW",
    Username = "sa",
    Password = "YourStrong!Passw0rd2024!",

    // SQL Query to get all jobs data
    SqlQuery = "
        SELECT
            id,
            title,
            company,
            location,
            salary,
            contract_type,
            skills,
            skills_extracted,
            top_keywords,
            language,
            publication_date,
            source,
            processed_date,
            data_quality_score
        FROM Jobs
        ORDER BY publication_date DESC
    ",

    // Connect to SQL Server
    Source = Sql.Database(ServerName, DatabaseName, [Query=SqlQuery, UserName=Username, Password=Password]),

    // Data type conversions
    #"Changed Type" = Table.TransformColumnTypes(Source, {
        {"id", Int64.Type},
        {"title", type text},
        {"company", type text},
        {"location", type text},
        {"salary", type text},
        {"contract_type", type text},
        {"skills", type text},
        {"skills_extracted", type text},
        {"top_keywords", type text},
        {"language", type text},
        {"publication_date", type datetime},
        {"source", type text},
        {"processed_date", type datetime},
        {"data_quality_score", type text}
    }),

    // Add calculated columns
    #"Added Year" = Table.AddColumn(#"Changed Type", "Year", each Date.Year([publication_date]), Int64.Type),
    #"Added Month" = Table.AddColumn(#"Added Year", "Month", each Date.Month([publication_date]), Int64.Type),
    #"Added Month Name" = Table.AddColumn(#"Added Month", "Month Name", each Date.MonthName([publication_date]), type text),
    #"Added Week" = Table.AddColumn(#"Added Month Name", "Week", each Date.WeekOfYear([publication_date]), Int64.Type),
    #"Added Day of Week" = Table.AddColumn(#"Added Week", "Day of Week", each Date.DayOfWeek([publication_date]), Int64.Type),
    #"Added Day Name" = Table.AddColumn(#"Added Day of Week", "Day Name", each Date.DayOfWeekName([publication_date]), type text),

    // Clean location data
    #"Cleaned Location" = Table.TransformColumns(#"Added Day Name", {{"location", Text.Trim, type text}}),

    // Extract skills as list (if stored as JSON or comma-separated)
    #"Extracted Skills" = Table.AddColumn(#"Cleaned Location", "Skills List",
        each if [skills_extracted] <> null and [skills_extracted] <> "" then
            let
                skillsText = Text.Replace([skills_extracted], "[", ""),
                skillsText2 = Text.Replace(skillsText, "]", ""),
                skillsText3 = Text.Replace(skillsText2, """", ""),
                skillsList = Text.Split(skillsText3, ",")
            in
                List.Transform(skillsList, each Text.Trim(_))
        else
            {}
    ),

    // Add skills count
    #"Added Skills Count" = Table.AddColumn(#"Extracted Skills", "Skills Count", each List.Count([Skills List]), Int64.Type)
in
    #"Added Skills Count"

// Usage Instructions:
// 1. Open Power BI Desktop
// 2. Go to "Get Data" > "Blank Query"
// 3. Open Advanced Editor
// 4. Replace the entire query with this code
// 5. Update the ServerName, DatabaseName, Username, and Password parameters
// 6. Click "Done" and "Close & Apply"
// 7. Create your visualizations using the loaded data