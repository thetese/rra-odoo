# -*- coding: utf-8 -*-
import uuid
from odoo import api, models


class DatabaseIdentity:
    """Manages permanent database UUID to prevent license copying"""

    DB_UUID_PARAM = 'rra_ebm.database_uuid'

    @staticmethod
    def ensure_database_uuid(env):
        """Generate and store database UUID if not exists"""
        IrConfigParameter = env['ir.config_parameter'].sudo()
        existing_uuid = IrConfigParameter.get_param(DatabaseIdentity.DB_UUID_PARAM)

        if not existing_uuid:
            new_uuid = str(uuid.uuid4())
            IrConfigParameter.set_param(DatabaseIdentity.DB_UUID_PARAM, new_uuid)
            return new_uuid

        return existing_uuid

    @staticmethod
    def get_database_uuid(env):
        """Retrieve the database UUID"""
        return env['ir.config_parameter'].sudo().get_param(DatabaseIdentity.DB_UUID_PARAM)

    @staticmethod
    def verify_database_uuid(env, expected_uuid):
        """Verify if provided UUID matches database UUID"""
        actual_uuid = DatabaseIdentity.get_database_uuid(env)
        return actual_uuid == expected_uuid
