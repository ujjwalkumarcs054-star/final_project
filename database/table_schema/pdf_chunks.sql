-- dbt_schemes.pdf_chunks definition

-- Drop table

-- DROP TABLE dbt_schemes.pdf_chunks;

CREATE TABLE dbt_schemes.pdf_chunks (
	id bigserial NOT NULL,
	scheme_name text NOT NULL,
	chunk_text text NOT NULL,
	embedding public.vector NULL,
	CONSTRAINT pdf_chunks_pkey PRIMARY KEY (id)
);