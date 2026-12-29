"""Remove 'NSP' from STATUT_OBS and rename ETA_BIO labels.

Revision ID: a4f7c2e913bd
Revises: c8d41e92f6a0
Create Date: 2026-12-29 00:00:00.000000

"""

from alembic import op

# revision identifiers, used by Alembic.
revision = "a4f7c2e913bd"
down_revision = "c8d41e92f6a0"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        DO $$
        DECLARE
            v_id_nsp integer;
            v_id_pr integer;
            r record;
        BEGIN
            SELECT id_nomenclature INTO v_id_nsp
            FROM ref_nomenclatures.t_nomenclatures
            WHERE id_type = ref_nomenclatures.get_id_nomenclature_type('STATUT_OBS')
              AND cd_nomenclature = 'NSP';

            IF v_id_nsp IS NULL THEN
                RETURN;
            END IF;

            v_id_pr := ref_nomenclatures.get_id_nomenclature('STATUT_OBS', 'Pr');

            IF to_regclass('ref_nomenclatures.cor_taxref_nomenclature') IS NOT NULL THEN
                EXECUTE 'DELETE FROM ref_nomenclatures.cor_taxref_nomenclature WHERE id_nomenclature = $1'
                USING v_id_nsp;
            END IF;

            FOR r IN
                SELECT
                    n.nspname AS schema_name,
                    cl.relname AS table_name,
                    a.attname AS column_name
                FROM pg_constraint c
                JOIN pg_class cl ON cl.oid = c.conrelid
                JOIN pg_namespace n ON n.oid = cl.relnamespace
                JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = c.conkey[1]
                WHERE c.contype = 'f'
                  AND c.confrelid = 'ref_nomenclatures.t_nomenclatures'::regclass
                  AND array_length(c.conkey, 1) = 1
            LOOP
                EXECUTE format(
                    'UPDATE %I.%I SET %I = $1 WHERE %I = $2',
                    r.schema_name, r.table_name, r.column_name, r.column_name
                ) USING v_id_pr, v_id_nsp;
            END LOOP;

            DELETE FROM ref_nomenclatures.t_nomenclatures
            WHERE id_nomenclature = v_id_nsp;
        END $$;
        """)
    op.execute("""
        UPDATE ref_nomenclatures.t_nomenclatures
        SET label_default = 'Vivant', label_fr = 'Vivant'
        WHERE id_type = ref_nomenclatures.get_id_nomenclature_type('ETA_BIO')
          AND cd_nomenclature = '2'
        """)
    op.execute("""
        UPDATE ref_nomenclatures.t_nomenclatures
        SET label_default = 'Mort', label_fr = 'Mort'
        WHERE id_type = ref_nomenclatures.get_id_nomenclature_type('ETA_BIO')
          AND cd_nomenclature = '3'
        """)


def downgrade():
    op.execute("""
        UPDATE ref_nomenclatures.t_nomenclatures
        SET label_default = 'Observé vivant', label_fr = 'Observé vivant'
        WHERE id_type = ref_nomenclatures.get_id_nomenclature_type('ETA_BIO')
          AND cd_nomenclature = '2'
        """)
    op.execute("""
        UPDATE ref_nomenclatures.t_nomenclatures
        SET label_default = 'Trouvé mort', label_fr = 'Trouvé mort'
        WHERE id_type = ref_nomenclatures.get_id_nomenclature_type('ETA_BIO')
          AND cd_nomenclature = '3'
        """)
    op.execute("""
        INSERT INTO ref_nomenclatures.t_nomenclatures (
            id_type, cd_nomenclature, mnemonique, label_default, definition_default,
            label_fr, definition_fr, source, statut, id_broader, hierarchy, active
        )
        SELECT
            ref_nomenclatures.get_id_nomenclature_type('STATUT_OBS'),
            'NSP', 'NSP', 'Ne Sait Pas', 'Ne Sait Pas : l''information n''est pas connue',
            'Ne Sait Pas', 'Ne Sait Pas : l''information n''est pas connue',
            'SINP', 'Validé', 0, '018.003', true
        WHERE NOT EXISTS (
            SELECT 1 FROM ref_nomenclatures.t_nomenclatures
            WHERE id_type = ref_nomenclatures.get_id_nomenclature_type('STATUT_OBS')
              AND cd_nomenclature = 'NSP'
        )
        """)
    op.execute("""
        DO $$
        BEGIN
            IF to_regclass('ref_nomenclatures.cor_taxref_nomenclature') IS NOT NULL THEN
                EXECUTE $sql$
                    INSERT INTO ref_nomenclatures.cor_taxref_nomenclature
                        (id_nomenclature, regne, group2_inpn)
                    SELECT ref_nomenclatures.get_id_nomenclature('STATUT_OBS', 'NSP'), 'all', 'all'
                    WHERE NOT EXISTS (
                        SELECT 1 FROM ref_nomenclatures.cor_taxref_nomenclature
                        WHERE id_nomenclature = ref_nomenclatures.get_id_nomenclature('STATUT_OBS', 'NSP')
                    )
                $sql$;
            END IF;
        END $$;
        """)
