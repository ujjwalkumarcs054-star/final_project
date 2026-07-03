-- dbt_schemes.master_beneficiary_category definition

-- Drop table

-- DROP TABLE dbt_schemes.master_beneficiary_category;

CREATE TABLE dbt_schemes.master_beneficiary_category (
	id int4 DEFAULT nextval('dbt_schemes.scheme_category_id_seq'::regclass) NOT NULL,
	category varchar(100) NULL,
	status bpchar(1) DEFAULT '1' NULL,
	CONSTRAINT master_beneficiary_category_pkey PRIMARY KEY (id)
);