-- scheme_onboarding.scheme_ob_bsic_info_required_document definition

-- Drop table

-- DROP TABLE scheme_onboarding.scheme_ob_bsic_info_required_document;

CREATE TABLE scheme_onboarding.scheme_ob_bsic_info_required_document (
	sl_no int4 DEFAULT nextval('scheme_onboarding.scheme_ob_bsic_info_required_document_id_seq'::regclass) NOT NULL,
	scheme_id int4 NULL,
	document_id int4 NULL,
	document_type int4 NULL,
	entry_datetime timestamp NULL,
	is_required varchar(1) DEFAULT 'Y'::character varying NULL,
	CONSTRAINT scheme_ob_bsic_info_required_document_pkey PRIMARY KEY (sl_no),
	CONSTRAINT uni_scheme_ob_bsic_info_required_document UNIQUE (scheme_id, document_id)
);