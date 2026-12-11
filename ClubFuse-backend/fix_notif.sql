DROP TABLE Notifications;
CREATE TABLE Notifications (
    id INT IDENTITY(1,1) PRIMARY KEY,
    student_id NVARCHAR(50),
    message NVARCHAR(MAX),
    read_status NVARCHAR(20) DEFAULT 'unread',
    sent_time DATETIME DEFAULT GETDATE()
);
