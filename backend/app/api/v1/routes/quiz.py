from fastapi import APIRouter, Depends

from app.core.config import get_settings
from app.models.common import ApiResponse
from app.models.quiz import Quiz, QuizRequest
from app.services.quiz_service import QuizService
from app.utils.content_filter import parse_sensitive_words


router = APIRouter(prefix="/quiz", tags=["quiz"])


def get_quiz_service() -> QuizService:
    settings = get_settings()
    return QuizService(
        chain=None,
        sensitive_words=parse_sensitive_words(settings.sensitive_words),
    )


@router.post("/generate", response_model=ApiResponse[Quiz])
async def generate_quiz(
    request: QuizRequest,
    service: QuizService = Depends(get_quiz_service),
) -> ApiResponse[Quiz]:
    quiz = await service.generate(
        request.user_input, request.question_count, request.difficulty
    )
    return ApiResponse(data=quiz)
