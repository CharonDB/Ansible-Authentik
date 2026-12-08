def _resolve_flow_slug(self, slug):
    """Resolve a flow slug to its UUID. Returns None if slug is None."""
    if slug is None:
        return None

    try:
        response = self.client.flows.flows_instances_list(slug=slug)
    except Exception as e:
        self.fail(f"Error looking up flow with slug '{slug}': {str(e)}")

    if len(response.results) == 0:
        self.fail(
            f"Flow with slug '{slug}' not found. Please verify the flow exists in your Authentik instance."
        )

    if len(response.results) > 1:
        self.fail(f"Multiple flows found with slug '{slug}'")

    return response.results[0].pk
