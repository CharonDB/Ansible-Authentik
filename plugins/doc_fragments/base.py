from __future__ import absolute_import, division, print_function

__metaclass__ = type


class ModuleDocFragment(object):
    """Documentation fragments for Authentik modules"""

    PROVIDER = """
    options:
        server:
            description: 
                - The FQDN (or IP) of the Authentik server (e.g. https://authentik.example.com)
            type: str
            required: true
    
    """

    STATE = """
    options:
        state:
            description:
                - Desired state of the resource.
            type: str
            default: present
            choices: [ present, absent, gather ]
    """

    RETURN = """
    changed:
        description: Whether any change was made.
        type: bool
        returned: always
        sample: true
    failed:
        description: Whether the operation failed.
        type: bool
        returned: always
        sample: false
    msg:
        description: A message describing the result.
        type: str
        returned: always
        sample: "Application created successfully."
"""
