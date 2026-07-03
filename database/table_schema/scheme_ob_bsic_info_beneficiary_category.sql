-- dbt_schemes.scheme_ob_bsic_info_beneficiary_category definition

-- Drop table

-- DROP TABLE dbt_schemes.scheme_ob_bsic_info_beneficiary_category;

CREATE TABLE dbt_schemes.scheme_ob_bsic_info_beneficiary_category (
	sl_no int4 DEFAULT nextval('dbt_schemes.scheme_ob_bsic_info_beneficiary_category_id_seq'::regclass) NOT NULL,
	scheme_id int4 NOT NULL,
	department_id int4 NOT NULL,
	scheme_codification varchar(5) NULL,
	beneficiary_category int4 NULL,
	CONSTRAINT scheme_ob_bsic_info_beneficiary_category_pkey PRIMARY KEY (sl_no)
);