-- dbt_schemes.master_scheme definition

-- Drop table

-- DROP TABLE dbt_schemes.master_scheme;

CREATE TABLE dbt_schemes.master_scheme (
	id serial4 NOT NULL,
	department_id int4 NOT NULL,
	department_name text NOT NULL,
	benefit_type int8 NULL,
	scheme_group int8 NULL,
	scheme_name varchar(255) NOT NULL,
	scheme_codification varchar(5) NULL,
	description text NULL,
	whether_the_scheme_has_been_notified_under_state_aadhaar_act_ex bpchar(1) NULL,
	scheme_type int8 NULL,
	pfms varchar(1) NULL,
	pfms_code varchar(10) NULL,
	scheme_category int8 NULL,
	mis_integrated_with_state_dbtportal bpchar(1) NULL,
	scheme_mis_status varchar(100) NULL,
	central_allocation_for_state varchar(10) NULL,
	state_normative_allocation varchar(10) NULL,
	additional_state_allocation varchar(10) NULL,
	remarks varchar(100) NULL,
	scheme_fy_wise_frequency varchar(5) NULL,
	additional_beneficiary_columns json NULL,
	beneficiary_mandatory_identity_column json NULL,
	fund_share_ratio varchar(7) NULL,
	status bpchar(1) DEFAULT '1' NOT NULL,
	created timestamp DEFAULT now() NOT NULL,
	lastupdated timestamp DEFAULT now() NOT NULL,
	scheme_dbt_amount int4 NULL,
	scheme_auto_approval bpchar(1) DEFAULT '0' NULL,
	component_name text NULL,
	probable_launch_date timestamp NULL,
	launch_fy varchar(20) NULL,
	active_upto timestamp NULL,
	beneficiary_financial_status int4 NULL,
	approvel_dept_name text NULL,
	approvel_user_id int4 NULL,
	approvel_datetime timestamp NULL,
	approvel_status varchar(100) NULL,
	scheme_data_source int4 NULL,
	onboarding_id int4 NULL,
	maker_ben_dept int4 DEFAULT 0 NOT NULL,
	checker_ben_dept int4 DEFAULT 0 NOT NULL,
	approver_ben_dept int4 DEFAULT 0 NOT NULL,
	maker_pay_dept int4 DEFAULT 0 NOT NULL,
	checker_pay_dept int4 DEFAULT 0 NOT NULL,
	approver_pay_dept int4 DEFAULT 0 NOT NULL,
	attendance_req_flag int8 NULL,
	CONSTRAINT master_scheme_pkey PRIMARY KEY (id)
);


-- dbt_schemes.master_scheme foreign keys

ALTER TABLE dbt_schemes.master_scheme ADD CONSTRAINT scheme_benefit_type_fkey FOREIGN KEY (benefit_type) REFERENCES dbt_schemes.master_benefit_type(id);
ALTER TABLE dbt_schemes.master_scheme ADD CONSTRAINT scheme_scheme_category_fkey FOREIGN KEY (scheme_category) REFERENCES dbt_schemes.master_beneficiary_category(id);