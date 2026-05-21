USE community_issue_reporting;

INSERT INTO categories (name, description) VALUES
('Road damage', 'Potholes, broken pavements, blocked roads, and damaged bridges.'),
('Garbage collection', 'Missed collection, illegal dumping, and overflowing bins.'),
('Water problems', 'Leaks, shortages, broken pipes, and contamination reports.'),
('Electricity faults', 'Power faults, damaged poles, and exposed wires.'),
('Security concerns', 'Unsafe areas, vandalism, and public safety incidents.'),
('Street light failures', 'Broken, dim, or missing street lights.'),
('Environmental issues', 'Drainage, pollution, flooding, and tree hazards.');

INSERT INTO departments (name, contact_email, contact_phone, description) VALUES
('Roads and Infrastructure', 'roads@city.gov', '+256700000001', 'Handles roads, bridges, and drainage infrastructure.'),
('Sanitation Department', 'sanitation@city.gov', '+256700000002', 'Handles garbage and public sanitation.'),
('Water Services', 'water@city.gov', '+256700000003', 'Handles water supply and pipe network issues.'),
('Electrical Maintenance', 'electricity@city.gov', '+256700000004', 'Handles electricity and street lighting concerns.'),
('Public Safety', 'security@city.gov', '+256700000005', 'Handles security and safety reports.'),
('Environment Office', 'environment@city.gov', '+256700000006', 'Handles environmental complaints.');

-- Passwords are Werkzeug-compatible PBKDF2 hashes and should be changed after first login.
-- Admin@12345, Officer@12345, Citizen@12345
INSERT INTO users (full_name, email, password_hash, role, department_id, phone, address) VALUES
('System Administrator', 'admin@city.gov', 'pbkdf2:sha256:260000$adminsalt$125f66f0686e2ec8a4895a6cdf3aa038fb7cdb03c2c059f07bf145d0031bae45', 'admin', NULL, '+256700100100', 'City Hall'),
('Roads Field Officer', 'roads@city.gov', 'pbkdf2:sha256:260000$officersalt$4a0d974ae9a4f88a065bd47931bbff37ed4ef76cd6ddff520e22cc78bed38e79', 'department', 1, '+256700100200', 'Roads Yard'),
('Amina Citizen', 'citizen@example.com', 'pbkdf2:sha256:260000$citizensalt$a167b058b728fac6f04a0a00f8f78a5790e1e719581ca347983f7c36a4683911', 'citizen', NULL, '+256700100300', 'Central Ward');
