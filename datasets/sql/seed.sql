-- Seed data for roles
INSERT INTO roles (name, description, permissions) VALUES
('admin', 'Full system access', '["read","write","delete","manage_users","manage_roles","view_audit","manage_documents"]'),
('hr', 'Human Resources department', '["read","write","view_hr_docs","view_employee_data"]'),
('finance', 'Finance department', '["read","write","view_finance_docs","view_invoices","view_reports"]'),
('engineering', 'Engineering department', '["read","write","view_engineering_docs","view_alerts","view_deployments"]'),
('compliance', 'Compliance department', '["read","write","view_compliance_docs","view_audit","view_reports"]');

-- Seed users (password is 'password123' hashed with bcrypt)
INSERT INTO users (username, email, hashed_password, full_name, department, role) VALUES
('admin', 'admin@acmecorp.com', '$2b$12$LJ3m4ys3Lk0TSwHjmz0r7.FxOq4MzfPq5y6u3K1GKhR9vD0B8KWXS', 'System Admin', 'Admin', 'admin'),
('sarah.johnson', 'sarah.johnson@acmecorp.com', '$2b$12$LJ3m4ys3Lk0TSwHjmz0r7.FxOq4MzfPq5y6u3K1GKhR9vD0B8KWXS', 'Sarah Johnson', 'HR', 'hr'),
('michael.chen', 'michael.chen@acmecorp.com', '$2b$12$LJ3m4ys3Lk0TSwHjmz0r7.FxOq4MzfPq5y6u3K1GKhR9vD0B8KWXS', 'Michael Chen', 'Engineering', 'engineering'),
('emily.rodriguez', 'emily.rodriguez@acmecorp.com', '$2b$12$LJ3m4ys3Lk0TSwHjmz0r7.FxOq4MzfPq5y6u3K1GKhR9vD0B8KWXS', 'Emily Rodriguez', 'Finance', 'finance'),
('robert.garcia', 'robert.garcia@acmecorp.com', '$2b$12$LJ3m4ys3Lk0TSwHjmz0r7.FxOq4MzfPq5y6u3K1GKhR9vD0B8KWXS', 'Robert Garcia', 'Compliance', 'compliance'),
('james.wilson', 'james.wilson@acmecorp.com', '$2b$12$LJ3m4ys3Lk0TSwHjmz0r7.FxOq4MzfPq5y6u3K1GKhR9vD0B8KWXS', 'James Wilson', 'Engineering', 'engineering');
