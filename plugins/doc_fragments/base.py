from __future__ import absolute_import, division, print_function

__metaclass__ = type


class ModuleDocFragment(object):
    """Documentation fragments for Authentik modules"""

    # Keep this in sync by hand with AUTHENTIK_COMMON_ARGS in
    # plugins/module_utils/authentik_base_module.py - doc fragments are plain
    # strings, there is no automatic generation from the argspec.
    PROVIDER = """
    options:
        server_url:
            description:
                - The URL of the Authentik server, including the API path (e.g. https://authentik.example.com/api/v3).
                - Falls back to the E(AUTHENTIK_SERVER_URL) environment variable.
            type: str
            required: true
        api_token:
            description:
                - API token used to authenticate against the Authentik API.
                - Falls back to the E(AUTHENTIK_API_TOKEN) environment variable.
            type: str
            required: false
        verify_ssl:
            description:
                - Whether to verify the Authentik server's SSL certificate.
            type: bool
            default: true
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
