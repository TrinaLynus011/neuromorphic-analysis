"""initial_migration

Revision ID: 1a2b3c4d5e6f
Revises: 
Create Date: 2026-07-07 22:56:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '1a2b3c4d5e6f'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # --- Authentication Tables ---
    op.create_table(
        'auth_permissions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        comment="Permissions for granular Role-Based Access Control"
    )
    op.create_index(op.f('ix_auth_permissions_id'), 'auth_permissions', ['id'], unique=False)
    op.create_index(op.f('ix_auth_permissions_name'), 'auth_permissions', ['name'], unique=True)

    op.create_table(
        'auth_roles',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=50), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        comment="System roles (e.g. physician, nurse, researcher, admin)"
    )
    op.create_index(op.f('ix_auth_roles_id'), 'auth_roles', ['id'], unique=False)
    op.create_index(op.f('ix_auth_roles_name'), 'auth_roles', ['name'], unique=True)

    op.create_table(
        'auth_users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
        comment="Core system users including clinical and research personnel"
    )
    op.create_index(op.f('ix_auth_users_email'), 'auth_users', ['email'], unique=True)
    op.create_index(op.f('ix_auth_users_id'), 'auth_users', ['id'], unique=False)

    op.create_table(
        'auth_role_permissions',
        sa.Column('role_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('permission_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.ForeignKeyConstraint(['permission_id'], ['auth_permissions.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['role_id'], ['auth_roles.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('role_id', 'permission_id')
    )

    op.create_table(
        'auth_user_roles',
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('role_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.ForeignKeyConstraint(['role_id'], ['auth_roles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['auth_users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('user_id', 'role_id')
    )

    op.create_table(
        'auth_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('token', sa.String(length=255), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('user_agent', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['auth_users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('token'),
        comment="Active user authentication sessions"
    )
    op.create_index(op.f('ix_auth_sessions_id'), 'auth_sessions', ['id'], unique=False)
    op.create_index(op.f('ix_auth_sessions_user_id'), 'auth_sessions', ['user_id'], unique=False)

    op.create_table(
        'auth_refresh_tokens',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('token', sa.String(length=255), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('is_revoked', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['auth_users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('token'),
        comment="User refresh tokens for renewing access tokens"
    )
    op.create_index(op.f('ix_auth_refresh_tokens_id'), 'auth_refresh_tokens', ['id'], unique=False)
    op.create_index(op.f('ix_auth_refresh_tokens_user_id'), 'auth_refresh_tokens', ['user_id'], unique=False)

    op.create_table(
        'auth_audit_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('action', sa.String(length=100), nullable=False),
        sa.Column('table_name', sa.String(length=100), nullable=False),
        sa.Column('row_id', sa.String(length=50), nullable=True),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('old_values', sa.JSON(), nullable=True),
        sa.Column('new_values', sa.JSON(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['auth_users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        comment="Audit trail logging changes to sensitive clinical data"
    )
    op.create_index(op.f('ix_auth_audit_logs_user_id'), 'auth_audit_logs', ['user_id'], unique=False)

    # --- Clinical Core Tables ---
    op.create_table(
        'clinical_hospitals',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('address', sa.String(length=255), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        comment="Physical healthcare institutions in the care network"
    )
    op.create_index(op.f('ix_clinical_hospitals_id'), 'clinical_hospitals', ['id'], unique=False)
    op.create_index(op.f('ix_clinical_hospitals_name'), 'clinical_hospitals', ['name'], unique=True)

    op.create_table(
        'clinical_departments',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('hospital_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['hospital_id'], ['clinical_hospitals.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Specialized hospital departments (e.g. ICU, Cardiology)"
    )
    op.create_index(op.f('ix_clinical_departments_hospital_id'), 'clinical_departments', ['hospital_id'], unique=False)
    op.create_index(op.f('ix_clinical_departments_id'), 'clinical_departments', ['id'], unique=False)

    op.create_table(
        'clinical_physicians',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('license_number', sa.String(length=50), nullable=False),
        sa.Column('contact_number', sa.String(length=20), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('license_number'),
        comment="Primary physicians authorizing patient discharge decisions"
    )
    op.create_index(op.f('ix_clinical_physicians_id'), 'clinical_physicians', ['id'], unique=False)
    op.create_index(op.f('ix_clinical_physicians_license_number'), 'clinical_physicians', ['license_number'], unique=True)

    op.create_table(
        'clinical_care_teams',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('department_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['department_id'], ['clinical_departments.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Assigned care teams responsible for patient monitoring"
    )
    op.create_index(op.f('ix_clinical_care_teams_department_id'), 'clinical_care_teams', ['department_id'], unique=False)
    op.create_index(op.f('ix_clinical_care_teams_id'), 'clinical_care_teams', ['id'], unique=False)

    op.create_table(
        'clinical_patients',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('age', sa.Integer(), nullable=False),
        sa.Column('gender', sa.String(length=20), nullable=False),
        sa.Column('date_of_birth', sa.Date(), nullable=False),
        sa.Column('encrypted_ssn', sa.String(length=255), nullable=True),
        sa.Column('primary_physician_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('version_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['primary_physician_id'], ['clinical_physicians.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('patient_id'),
        comment="Core patient demographic records"
    )
    op.create_index(op.f('ix_clinical_patients_id'), 'clinical_patients', ['id'], unique=False)
    op.create_index(op.f('ix_clinical_patients_patient_id'), 'clinical_patients', ['patient_id'], unique=True)
    op.create_index(op.f('ix_clinical_patients_primary_physician_id'), 'clinical_patients', ['primary_physician_id'], unique=False)

    op.create_table(
        'clinical_emergency_contacts',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('relationship', sa.String(length=50), nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Emergency contact registry linked to patients"
    )
    op.create_index(op.f('ix_clinical_emergency_contacts_id'), 'clinical_emergency_contacts', ['id'], unique=False)
    op.create_index(op.f('ix_clinical_emergency_contacts_patient_id'), 'clinical_emergency_contacts', ['patient_id'], unique=False)

    op.create_table(
        'clinical_admissions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('hospital_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('department_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('care_team_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('admit_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('reason', sa.Text(), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('version_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['care_team_id'], ['clinical_care_teams.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['department_id'], ['clinical_departments.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['hospital_id'], ['clinical_hospitals.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Inpatient admission encounters"
    )
    op.create_index(op.f('ix_clinical_admissions_care_team_id'), 'clinical_admissions', ['care_team_id'], unique=False)
    op.create_index(op.f('ix_clinical_admissions_department_id'), 'clinical_admissions', ['department_id'], unique=False)
    op.create_index(op.f('ix_clinical_admissions_hospital_id'), 'clinical_admissions', ['hospital_id'], unique=False)
    op.create_index(op.f('ix_clinical_admissions_id'), 'clinical_admissions', ['id'], unique=False)
    op.create_index(op.f('ix_clinical_admissions_patient_id'), 'clinical_admissions', ['patient_id'], unique=False)

    op.create_table(
        'clinical_discharges',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('admission_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('discharge_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('diagnosis_at_discharge', sa.Text(), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['admission_id'], ['clinical_admissions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('admission_id'),
        comment="Patient discharge records completing admissions"
    )
    op.create_index(op.f('ix_clinical_discharges_admission_id'), 'clinical_discharges', ['admission_id'], unique=True)
    op.create_index(op.f('ix_clinical_discharges_id'), 'clinical_discharges', ['id'], unique=False)

    # --- History Tables ---
    op.create_table(
        'history_diagnoses',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('admission_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('icd_code', sa.String(length=20), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=False),
        sa.Column('diagnosed_date', sa.Date(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['admission_id'], ['clinical_admissions.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Diagnoses documented during clinical encounters"
    )
    op.create_index(op.f('ix_history_diagnoses_admission_id'), 'history_diagnoses', ['admission_id'], unique=False)
    op.create_index(op.f('ix_history_diagnoses_icd_code'), 'history_diagnoses', ['icd_code'], unique=False)
    op.create_index(op.f('ix_history_diagnoses_id'), 'history_diagnoses', ['id'], unique=False)
    op.create_index(op.f('ix_history_diagnoses_patient_id'), 'history_diagnoses', ['patient_id'], unique=False)

    op.create_table(
        'history_conditions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('code', sa.String(length=20), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('onset_date', sa.Date(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Long-term patient medical conditions"
    )
    op.create_index(op.f('ix_history_conditions_code'), 'history_conditions', ['code'], unique=False)
    op.create_index(op.f('ix_history_conditions_id'), 'history_conditions', ['id'], unique=False)
    op.create_index(op.f('ix_history_conditions_patient_id'), 'history_conditions', ['patient_id'], unique=False)

    op.create_table(
        'history_allergies',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('allergen', sa.String(length=100), nullable=False),
        sa.Column('severity', sa.String(length=50), nullable=False),
        sa.Column('reaction', sa.String(length=255), nullable=True),
        sa.Column('diagnosed_date', sa.Date(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Patient allergy profiles"
    )
    op.create_index(op.f('ix_history_allergies_allergen'), 'history_allergies', ['allergen'], unique=False)
    op.create_index(op.f('ix_history_allergies_id'), 'history_allergies', ['id'], unique=False)
    op.create_index(op.f('ix_history_allergies_patient_id'), 'history_allergies', ['patient_id'], unique=False)

    op.create_table(
        'history_procedures',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('admission_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('code', sa.String(length=20), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=False),
        sa.Column('performed_date', sa.Date(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['admission_id'], ['clinical_admissions.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Surgical or clinical procedures performed on patients"
    )
    op.create_index(op.f('ix_history_procedures_admission_id'), 'history_procedures', ['admission_id'], unique=False)
    op.create_index(op.f('ix_history_procedures_code'), 'history_procedures', ['code'], unique=False)
    op.create_index(op.f('ix_history_procedures_id'), 'history_procedures', ['id'], unique=False)
    op.create_index(op.f('ix_history_procedures_patient_id'), 'history_procedures', ['patient_id'], unique=False)

    op.create_table(
        'history_previous_admissions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('facility_name', sa.String(length=100), nullable=False),
        sa.Column('admit_date', sa.Date(), nullable=False),
        sa.Column('discharge_date', sa.Date(), nullable=False),
        sa.Column('primary_diagnosis', sa.String(length=255), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Historical patient admissions occurring outside the active hospital network"
    )
    op.create_index(op.f('ix_history_previous_admissions_id'), 'history_previous_admissions', ['id'], unique=False)
    op.create_index(op.f('ix_history_previous_admissions_patient_id'), 'history_previous_admissions', ['patient_id'], unique=False)

    # --- Vitals Tables ---
    vitals_tables = ['vitals_heart_rate', 'vitals_respiration', 'vitals_temperature', 'vitals_weight', 'vitals_height', 'vitals_bmi', 'vitals_oxygen_saturation', 'vitals_glucose']
    for v_table in vitals_tables:
        val_col = sa.Column('value', sa.Double(), nullable=False)
        if v_table in ['vitals_heart_rate', 'vitals_respiration']:
            val_col = sa.Column('value', sa.Integer(), nullable=False)
            
        columns = [
            sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
            sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
            val_col,
            sa.Column('recorded_at', sa.DateTime(timezone=True), nullable=False),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
            sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        ]
        if v_table == 'vitals_glucose':
            columns.append(sa.Column('context', sa.String(length=50), nullable=True))

        op.create_table(
            v_table,
            *columns,
            sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
            sa.PrimaryKeyConstraint('id'),
            comment=f"Physiological vitals logger: {v_table}"
        )
        op.create_index(op.f(f'ix_{v_table}_id'), v_table, ['id'], unique=False)
        op.create_index(op.f(f'ix_{v_table}_patient_id'), v_table, ['patient_id'], unique=False)
        op.create_index(op.f(f'ix_{v_table}_recorded_at'), v_table, ['recorded_at'], unique=False)

    # Blood Pressure Table (special multi-value metrics)
    op.create_table(
        'vitals_blood_pressure',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('systolic', sa.Integer(), nullable=False),
        sa.Column('diastolic', sa.Integer(), nullable=False),
        sa.Column('recorded_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Systolic and diastolic blood pressure logs (mmHg)"
    )
    op.create_index(op.f('ix_vitals_blood_pressure_id'), 'vitals_blood_pressure', ['id'], unique=False)
    op.create_index(op.f('ix_vitals_blood_pressure_patient_id'), 'vitals_blood_pressure', ['patient_id'], unique=False)
    op.create_index(op.f('ix_vitals_blood_pressure_recorded_at'), 'vitals_blood_pressure', ['recorded_at'], unique=False)

    # --- Laboratory Tables ---
    op.create_table(
        'lab_tests',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('code', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('department', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        comment="Catalog of available clinical laboratory tests"
    )
    op.create_index(op.f('ix_lab_tests_code'), 'lab_tests', ['code'], unique=True)
    op.create_index(op.f('ix_lab_tests_id'), 'lab_tests', ['id'], unique=False)

    op.create_table(
        'lab_reference_ranges',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('lab_test_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('gender', sa.String(length=20), nullable=True),
        sa.Column('min_value', sa.Double(), nullable=True),
        sa.Column('max_value', sa.Double(), nullable=True),
        sa.Column('age_min', sa.Double(), nullable=True),
        sa.Column('age_max', sa.Double(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['lab_test_id'], ['lab_tests.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Normal reference ranges for test results"
    )
    op.create_index(op.f('ix_lab_reference_ranges_id'), 'lab_reference_ranges', ['id'], unique=False)
    op.create_index(op.f('ix_lab_reference_ranges_lab_test_id'), 'lab_reference_ranges', ['lab_test_id'], unique=False)

    op.create_table(
        'lab_results',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('lab_test_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('reference_range_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('value', sa.String(length=50), nullable=False),
        sa.Column('numeric_value', sa.Double(), nullable=True),
        sa.Column('unit', sa.String(length=20), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('recorded_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['lab_test_id'], ['lab_tests.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['reference_range_id'], ['lab_reference_ranges.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        comment="Documented outcomes of clinical laboratory tests"
    )
    op.create_index(op.f('ix_lab_results_id'), 'lab_results', ['id'], unique=False)
    op.create_index(op.f('ix_lab_results_lab_test_id'), 'lab_results', ['lab_test_id'], unique=False)
    op.create_index(op.f('ix_lab_results_patient_id'), 'lab_results', ['patient_id'], unique=False)
    op.create_index(op.f('ix_lab_results_recorded_at'), 'lab_results', ['recorded_at'], unique=False)
    op.create_index(op.f('ix_lab_results_reference_range_id'), 'lab_results', ['reference_range_id'], unique=False)

    # --- Medication Tables ---
    op.create_table(
        'medications',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('ndc_code', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=150), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        comment="Catalog of available medical drug formulations"
    )
    op.create_index(op.f('ix_medications_id'), 'medications', ['id'], unique=False)
    op.create_index(op.f('ix_medications_name'), 'medications', ['name'], unique=False)
    op.create_index(op.f('ix_medications_ndc_code'), 'medications', ['ndc_code'], unique=True)

    op.create_table(
        'medication_orders',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('medication_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('prescriber_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('start_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('dosage', sa.String(length=100), nullable=False),
        sa.Column('frequency', sa.String(length=100), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['medication_id'], ['medications.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['prescriber_id'], ['clinical_physicians.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        comment="Physician-authorized drug prescriptions"
    )
    op.create_index(op.f('ix_medication_orders_id'), 'medication_orders', ['id'], unique=False)
    op.create_index(op.f('ix_medication_orders_medication_id'), 'medication_orders', ['medication_id'], unique=False)
    op.create_index(op.f('ix_medication_orders_patient_id'), 'medication_orders', ['patient_id'], unique=False)
    op.create_index(op.f('ix_medication_orders_prescriber_id'), 'medication_orders', ['prescriber_id'], unique=False)

    op.create_table(
        'medication_administrations',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('order_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('administered_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('dose_administered', sa.String(length=50), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['order_id'], ['medication_orders.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="EHR logs of administered drug doses"
    )
    op.create_index(op.f('ix_medication_administrations_administered_at'), 'medication_administrations', ['administered_at'], unique=False)
    op.create_index(op.f('ix_medication_administrations_id'), 'medication_administrations', ['id'], unique=False)
    op.create_index(op.f('ix_medication_administrations_order_id'), 'medication_administrations', ['order_id'], unique=False)

    op.create_table(
        'medication_adherences',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('order_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('adherence_rate', sa.Double(), nullable=False),
        sa.Column('measured_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['order_id'], ['medication_orders.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Calculated patient medication adherence levels"
    )
    op.create_index(op.f('ix_medication_adherences_id'), 'medication_adherences', ['id'], unique=False)
    op.create_index(op.f('ix_medication_adherences_order_id'), 'medication_adherences', ['order_id'], unique=False)
    op.create_index(op.f('ix_medication_adherences_patient_id'), 'medication_adherences', ['patient_id'], unique=False)

    # --- Appointments Tables ---
    op.create_table(
        'appointments',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('physician_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('department_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('scheduled_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['department_id'], ['clinical_departments.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['physician_id'], ['clinical_physicians.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        comment="Scheduled patient visits"
    )
    op.create_index(op.f('ix_appointments_department_id'), 'appointments', ['department_id'], unique=False)
    op.create_index(op.f('ix_appointments_id'), 'appointments', ['id'], unique=False)
    op.create_index(op.f('ix_appointments_patient_id'), 'appointments', ['patient_id'], unique=False)
    op.create_index(op.f('ix_appointments_physician_id'), 'appointments', ['physician_id'], unique=False)
    op.create_index(op.f('ix_appointments_scheduled_time'), 'appointments', ['scheduled_time'], unique=False)

    op.create_table(
        'appointments_follow_ups',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('appointment_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('days_after_discharge', sa.Integer(), nullable=False),
        sa.Column('scheduled_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('completed_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['appointment_id'], ['appointments.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('appointment_id'),
        comment="Post-discharge clinical follow-ups"
    )
    op.create_index(op.f('ix_appointments_follow_ups_appointment_id'), 'appointments_follow_ups', ['appointment_id'], unique=True)
    op.create_index(op.f('ix_appointments_follow_ups_id'), 'appointments_follow_ups', ['id'], unique=False)

    op.create_table(
        'appointments_telemedicine',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('appointment_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('video_room_url', sa.String(length=255), nullable=False),
        sa.Column('duration_seconds', sa.Integer(), nullable=True),
        sa.Column('connection_quality', sa.String(length=50), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['appointment_id'], ['appointments.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('appointment_id'),
        comment="Virtual telemedicine connections"
    )
    op.create_index(op.f('ix_appointments_telemedicine_appointment_id'), 'appointments_telemedicine', ['appointment_id'], unique=True)
    op.create_index(op.f('ix_appointments_telemedicine_id'), 'appointments_telemedicine', ['id'], unique=False)

    # --- Lifestyle Tables ---
    op.create_table(
        'lifestyle_activity',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('steps_count', sa.Integer(), nullable=False),
        sa.Column('active_minutes', sa.Integer(), nullable=False),
        sa.Column('calories_burned', sa.Double(), nullable=False),
        sa.Column('recorded_date', sa.Date(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Daily patient physical activity logs"
    )
    op.create_index(op.f('ix_lifestyle_activity_id'), 'lifestyle_activity', ['id'], unique=False)
    op.create_index(op.f('ix_lifestyle_activity_patient_id'), 'lifestyle_activity', ['patient_id'], unique=False)
    op.create_index(op.f('ix_lifestyle_activity_recorded_date'), 'lifestyle_activity', ['recorded_date'], unique=False)

    op.create_table(
        'lifestyle_sleep',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('duration_hours', sa.Double(), nullable=False),
        sa.Column('deep_sleep_hours', sa.Double(), nullable=True),
        sa.Column('quality_score', sa.Integer(), nullable=True),
        sa.Column('recorded_date', sa.Date(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Daily patient sleep profiles"
    )
    op.create_index(op.f('ix_lifestyle_sleep_id'), 'lifestyle_sleep', ['id'], unique=False)
    op.create_index(op.f('ix_lifestyle_sleep_patient_id'), 'lifestyle_sleep', ['patient_id'], unique=False)
    op.create_index(op.f('ix_lifestyle_sleep_recorded_date'), 'lifestyle_sleep', ['recorded_date'], unique=False)

    op.create_table(
        'lifestyle_nutrition',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('calorie_intake', sa.Double(), nullable=False),
        sa.Column('protein_g', sa.Double(), nullable=True),
        sa.Column('carbs_g', sa.Double(), nullable=True),
        sa.Column('fat_g', sa.Double(), nullable=True),
        sa.Column('recorded_date', sa.Date(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Daily nutritional intake records"
    )
    op.create_index(op.f('ix_lifestyle_nutrition_id'), 'lifestyle_nutrition', ['id'], unique=False)
    op.create_index(op.f('ix_lifestyle_nutrition_patient_id'), 'lifestyle_nutrition', ['patient_id'], unique=False)
    op.create_index(op.f('ix_lifestyle_nutrition_recorded_date'), 'lifestyle_nutrition', ['recorded_date'], unique=False)

    # --- Wearables Tables ---
    op.create_table(
        'wearable_devices',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('device_type', sa.String(length=50), nullable=False),
        sa.Column('model', sa.String(length=100), nullable=False),
        sa.Column('serial_number', sa.String(length=100), nullable=False),
        sa.Column('registered_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Registered patient wearable devices (Fitbit, Apple Watch, etc.)"
    )
    op.create_index(op.f('ix_wearable_devices_id'), 'wearable_devices', ['id'], unique=False)
    op.create_index(op.f('ix_wearable_devices_patient_id'), 'wearable_devices', ['patient_id'], unique=False)
    op.create_index(op.f('ix_wearable_devices_serial_number'), 'wearable_devices', ['serial_number'], unique=True)

    op.create_table(
        'wearables_readings',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('device_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('metric_type', sa.String(length=50), nullable=False),
        sa.Column('value', sa.Double(), nullable=False),
        sa.Column('recorded_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['device_id'], ['wearable_devices.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Raw high-frequency telemetry logs from wearable sensors"
    )
    op.create_index(op.f('ix_wearables_readings_device_id'), 'wearables_readings', ['device_id'], unique=False)
    op.create_index(op.f('ix_wearables_readings_id'), 'wearables_readings', ['id'], unique=False)
    op.create_index(op.f('ix_wearables_readings_metric_type'), 'wearables_readings', ['metric_type'], unique=False)
    op.create_index(op.f('ix_wearables_readings_recorded_at'), 'wearables_readings', ['recorded_at'], unique=False)

    # --- Events Tables ---
    op.create_table(
        'event_types',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=50), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        comment="Registry of system and clinical event categories"
    )
    op.create_index(op.f('ix_event_types_id'), 'event_types', ['id'], unique=False)
    op.create_index(op.f('ix_event_types_name'), 'event_types', ['name'], unique=True)

    op.create_table(
        'event_severities',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=50), nullable=False),
        sa.Column('level', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('level'),
        comment="Clinical/Operational severity thresholds"
    )
    op.create_index(op.f('ix_event_severities_id'), 'event_severities', ['id'], unique=False)
    op.create_index(op.f('ix_event_severities_name'), 'event_severities', ['name'], unique=True)

    op.create_table(
        'event_sources',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=50), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        comment="Sources publishing streams to the platform"
    )
    op.create_index(op.f('ix_event_sources_id'), 'event_sources', ['id'], unique=False)
    op.create_index(op.f('ix_event_sources_name'), 'event_sources', ['name'], unique=True)

    op.create_table(
        'patient_events',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('event_type_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('severity_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('source_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('payload', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['event_type_id'], ['event_types.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['severity_id'], ['event_severities.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['source_id'], ['event_sources.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        comment="Core asynchronous patient event log table"
    )
    op.create_index(op.f('ix_patient_events_event_type_id'), 'patient_events', ['event_type_id'], unique=False)
    op.create_index(op.f('ix_patient_events_patient_id'), 'patient_events', ['patient_id'], unique=False)
    op.create_index(op.f('ix_patient_events_severity_id'), 'patient_events', ['severity_id'], unique=False)
    op.create_index(op.f('ix_patient_events_source_id'), 'patient_events', ['source_id'], unique=False)

    # --- Prediction Tables ---
    op.create_table(
        'prediction_models',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('version', sa.String(length=50), nullable=False),
        sa.Column('architecture_type', sa.String(length=50), nullable=False),
        sa.Column('parameters', sa.JSON(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        comment="Registry of registered ML/SNN prediction models"
    )
    op.create_index(op.f('ix_prediction_models_id'), 'prediction_models', ['id'], unique=False)

    op.create_table(
        'prediction_risk_predictions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('model_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('risk_score', sa.Double(), nullable=False),
        sa.Column('classification', sa.String(length=50), nullable=False),
        sa.Column('generated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['model_id'], ['prediction_models.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Continuous hospital readmission risk prediction results"
    )
    op.create_index(op.f('ix_prediction_risk_predictions_classification'), 'prediction_risk_predictions', ['classification'], unique=False)
    op.create_index(op.f('ix_prediction_risk_predictions_generated_at'), 'prediction_risk_predictions', ['generated_at'], unique=False)
    op.create_index(op.f('ix_prediction_risk_predictions_id'), 'prediction_risk_predictions', ['id'], unique=False)
    op.create_index(op.f('ix_prediction_risk_predictions_model_id'), 'prediction_risk_predictions', ['model_id'], unique=False)
    op.create_index(op.f('ix_prediction_risk_predictions_patient_id'), 'prediction_risk_predictions', ['patient_id'], unique=False)

    op.create_table(
        'prediction_history',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('prediction_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('risk_score', sa.Double(), nullable=False),
        sa.Column('generated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['prediction_id'], ['prediction_risk_predictions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Audit history of prediction tracking logs"
    )
    op.create_index(op.f('ix_prediction_history_id'), 'prediction_history', ['id'], unique=False)
    op.create_index(op.f('ix_prediction_history_prediction_id'), 'prediction_history', ['prediction_id'], unique=False)

    op.create_table(
        'prediction_snapshots',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('prediction_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('feature_state', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['prediction_id'], ['prediction_risk_predictions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Immutable patient vital snapshot at the moment of prediction"
    )
    op.create_index(op.f('ix_prediction_snapshots_id'), 'prediction_snapshots', ['id'], unique=False)
    op.create_index(op.f('ix_prediction_snapshots_prediction_id'), 'prediction_snapshots', ['prediction_id'], unique=False)

    # --- Explainability Tables ---
    op.create_table(
        'explainability_shap',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('prediction_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('shapley_values', sa.JSON(), nullable=False),
        sa.Column('base_value', sa.Double(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['prediction_id'], ['prediction_risk_predictions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('prediction_id'),
        comment="Post-hoc SHAP explainability attributions"
    )
    op.create_index(op.f('ix_explainability_shap_id'), 'explainability_shap', ['id'], unique=False)
    op.create_index(op.f('ix_explainability_shap_prediction_id'), 'explainability_shap', ['prediction_id'], unique=True)

    op.create_table(
        'explainability_feature_importance',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('prediction_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('feature_name', sa.String(length=100), nullable=False),
        sa.Column('importance_value', sa.Double(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['prediction_id'], ['prediction_risk_predictions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Normalized feature importance scores for predictions"
    )
    op.create_index(op.f('ix_explainability_feature_importance_id'), 'explainability_feature_importance', ['id'], unique=False)
    op.create_index(op.f('ix_explainability_feature_importance_prediction_id'), 'explainability_feature_importance', ['prediction_id'], unique=False)

    op.create_table(
        'explainability_history',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('explanation_details', sa.JSON(), nullable=False),
        sa.Column('generated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Archived local explanation histories"
    )
    op.create_index(op.f('ix_explainability_history_id'), 'explainability_history', ['id'], unique=False)
    op.create_index(op.f('ix_explainability_history_patient_id'), 'explainability_history', ['patient_id'], unique=False)
    op.create_index(op.f('ix_explainability_history_generated_at'), 'explainability_history', ['generated_at'], unique=False)

    # --- Recommendation Tables ---
    op.create_table(
        'recommendations',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('prediction_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('rule_source', sa.String(length=100), nullable=True),
        sa.Column('risk_level_trigger', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['prediction_id'], ['prediction_risk_predictions.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        comment="Clinical recommendation events triggered by high risk prediction metrics"
    )
    op.create_index(op.f('ix_recommendations_created_at'), 'recommendations', ['created_at'], unique=False)
    op.create_index(op.f('ix_recommendations_id'), 'recommendations', ['id'], unique=False)
    op.create_index(op.f('ix_recommendations_patient_id'), 'recommendations', ['patient_id'], unique=False)
    op.create_index(op.f('ix_recommendations_prediction_id'), 'recommendations', ['prediction_id'], unique=False)

    op.create_table(
        'recommendation_actions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('recommendation_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('action_type', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('confidence_score', sa.Double(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['recommendation_id'], ['recommendations.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Intervention actions proposed by the recommender engine"
    )
    op.create_index(op.f('ix_recommendation_actions_id'), 'recommendation_actions', ['id'], unique=False)
    op.create_index(op.f('ix_recommendation_actions_recommendation_id'), 'recommendation_actions', ['recommendation_id'], unique=False)

    op.create_table(
        'recommendation_executions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('action_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('executed_by_user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('executed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['action_id'], ['recommendation_actions.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['executed_by_user_id'], ['auth_users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        comment="Tracking logs of executed clinical recommendations"
    )
    op.create_index(op.f('ix_recommendation_executions_action_id'), 'recommendation_executions', ['action_id'], unique=False)
    op.create_index(op.f('ix_recommendation_executions_executed_by_user_id'), 'recommendation_executions', ['executed_by_user_id'], unique=False)

    # --- Notifications Tables ---
    op.create_table(
        'notifications',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('channels', sa.JSON(), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Pending or outbound notification queues"
    )
    op.create_index(op.f('ix_notifications_created_at'), 'notifications', ['created_at'], unique=False)
    op.create_index(op.f('ix_notifications_id'), 'notifications', ['id'], unique=False)
    op.create_index(op.f('ix_notifications_patient_id'), 'notifications', ['patient_id'], unique=False)

    op.create_table(
        'notifications_history',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('notification_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('sent_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('channel_used', sa.String(length=50), nullable=False),
        sa.Column('delivery_status', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['notification_id'], ['notifications.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Audit history logs of sent notifications"
    )
    op.create_index(op.f('ix_notifications_history_id'), 'notifications_history', ['id'], unique=False)
    op.create_index(op.f('ix_notifications_history_notification_id'), 'notifications_history', ['notification_id'], unique=False)

    # --- Research Tables ---
    op.create_table(
        'research_experiments',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('created_by_user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['auth_users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        comment="Research experiments testing readmission prediction frameworks"
    )
    op.create_index(op.f('ix_research_experiments_created_by_user_id'), 'research_experiments', ['created_by_user_id'], unique=False)
    op.create_index(op.f('ix_research_experiments_id'), 'research_experiments', ['id'], unique=False)
    op.create_index(op.f('ix_research_experiments_name'), 'research_experiments', ['name'], unique=True)

    op.create_table(
        'research_dataset_versions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('experiment_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('version_string', sa.String(length=50), nullable=False),
        sa.Column('file_path', sa.String(length=255), nullable=False),
        sa.Column('record_count', sa.Integer(), nullable=False),
        sa.Column('metadata_json', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['experiment_id'], ['research_experiments.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Version-controlled patient baseline datasets used in experiments"
    )
    op.create_index(op.f('ix_research_dataset_versions_experiment_id'), 'research_dataset_versions', ['experiment_id'], unique=False)
    op.create_index(op.f('ix_research_dataset_versions_id'), 'research_dataset_versions', ['id'], unique=False)

    op.create_table(
        'research_model_versions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('experiment_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('version_string', sa.String(length=50), nullable=False),
        sa.Column('model_path', sa.String(length=255), nullable=False),
        sa.Column('framework', sa.String(length=50), nullable=False),
        sa.Column('performance_metrics', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['experiment_id'], ['research_experiments.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Version-controlled SNN or classical model binaries"
    )
    op.create_index(op.f('ix_research_model_versions_experiment_id'), 'research_model_versions', ['experiment_id'], unique=False)
    op.create_index(op.f('ix_research_model_versions_id'), 'research_model_versions', ['id'], unique=False)

    op.create_table(
        'research_experiment_runs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('experiment_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('dataset_version_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('model_version_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['dataset_version_id'], ['research_dataset_versions.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['experiment_id'], ['research_experiments.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['model_version_id'], ['research_model_versions.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        comment="Execution runs evaluating a model version on a dataset version"
    )
    op.create_index(op.f('ix_research_experiment_runs_dataset_version_id'), 'research_experiment_runs', ['dataset_version_id'], unique=False)
    op.create_index(op.f('ix_research_experiment_runs_experiment_id'), 'research_experiment_runs', ['experiment_id'], unique=False)
    op.create_index(op.f('ix_research_experiment_runs_id'), 'research_experiment_runs', ['id'], unique=False)
    op.create_index(op.f('ix_research_experiment_runs_model_version_id'), 'research_experiment_runs', ['model_version_id'], unique=False)

    op.create_table(
        'research_experiment_metrics',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('run_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('metric_name', sa.String(length=100), nullable=False),
        sa.Column('value', sa.Double(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['run_id'], ['research_experiment_runs.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Logged numerical metrics for experiment runs"
    )
    op.create_index(op.f('ix_research_experiment_metrics_id'), 'research_experiment_metrics', ['id'], unique=False)
    op.create_index(op.f('ix_research_experiment_metrics_metric_name'), 'research_experiment_metrics', ['metric_name'], unique=False)
    op.create_index(op.f('ix_research_experiment_metrics_run_id'), 'research_experiment_metrics', ['run_id'], unique=False)

    op.create_table(
        'research_training_runs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('run_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('hyperparameters', sa.JSON(), nullable=True),
        sa.Column('epochs', sa.Integer(), nullable=False),
        sa.Column('final_loss', sa.Double(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['run_id'], ['research_experiment_runs.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('run_id'),
        comment="Specific model training logs and hyperparameters"
    )
    op.create_index(op.f('ix_research_training_runs_id'), 'research_training_runs', ['id'], unique=False)
    op.create_index(op.f('ix_research_training_runs_run_id'), 'research_training_runs', ['run_id'], unique=True)

    op.create_table(
        'research_evaluation_runs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('run_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('test_dataset_version_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('confusion_matrix', sa.JSON(), nullable=True),
        sa.Column('auroc', sa.Double(), nullable=True),
        sa.Column('auprc', sa.Double(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['run_id'], ['research_experiment_runs.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['test_dataset_version_id'], ['research_dataset_versions.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('run_id'),
        comment="Post-training evaluation performance metrics"
    )
    op.create_index(op.f('ix_research_evaluation_runs_id'), 'research_evaluation_runs', ['id'], unique=False)
    op.create_index(op.f('ix_research_evaluation_runs_run_id'), 'research_evaluation_runs', ['run_id'], unique=True)
    op.create_index(op.f('ix_research_evaluation_runs_test_dataset_version_id'), 'research_evaluation_runs', ['test_dataset_version_id'], unique=False)

    # --- Synthetic Data Tables ---
    op.create_table(
        'synthetic_patients',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_profile', sa.JSON(), nullable=False),
        sa.Column('generator_seed', sa.String(length=50), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        comment="Anonymized, synthetically generated patient demographic profiles"
    )
    op.create_index(op.f('ix_synthetic_patients_id'), 'synthetic_patients', ['id'], unique=False)

    op.create_table(
        'synthetic_events',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('synthetic_patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('event_data', sa.JSON(), nullable=False),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['synthetic_patient_id'], ['synthetic_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="Synthetically generated vital observations and clinical telemetry"
    )
    op.create_index(op.f('ix_synthetic_events_id'), 'synthetic_events', ['id'], unique=False)
    op.create_index(op.f('ix_synthetic_events_synthetic_patient_id'), 'synthetic_events', ['synthetic_patient_id'], unique=False)
    op.create_index(op.f('ix_synthetic_events_timestamp'), 'synthetic_events', ['timestamp'], unique=False)

    op.create_table(
        'synthetic_simulation_runs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('parameters', sa.JSON(), nullable=True),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        comment="Runs generating patient cohorts or telemetry streams"
    )
    op.create_index(op.f('ix_synthetic_simulation_runs_id'), 'synthetic_simulation_runs', ['id'], unique=False)

    # --- Future Modules Tables ---
    op.create_table(
        'future_digital_twins',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('state_variables', sa.JSON(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at_timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('patient_id'),
        comment="PLACEHOLDER: Physiological Digital Twin tracking states"
    )
    op.create_index(op.f('ix_future_digital_twins_id'), 'future_digital_twins', ['id'], unique=False)
    op.create_index(op.f('ix_future_digital_twins_patient_id'), 'future_digital_twins', ['patient_id'], unique=True)

    op.create_table(
        'future_neuromorphic_states',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('membrane_potentials', sa.JSON(), nullable=False),
        sa.Column('synaptic_weights_reference', sa.String(length=255), nullable=True),
        sa.Column('step_index', sa.Integer(), nullable=False),
        sa.Column('simulated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['clinical_patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="PLACEHOLDER: Spiking Neural Network neuronal state snapshots"
    )
    op.create_index(op.f('ix_future_neuromorphic_states_id'), 'future_neuromorphic_states', ['id'], unique=False)
    op.create_index(op.f('ix_future_neuromorphic_states_patient_id'), 'future_neuromorphic_states', ['patient_id'], unique=False)

    op.create_table(
        'future_kg_nodes',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('node_type', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=150), nullable=False),
        sa.Column('properties', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        comment="PLACEHOLDER: Clinical Knowledge Graph nodes (diseases, guidelines, drugs)"
    )
    op.create_index(op.f('ix_future_kg_nodes_id'), 'future_kg_nodes', ['id'], unique=False)
    op.create_index(op.f('ix_future_kg_nodes_name'), 'future_kg_nodes', ['name'], unique=True)
    op.create_index(op.f('ix_future_kg_nodes_node_type'), 'future_kg_nodes', ['node_type'], unique=False)

    op.create_table(
        'future_kg_edges',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('source_node_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('target_node_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('edge_type', sa.String(length=50), nullable=False),
        sa.Column('weight', sa.Double(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['source_node_id'], ['future_kg_nodes.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['target_node_id'], ['future_kg_nodes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment="PLACEHOLDER: Knowledge Graph relationship links"
    )
    op.create_index(op.f('ix_future_kg_edges_edge_type'), 'future_kg_edges', ['edge_type'], unique=False)
    op.create_index(op.f('ix_future_kg_edges_id'), 'future_kg_edges', ['id'], unique=False)
    op.create_index(op.f('ix_future_kg_edges_source_node_id'), 'future_kg_edges', ['source_node_id'], unique=False)
    op.create_index(op.f('ix_future_kg_edges_target_node_id'), 'future_kg_edges', ['target_node_id'], unique=False)

    op.create_table(
        'future_federated_nodes',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('node_name', sa.String(length=100), nullable=False),
        sa.Column('connection_url', sa.String(length=255), nullable=False),
        sa.Column('public_key', sa.String(length=255), nullable=True),
        sa.Column('last_active', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('node_name'),
        comment="PLACEHOLDER: Registered Federated Learning hospital nodes"
    )
    op.create_index(op.f('ix_future_federated_nodes_id'), 'future_federated_nodes', ['id'], unique=False)
    op.create_index(op.f('ix_future_federated_nodes_node_name'), 'future_federated_nodes', ['node_name'], unique=True)


def downgrade() -> None:
    # Drop in reverse order of creation to satisfy foreign key constraints
    tables = [
        'future_federated_nodes', 'future_kg_edges', 'future_kg_nodes', 'future_neuromorphic_states', 'future_digital_twins',
        'synthetic_simulation_runs', 'synthetic_events', 'synthetic_patients',
        'research_evaluation_runs', 'research_training_runs', 'research_experiment_metrics', 'research_experiment_runs',
        'research_model_versions', 'research_dataset_versions', 'research_experiments',
        'notifications_history', 'notifications',
        'recommendation_executions', 'recommendation_actions', 'recommendations',
        'explainability_history', 'explainability_feature_importance', 'explainability_shap',
        'prediction_snapshots', 'prediction_history', 'prediction_risk_predictions', 'prediction_models',
        'patient_events', 'event_sources', 'event_severities', 'event_types',
        'wearables_readings', 'wearable_devices',
        'lifestyle_nutrition', 'lifestyle_sleep', 'lifestyle_activity',
        'appointments_telemedicine', 'appointments_follow_ups', 'appointments',
        'medication_adherences', 'medication_administrations', 'medication_orders', 'medications',
        'lab_results', 'lab_reference_ranges', 'lab_tests',
        'vitals_glucose', 'vitals_oxygen_saturation', 'vitals_bmi', 'vitals_height', 'vitals_weight',
        'vitals_temperature', 'vitals_respiration', 'vitals_blood_pressure', 'vitals_heart_rate',
        'history_previous_admissions', 'history_procedures', 'history_allergies', 'history_conditions', 'history_diagnoses',
        'clinical_discharges', 'clinical_admissions', 'clinical_emergency_contacts', 'clinical_patients',
        'clinical_care_teams', 'clinical_physicians', 'clinical_departments', 'clinical_hospitals',
        'auth_audit_logs', 'auth_refresh_tokens', 'auth_sessions', 'auth_user_roles', 'auth_role_permissions',
        'auth_users', 'auth_roles', 'auth_permissions'
    ]
    for table in tables:
        op.drop_table(table)
