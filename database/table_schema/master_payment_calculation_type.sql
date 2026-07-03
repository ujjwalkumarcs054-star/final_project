-- dbt_schemes.master_payment_calculation_type definition

-- Drop table

-- DROP TABLE dbt_schemes.master_payment_calculation_type;

CREATE TABLE dbt_schemes.master_payment_calculation_type (
	type_id serial4 NOT NULL,
	type_desc text NULL,
	CONSTRAINT master_payment_calculation_type_pkey PRIMARY KEY (type_id)
);