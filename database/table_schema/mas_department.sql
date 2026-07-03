-- dbt_schemes.mas_department definition

-- Drop table

-- DROP TABLE dbt_schemes.mas_department;

CREATE TABLE dbt_schemes.mas_department (
	department_id serial4 NOT NULL,
	department_code varchar(10) NULL,
	department_name varchar(150) NOT NULL,
	department_abbr varchar(10) NULL,
	org_code varchar(10) NULL,
	org_name varchar(150) NULL,
	department_type int4 DEFAULT 1 NULL,
	is_onboarded int4 DEFAULT 0 NULL,
	is_perm int4 DEFAULT 1 NULL,
	CONSTRAINT mas_department_pkey PRIMARY KEY (department_id)
);