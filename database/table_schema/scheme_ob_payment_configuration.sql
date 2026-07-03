-- scheme_onboarding.scheme_ob_payment_configuration definition

-- Drop table

-- DROP TABLE scheme_onboarding.scheme_ob_payment_configuration;

CREATE TABLE scheme_onboarding.scheme_ob_payment_configuration (
	sl_no serial4 NOT NULL,
	scheme_id int4 NULL,
	calc_method_type int4 NULL,
	calc_method_param_id int4 NULL,
	calc_method_param_name text NULL,
	calc_method_param_store_column_id int4 NULL,
	calc_method_param_store_column_name text NULL,
	rate_unit_field_json text NULL,
	entry_datetime timestamp NULL,
	CONSTRAINT scheme_ob_payment_configuration_pkey PRIMARY KEY (sl_no),
	CONSTRAINT scheme_ob_payment_configuration_ukey UNIQUE (scheme_id, calc_method_param_store_column_id)
);