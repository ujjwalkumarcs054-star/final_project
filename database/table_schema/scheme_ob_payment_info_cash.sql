-- scheme_onboarding.scheme_ob_payment_info_cash definition

-- Drop table

-- DROP TABLE scheme_onboarding.scheme_ob_payment_info_cash;

CREATE TABLE scheme_onboarding.scheme_ob_payment_info_cash (
	sl_no int4 DEFAULT nextval('scheme_onboarding.scheme_ob_payment_info_cash_id_seq'::regclass) NOT NULL,
	scheme_id int4 NULL,
	beneficiary_category int4 NULL,
	apl_amount int4 DEFAULT 0 NULL,
	bpl_amount int4 DEFAULT 0 NULL,
	entry_datetime timestamp NULL,
	CONSTRAINT scheme_ob_payment_info_cash_pkey PRIMARY KEY (sl_no)
);