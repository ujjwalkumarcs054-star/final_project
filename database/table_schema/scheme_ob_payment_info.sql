-- scheme_onboarding.scheme_ob_payment_info definition

-- Drop table

-- DROP TABLE scheme_onboarding.scheme_ob_payment_info;

CREATE TABLE scheme_onboarding.scheme_ob_payment_info (
	sl_no int4 DEFAULT nextval('scheme_onboarding.scheme_ob_payment_info_id_seq'::regclass) NOT NULL,
	scheme_id int4 NULL,
	scheme_periodicity varchar(20) NULL,
	scheme_yearly_frequency varchar(20) NULL,
	amount_fixed varchar(20) NULL,
	payment_mode varchar(50) NULL,
	entry_datetime timestamp NULL,
	max_installment varchar(200) NULL,
	amount_moderation_req varchar(1) DEFAULT 'N'::character varying NULL,
	moderator varchar(1) NULL,
	claimamount_maker_req varchar(1) NULL,
	CONSTRAINT scheme_payment_info_pkey PRIMARY KEY (sl_no)
);
CREATE INDEX scheme_ob_payment_info_scheme_id_idx ON scheme_onboarding.scheme_ob_payment_info USING btree (scheme_id);