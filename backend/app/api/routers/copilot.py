from fastapi import APIRouter

from app.api.deps import CopilotServiceDep
from app.schemas.copilot import CopilotChatRequest, CopilotChatResponse

router = APIRouter(prefix="/copilot", tags=["copilot"])


@router.post("/chat", response_model=CopilotChatResponse, summary="Chat with Reach Copilot")
async def chat(data: CopilotChatRequest, service: CopilotServiceDep) -> CopilotChatResponse:
    """TDD §5.7 / §6.3: runs the controlled Groq tool-calling loop and
    returns a conversational reply plus any actions taken."""
    return await service.chat(data)
