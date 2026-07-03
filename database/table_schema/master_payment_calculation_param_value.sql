-- dbt_schemes.master_payment_calculation_param_value definition

-- Drop table

-- DROP TABLE dbt_schemes.master_payment_calculation_param_value;

CREATE TABLE dbt_schemes.master_payment_calculation_param_value (
	sl_no serial4 NOT NULL,
	param_id int4 NULL,
	param_value text NULL,
	description text NULL,
	CONSTRAINT master_payment_calculation_param_value_pkey PRIMARY KEY (sl_no)
);