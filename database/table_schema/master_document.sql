-- dbt_schemes.master_document definition

-- Drop table

-- DROP TABLE dbt_schemes.master_document;

CREATE TABLE dbt_schemes.master_document (
	id serial4 NOT NULL,
	document_name varchar(200) NULL,
	extension_type varchar(100) NULL,
	document_type int4 NULL,
	status int4 NULL,
	is_api_present varchar(1) NULL,
	CONSTRAINT master_document_pkey PRIMARY KEY (id)
);