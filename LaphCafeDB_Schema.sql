/* LAPH CAFE - Sprint 1 | CSDL SQL Server | Task LAPH11-25
   Nguon thiet ke: tai lieu ERD Sprint 0, phu trach Xa Anh Tho.
   Chay trong Microsoft SQL Server / SSMS. Khoi tao co so du lieu neu chua co.
   Script CREATE de tranh xoa du lieu hien co; KHONG DROP database.
*/
IF DB_ID(N'LaphCafeDB') IS NULL EXEC(N'CREATE DATABASE LaphCafeDB');
GO
USE LaphCafeDB;
GO

IF OBJECT_ID(N'dbo.roles', N'U') IS NULL
CREATE TABLE dbo.roles (
  role_id INT IDENTITY(1,1) PRIMARY KEY,
  role_name NVARCHAR(50) NOT NULL UNIQUE
);
GO
IF OBJECT_ID(N'dbo.employees', N'U') IS NULL
CREATE TABLE dbo.employees (
  employee_id INT IDENTITY(1,1) PRIMARY KEY,
  role_id INT NOT NULL REFERENCES dbo.roles(role_id),
  full_name NVARCHAR(100) NOT NULL,
  username NVARCHAR(80) NOT NULL UNIQUE,
  password_hash NVARCHAR(255) NULL,
  is_active BIT NOT NULL DEFAULT 1
);
GO
IF OBJECT_ID(N'dbo.categories', N'U') IS NULL
CREATE TABLE dbo.categories (
  category_id INT IDENTITY(1,1) PRIMARY KEY,
  category_name NVARCHAR(100) NOT NULL UNIQUE
);
GO
IF OBJECT_ID(N'dbo.products', N'U') IS NULL
CREATE TABLE dbo.products (
  product_id INT IDENTITY(1,1) PRIMARY KEY,
  category_id INT NOT NULL REFERENCES dbo.categories(category_id),
  product_name NVARCHAR(150) NOT NULL,
  list_price DECIMAL(18,0) NOT NULL CHECK (list_price >= 0),
  is_available BIT NOT NULL DEFAULT 1
);
GO
IF OBJECT_ID(N'dbo.table_cards', N'U') IS NULL
CREATE TABLE dbo.table_cards (
  card_id INT IDENTITY(1,1) PRIMARY KEY,
  card_number NVARCHAR(30) NOT NULL UNIQUE
);
GO
IF OBJECT_ID(N'dbo.card_sessions', N'U') IS NULL
CREATE TABLE dbo.card_sessions (
  session_id INT IDENTITY(1,1) PRIMARY KEY,
  card_id INT NOT NULL REFERENCES dbo.table_cards(card_id),
  current_location NVARCHAR(255) NULL,
  started_at DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
  ended_at DATETIME2 NULL,
  CONSTRAINT CK_card_session_times CHECK (ended_at IS NULL OR ended_at >= started_at)
);
GO
-- Mot the chi co mot phien hoat dong tai mot thoi diem
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'UX_card_sessions_active' AND object_id = OBJECT_ID('dbo.card_sessions'))
CREATE UNIQUE INDEX UX_card_sessions_active ON dbo.card_sessions(card_id) WHERE ended_at IS NULL;
GO
IF OBJECT_ID(N'dbo.orders', N'U') IS NULL
CREATE TABLE dbo.orders (
  order_id INT IDENTITY(1,1) PRIMARY KEY,
  session_id INT NOT NULL REFERENCES dbo.card_sessions(session_id),
  cashier_id INT NULL REFERENCES dbo.employees(employee_id),
  created_at DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
  total_amount DECIMAL(18,0) NOT NULL DEFAULT 0 CHECK (total_amount >= 0),
  status NVARCHAR(30) NOT NULL DEFAULT N'CHO_PHA',
  CONSTRAINT CK_orders_status CHECK (status IN (N'CHO_PHA', N'DANG_PHA', N'DA_PHA', N'DA_GIAO', N'DA_HUY'))
);
GO
IF OBJECT_ID(N'dbo.order_items', N'U') IS NULL
CREATE TABLE dbo.order_items (
  order_item_id INT IDENTITY(1,1) PRIMARY KEY,
  order_id INT NOT NULL REFERENCES dbo.orders(order_id),
  product_id INT NOT NULL REFERENCES dbo.products(product_id),
  quantity INT NOT NULL CHECK (quantity > 0),
  unit_price DECIMAL(18,0) NOT NULL CHECK (unit_price >= 0),
  note NVARCHAR(500) NOT NULL DEFAULT N'',
  status NVARCHAR(30) NOT NULL DEFAULT N'CHO_PHA',
  CONSTRAINT CK_order_items_status CHECK (status IN (N'CHO_PHA', N'DANG_PHA', N'DA_PHA', N'DA_GIAO', N'DA_HUY'))
);
GO
IF OBJECT_ID(N'dbo.payments', N'U') IS NULL
CREATE TABLE dbo.payments (
  payment_id INT IDENTITY(1,1) PRIMARY KEY,
  order_id INT NOT NULL REFERENCES dbo.orders(order_id),
  method NVARCHAR(20) NOT NULL CHECK (method IN (N'CASH', N'TRANSFER', N'CARD')),
  amount DECIMAL(18,0) NOT NULL CHECK (amount > 0),
  paid_at DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
GO
IF OBJECT_ID(N'dbo.location_history', N'U') IS NULL
CREATE TABLE dbo.location_history (
  update_id INT IDENTITY(1,1) PRIMARY KEY,
  session_id INT NOT NULL REFERENCES dbo.card_sessions(session_id),
  employee_id INT NULL REFERENCES dbo.employees(employee_id),
  location_text NVARCHAR(255) NOT NULL,
  updated_at DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
GO
IF OBJECT_ID(N'dbo.order_status_history', N'U') IS NULL
CREATE TABLE dbo.order_status_history (
  history_id INT IDENTITY(1,1) PRIMARY KEY,
  order_id INT NOT NULL REFERENCES dbo.orders(order_id),
  employee_id INT NULL REFERENCES dbo.employees(employee_id),
  from_status NVARCHAR(30) NULL,
  to_status NVARCHAR(30) NOT NULL,
  changed_at DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
GO
PRINT N'Da kiem tra/tao xong 11 bang LaphCafeDB. Tiep tuc chay file Seed_And_Verify.sql.';
GO
