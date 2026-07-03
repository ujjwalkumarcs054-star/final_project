-- dbt_schemes.scheme_ob_bsic_info_feature definition

-- Drop table

-- DROP TABLE dbt_schemes.scheme_ob_bsic_info_feature;

CREATE TABLE dbt_schemes.scheme_ob_bsic_info_feature (
	sl_no int4 DEFAULT nextval('dbt_schemes.scheme_ob_bsic_info_feature_id_seq'::regclass) NOT NULL,
	scheme_id int4 NOT NULL,
	department_id int4 NOT NULL,
	scheme_codification varchar(5) NULL,
	scheme_feature text NULL,
	CONSTRAINT scheme_ob_bsic_info_feature_pkey PRIMARY KEY (sl_no)
);