/*
    School League database - version 1
    SQL Server

    Run this ONCE on a fresh database (SSMS: File > Open > File, then Execute).
    To start over, delete the SchoolLeagueDb database in SSMS and run it again.

    Rules built into this design:
    - Fixtures are generated as drafts (IsPublished = 0). The admin publishes them.
    - A coach submits a score -> ResultStatus = 'Pending'.
    - The admin approves it -> ResultStatus = 'Approved'. Only approved scores count.
    - The league table is NOT stored. It is calculated by the view dbo.vw_Standings.
*/

IF DB_ID(N'SchoolLeagueDb') IS NULL
    CREATE DATABASE [SchoolLeagueDb];
GO

USE [SchoolLeagueDb];
GO

/* ---------- Teams (schools) ---------- */
CREATE TABLE dbo.Teams (
    TeamId     INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Teams PRIMARY KEY,
    Name       NVARCHAR(100)     NOT NULL CONSTRAINT UQ_Teams_Name UNIQUE,
    CreatedAt  DATETIME2         NOT NULL CONSTRAINT DF_Teams_CreatedAt DEFAULT SYSUTCDATETIME()
);
GO

/* ---------- Users (Admin or Coach) ----------
   PasswordHash stores a BCrypt hash, never the real password.
   A Coach must belong to a team. An Admin has no team. */
CREATE TABLE dbo.Users (
    UserId        INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Users PRIMARY KEY,
    Email         NVARCHAR(256)     NOT NULL CONSTRAINT UQ_Users_Email UNIQUE,
    PasswordHash  NVARCHAR(255)     NOT NULL,
    Role          NVARCHAR(20)      NOT NULL CONSTRAINT CK_Users_Role CHECK (Role IN (N'Admin', N'Coach')),
    TeamId        INT               NULL CONSTRAINT FK_Users_Teams REFERENCES dbo.Teams(TeamId),
    IsActive      BIT               NOT NULL CONSTRAINT DF_Users_IsActive DEFAULT 1,
    CreatedAt     DATETIME2         NOT NULL CONSTRAINT DF_Users_CreatedAt DEFAULT SYSUTCDATETIME(),
    CONSTRAINT CK_Users_CoachHasTeam CHECK (Role = N'Admin' OR TeamId IS NOT NULL)
);
GO

/* ---------- Seasons ---------- */
CREATE TABLE dbo.Seasons (
    SeasonId   INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Seasons PRIMARY KEY,
    Name       NVARCHAR(100)     NOT NULL CONSTRAINT UQ_Seasons_Name UNIQUE,
    StartDate  DATE              NOT NULL,
    EndDate    DATE              NULL,
    IsActive   BIT               NOT NULL CONSTRAINT DF_Seasons_IsActive DEFAULT 1,
    CreatedAt  DATETIME2         NOT NULL CONSTRAINT DF_Seasons_CreatedAt DEFAULT SYSUTCDATETIME()
);
GO

/* ---------- Which teams play in which season ---------- */
CREATE TABLE dbo.SeasonTeams (
    SeasonId  INT NOT NULL CONSTRAINT FK_SeasonTeams_Seasons REFERENCES dbo.Seasons(SeasonId),
    TeamId    INT NOT NULL CONSTRAINT FK_SeasonTeams_Teams   REFERENCES dbo.Teams(TeamId),
    CONSTRAINT PK_SeasonTeams PRIMARY KEY (SeasonId, TeamId)
);
GO

/* ---------- Fixtures (the match and its result in one row) ----------
   IsPublished:  0 = draft (admin only), 1 = visible on the website
   ResultStatus: None -> Pending (coach submitted) -> Approved or Rejected (admin)
   The unique pairing means each team is home to each opponent once per season
   (double round-robin: home and away). Deleting a team that still has fixtures is
   blocked by the foreign keys, so the code decides what happens to its fixtures. */
