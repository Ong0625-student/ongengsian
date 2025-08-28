-- SQLite schema for Project 3

CREATE TABLE IF NOT EXISTS tenants (
  tenant_id INTEGER PRIMARY KEY AUTOINCREMENT,
  first_name TEXT,
  last_name TEXT,
  email TEXT UNIQUE,
  unit_number TEXT,
  phone TEXT,
  lease_start_date TEXT,
  emergency_contact TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS vendors (
  vendor_id INTEGER PRIMARY KEY AUTOINCREMENT,
  company_name TEXT,
  contact_person TEXT,
  email TEXT,
  phone TEXT,
  specialization TEXT,
  hourly_rate REAL,
  rating REAL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS solutions_database (
  solution_id INTEGER PRIMARY KEY AUTOINCREMENT,
  issue_category TEXT,
  problem_description TEXT,
  solution_steps TEXT,
  estimated_cost REAL,
  estimated_time TEXT,
  difficulty_level TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS maintenance_requests (
  request_id INTEGER PRIMARY KEY AUTOINCREMENT,
  tenant_id INTEGER,
  category TEXT,
  subcategory TEXT,
  description TEXT,
  priority TEXT,
  status TEXT DEFAULT 'New',
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  scheduled_date TEXT,
  completed_date TEXT,
  cost REAL,
  notes TEXT,
  assigned_vendor_id INTEGER,
  attachment_path TEXT,
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id),
  FOREIGN KEY (assigned_vendor_id) REFERENCES vendors(vendor_id)
);
