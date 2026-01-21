-- drop tables
DROP TABLE IF EXISTS [sales].order_items;
GO

DROP TABLE IF EXISTS [sales].orders;
GO

DROP TABLE IF EXISTS [pms].stocks;
GO

DROP TABLE IF EXISTS [pms].products;
GO

DROP TABLE IF EXISTS [pms].categories;
GO

DROP TABLE IF EXISTS [pms].brands;
GO

DROP TABLE IF EXISTS [sales].customers;
GO

DROP TABLE IF EXISTS [sales].staffs;
GO

DROP TABLE IF EXISTS [sales].stores;
GO

-- drop the schemas

DROP SCHEMA IF EXISTS [sales];
GO

DROP SCHEMA IF EXISTS [pms];
GO
