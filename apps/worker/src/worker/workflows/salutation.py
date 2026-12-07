import mistralai.workflows as workflows
from pydantic import BaseModel


class SalutationInput(BaseModel):
    prenom: str


class SalutationOutput(BaseModel):
    message: str


@workflows.activity()
async def composer_salutation(prenom: str) -> str:
    return f"Bonjour {prenom}, bienvenue dans Mistral Workflows !"


@workflows.workflow.define(name="salutation_demo")
class SalutationWorkflow:
    @workflows.workflow.entrypoint
    async def run(self, data: SalutationInput) -> SalutationOutput:
        message = await composer_salutation(data.prenom)
        return SalutationOutput(message=message)
