-- dbt_schemes.mas_scheme_source_mapping definition

-- Drop table

-- DROP TABLE dbt_schemes.mas_scheme_source_mapping;

CREATE TABLE dbt_schemes.mas_scheme_source_mapping (
	sl_no serial4 NOT NULL,
	scheme_id int4 NULL,
	scheme_code varchar NULL,
	source_scheme_id int4 NULL,
	source_scheme_code varchar NULL,
	source_name varchar NULL
);