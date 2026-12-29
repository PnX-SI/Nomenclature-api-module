"""Add 'Mo' (Modélisation) to STATUT_SOURCE.

Revision ID: c8d41e92f6a0
Revises: b19f75d0e9a3
Create Date: 2026-12-29 00:00:00.000000

"""

from alembic import op

# revision identifiers, used by Alembic.
revision = "c8d41e92f6a0"
down_revision = "b19f75d0e9a3"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        INSERT INTO ref_nomenclatures.t_nomenclatures (
            id_type, cd_nomenclature, mnemonique, label_default, definition_default,
            label_fr, definition_fr, source, statut, id_broader, hierarchy, active
        )
        SELECT
            ref_nomenclatures.get_id_nomenclature_type('STATUT_SOURCE'),
            'Mo', 'Mo', 'Modélisation',
            'Modélisation : l''observation est issue d''une modélisation.',
            'Modélisation',
            'Modélisation : l''observation est issue d''une modélisation.',
            'GEONATURE', 'Non validé', 0, '019.004', true
        WHERE NOT EXISTS (
            SELECT 1 FROM ref_nomenclatures.t_nomenclatures
            WHERE id_type = ref_nomenclatures.get_id_nomenclature_type('STATUT_SOURCE')
              AND cd_nomenclature = 'Mo'
        )
        """)


def downgrade():
    op.execute("""
        DELETE FROM ref_nomenclatures.t_nomenclatures
        WHERE id_type = ref_nomenclatures.get_id_nomenclature_type('STATUT_SOURCE')
          AND cd_nomenclature = 'Mo'
        """)
