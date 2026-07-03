-- scheme_onboarding.scheme_ob_additional_info definition

-- Drop table

-- DROP TABLE scheme_onboarding.scheme_ob_additional_info;

CREATE TABLE scheme_onboarding.scheme_ob_additional_info (
	sl_no serial4 NOT NULL,
	reference_id int4 NULL,
	field_id int4 NULL,
	field_type varchar(255) NULL,
	field_json text NULL,
	entry_datetime timestamp NULL,
	priority int4 NULL,
	CONSTRAINT scheme_ob_additional_info_pkey PRIMARY KEY (sl_no)
);