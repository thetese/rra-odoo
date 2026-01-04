# -*- coding: utf-8 -*-
from . import models
from . import controllers
from . import wizards

def post_init_hook(env):
    """Initialize database UUID on first install"""
    from .models.database_identity import DatabaseIdentity
    DatabaseIdentity.ensure_database_uuid(env)
