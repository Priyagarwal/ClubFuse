BEGIN TRANSACTION;

-- Create temporary table with IDENTITY
CREATE TABLE dbo.Tmp_Certificates
(
    certificate_id int NOT NULL IDENTITY (1, 1),
    student_id varchar(50) NULL,
    event_id int NULL,
    certificate_url varchar(255) NULL,
    issued_date date NULL
);

-- Copy data over, ignoring the old certificate_id so auto-generation kicks in
IF EXISTS(SELECT * FROM dbo.Certificates)
    INSERT INTO dbo.Tmp_Certificates (student_id, event_id, certificate_url, issued_date)
    SELECT student_id, event_id, certificate_url, issued_date FROM dbo.Certificates WITH (HOLDLOCK TABLOCKX);

-- Drop old table
DROP TABLE dbo.Certificates;

-- Rename temp table
EXECUTE sp_rename N'dbo.Tmp_Certificates', N'Certificates', 'OBJECT';

-- Add primary key
ALTER TABLE dbo.Certificates ADD CONSTRAINT PK_Certificates PRIMARY KEY CLUSTERED (certificate_id);

COMMIT;
