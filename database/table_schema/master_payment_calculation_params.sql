-- dbt_schemes.master_payment_calculation_params definition

-- Drop table

-- DROP TABLE dbt_schemes.master_payment_calculation_params;

CREATE TABLE dbt_schemes.master_payment_calculation_params (
	param_id serial4 NOT NULL,
	param_name text NULL,
	param_type int4 NULL,
	status int4 DEFAULT 1 NULL,
	field_type text NULL,
	field_validation text NULL,
	store_column_name text NULL,
	is_required int4 DEFAULT 1 NULL,
	CONSTRAINT master_payment_calculation_params_pkey PRIMARY KEY (param_id)
);