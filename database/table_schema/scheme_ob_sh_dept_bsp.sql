-- scheme_onboarding.scheme_ob_sh_dept_bsp definition

-- Drop table

-- DROP TABLE scheme_onboarding.scheme_ob_sh_dept_bsp;

CREATE TABLE scheme_onboarding.scheme_ob_sh_dept_bsp (
	slno serial4 NOT NULL,
	scheme_id int4 NULL,
	maker_dept_id int4 NULL,
	maker_dept_name text NULL,
	maker_jurisdiction_level int4 NULL,
	checker_dept_id int4 NULL,
	checker_dept_name text NULL,
	checker_jurisdiction_level int4 NULL,
	approver_dept_id int4 NULL,
	approver_dept_name text NULL,
	approver_jurisdiction_level int4 NULL,
	entry_datetime timestamp NULL,
	entry_by text NULL,
	ddo_dept_id int4 NULL,
	ddo_dept_name text NULL,
	CONSTRAINT scheme_ob_sh_dept_bsp_pkey PRIMARY KEY (slno)
);