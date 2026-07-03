-- dbt_schemes.master_benefit_type definition

-- Drop table

-- DROP TABLE dbt_schemes.master_benefit_type;

CREATE TABLE dbt_schemes.master_benefit_type (
	id int4 DEFAULT nextval('dbt_schemes.benefit_type_master_id_seq'::regclass) NOT NULL,
	type_name varchar(100) NULL,
	status bpchar(1) DEFAULT '1' NULL,
	CONSTRAINT master_benefit_type_pkey PRIMARY KEY (id)
);