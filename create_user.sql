CREATE USER 'dashboard_user'@'%' IDENTIFIED BY 'your_password';
GRANT SELECT ON n8n_logs.* TO 'dashboard_user'@'%';
FLUSH PRIVILEGES;
