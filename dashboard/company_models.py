"""
Company models moved to organization.models
This file is kept for backward compatibility but imports from organization
"""
from organization.models import Company, CompanyOwner, CompanyUser

__all__ = ['Company', 'CompanyOwner', 'CompanyUser']