CREATE TABLE dbo.Fixtures (
    FixtureId          INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Fixtures PRIMARY KEY,
    SeasonId           INT           NOT NULL CONSTRAINT FK_Fixtures_Seasons  REFERENCES dbo.Seasons(SeasonId),
    Round              INT           NOT NULL CONSTRAINT CK_Fixtures_Round CHECK (Round > 0),
    HomeTeamId         INT           NOT NULL CONSTRAINT FK_Fixtures_HomeTeam REFERENCES dbo.Teams(TeamId),
    AwayTeamId         INT           NOT NULL CONSTRAINT FK_Fixtures_AwayTeam REFERENCES dbo.Teams(TeamId),
    MatchDate          DATETIME2     NULL,
    Venue              NVARCHAR(150) NULL,
    IsPublished        BIT           NOT NULL CONSTRAINT DF_Fixtures_IsPublished DEFAULT 0,
    HomeScore          INT           NULL,
    AwayScore          INT           NULL,
    ResultStatus       NVARCHAR(20)  NOT NULL CONSTRAINT DF_Fixtures_ResultStatus DEFAULT N'None'
                       CONSTRAINT CK_Fixtures_ResultStatus CHECK (ResultStatus IN (N'None', N'Pending', N'Approved', N'Rejected')),
    SubmittedByUserId  INT           NULL CONSTRAINT FK_Fixtures_SubmittedBy REFERENCES dbo.Users(UserId),
    SubmittedAt        DATETIME2     NULL,
    ReviewedByUserId   INT           NULL CONSTRAINT FK_Fixtures_ReviewedBy  REFERENCES dbo.Users(UserId),
    ReviewedAt         DATETIME2     NULL,
    Note               NVARCHAR(500) NULL,
    RejectionReason    NVARCHAR(500) NULL,
    CreatedAt          DATETIME2     NOT NULL CONSTRAINT DF_Fixtures_CreatedAt DEFAULT SYSUTCDATETIME(),
    CONSTRAINT CK_Fixtures_DifferentTeams CHECK (HomeTeamId <> AwayTeamId),
    CONSTRAINT CK_Fixtures_Scores CHECK (
        (HomeScore IS NULL AND AwayScore IS NULL)
        OR (HomeScore IS NOT NULL AND AwayScore IS NOT NULL AND HomeScore >= 0 AND AwayScore >= 0)
    ),
    CONSTRAINT UQ_Fixtures_Pairing UNIQUE (SeasonId, HomeTeamId, AwayTeamId)
);
GO

CREATE INDEX IX_Fixtures_Season_Round ON dbo.Fixtures (SeasonId, Round);
CREATE INDEX IX_Fixtures_ResultStatus ON dbo.Fixtures (ResultStatus) INCLUDE (SeasonId);
GO

/* ---------- League table (calculated, never stored) ----------
   Only published fixtures with approved results count.
   Points: 3 for a win, 1 for a draw, 0 for a loss (assumed - confirm with the league admin).
   Sort it when you query it, for example:

   SELECT * FROM dbo.vw_Standings
   WHERE SeasonId = 1
   ORDER BY Points DESC, GoalDifference DESC, GoalsFor DESC, TeamName;
*/
CREATE VIEW dbo.vw_Standings AS
WITH Results AS (
    SELECT SeasonId, HomeTeamId AS TeamId, HomeScore AS GoalsFor, AwayScore AS GoalsAgainst
    FROM dbo.Fixtures
    WHERE IsPublished = 1 AND ResultStatus = N'Approved'
    UNION ALL
    SELECT SeasonId, AwayTeamId AS TeamId, AwayScore AS GoalsFor, HomeScore AS GoalsAgainst
    FROM dbo.Fixtures
    WHERE IsPublished = 1 AND ResultStatus = N'Approved'
),
Totals AS (
    SELECT
        st.SeasonId,
        st.TeamId,
        t.Name AS TeamName,
        COUNT(r.TeamId) AS Played,
        COALESCE(SUM(CASE WHEN r.GoalsFor >  r.GoalsAgainst THEN 1 ELSE 0 END), 0) AS Won,
        COALESCE(SUM(CASE WHEN r.GoalsFor =  r.GoalsAgainst THEN 1 ELSE 0 END), 0) AS Drawn,
        COALESCE(SUM(CASE WHEN r.GoalsFor <  r.GoalsAgainst THEN 1 ELSE 0 END), 0) AS Lost,
        COALESCE(SUM(r.GoalsFor), 0)     AS GoalsFor,
        COALESCE(SUM(r.GoalsAgainst), 0) AS GoalsAgainst
    FROM dbo.SeasonTeams st
    JOIN dbo.Teams t ON t.TeamId = st.TeamId
    LEFT JOIN Results r ON r.SeasonId = st.SeasonId AND r.TeamId = st.TeamId
    GROUP BY st.SeasonId, st.TeamId, t.Name
)
SELECT
    SeasonId, TeamId, TeamName,
    Played, Won, Drawn, Lost,
    GoalsFor, GoalsAgainst,
    GoalsFor - GoalsAgainst AS GoalDifference,
    Won * 3 + Drawn         AS Points
FROM Totals;
GO
