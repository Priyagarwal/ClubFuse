-- Populate Departments
INSERT INTO Department (dept_name) VALUES 
('Computer Science'),
('Information Technology'),
('Electronics and Communication'),
('Electrical Engineering'),
('Mechanical Engineering'),
('Civil Engineering'),
('Biotechnology'),
('Chemical Engineering'),
('Mechatronics'),
('Artificial Intelligence and Data Science');

-- Create ClubFollowers if not exists
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='ClubFollowers' and xtype='U')
BEGIN
    CREATE TABLE ClubFollowers (
        id INT IDENTITY(1,1) PRIMARY KEY,
        club_id INT,
        student_id NVARCHAR(50)
    );
END
