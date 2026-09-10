
class DummyModule(AuthentikBaseModule):
    RESOURCE_NAME = "dummy"

    def get_resource(self):
        return self._current

    def create_resource(self):
        self.created = True
        return {"id": 1}

    def update_resource(self, current):
        self.updated = True
        return {"changed": False}

    def delete_resource(self, current):
        self.deleted = True