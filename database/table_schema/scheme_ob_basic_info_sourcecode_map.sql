-- dbt_schemes.scheme_ob_basic_info_sourcecode_map definition

-- Drop table

-- DROP TABLE dbt_schemes.scheme_ob_basic_info_sourcecode_map;

CREATE TABLE dbt_schemes.scheme_ob_basic_info_sourcecode_map (
	sl_no serial4 NOT NULL,
	scheme_id int4 NULL,
	source_code int4 NULL,
	source_name text NULL,
	status int4 DEFAULT 1 NULL,
	CONSTRAINT scheme_ob_basic_info_sourcecode_map_pkey PRIMARY KEY (sl_no)
);