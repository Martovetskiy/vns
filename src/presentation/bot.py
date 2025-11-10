import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from src.application.usecase.assign_exam_use_case import AssignExamUseCase
from src.application.usecase.self_assign_exam_use_case import SelfAssignExamUseCase
from src.application.usecase.create_exam_variant_use_case import CreateExamVariantUseCase
from src.application.usecase.delete_user_use_case import DeleteUserUseCase
from src.application.usecase.generate_invite_code_use_case import GenerateInviteCodeUseCase
from src.application.usecase.get_all_exam_variants_use_case import GetAllExamVariantsUseCase
from src.application.usecase.get_all_themes_use_case import GetAllThemesUseCase
from src.application.usecase.get_exam_assignment_by_id_use_case import GetExamAssignmentByIdUseCase
from src.application.usecase.get_theme_questions_count_use_case import GetThemeQuestionsCountUseCase
from src.application.usecase.get_user_by_id_use_case import GetUserByIdUseCase
from src.application.usecase.get_user_exam_assignments_use_case import GetUserExamAssignmentsUseCase
from src.application.usecase.register_user_use_case import RegisterUserUseCase
from src.application.usecase.get_all_users_use_case import GetAllUsersUseCase
from src.application.usecase.update_user_role_use_case import UpdateUserRoleUseCase
from src.application.usecase.start_exam_use_case import StartExamUseCase
from src.application.usecase.get_active_exam_session_use_case import GetActiveExamSessionUseCase
from src.application.usecase.get_current_exam_question_use_case import GetCurrentExamQuestionUseCase
from src.application.usecase.answer_exam_question_use_case import AnswerExamQuestionUseCase
from src.application.usecase.complete_exam_use_case import CompleteExamUseCase
from src.application.usecase.get_exam_question_count_use_case import GetExamQuestionCountUseCase
from src.application.usecase.get_next_unanswered_question_use_case import GetNextUnansweredQuestionUseCase
from src.application.usecase.get_user_statistics_use_case import GetUserStatisticsUseCase
from src.application.usecase.get_assignment_details_use_case import GetAssignmentDetailsUseCase
from src.application.usecase.get_user_settings_use_case import GetUserSettingsUseCase
from src.application.usecase.update_learning_mode_use_case import UpdateLearningModeUseCase
from src.config import DATABASE_URL, BOT_TOKEN
from src.infrastructure.persistance.database import Database
from src.infrastructure.persistance.repository.sqlalchemy_exam_assignment_repository import SQLAlchemyExamAssignmentRepository
from src.infrastructure.persistance.repository.sqlalchemy_exam_variant_repository import SQLAlchemyExamVariantRepository
from src.infrastructure.persistance.repository.sqlalchemy_invite_code_repository import SQLAlchemyInviteCodeRepository
from src.infrastructure.persistance.repository.sqlalchemy_theme_repository import SQLAlchemyThemeRepository
from src.infrastructure.persistance.repository.sqlalchemy_user_repository import SQLAlchemyUserRepository
from src.infrastructure.persistance.repository.sqlalchemy_exam_session_repository import SQLAlchemyExamSessionRepository
from src.infrastructure.persistance.repository.sqlalchemy_question_repository import SQLAlchemyQuestionRepository
from src.infrastructure.persistance.repository.sqlalchemy_user_settings_repository import SQLAlchemyUserSettingsRepository
from src.infrastructure.service.random_invite_code_generator import RandomInviteCodeGenerator
from src.presentation.handler.admin_handler import AdminHandler
from src.presentation.handler.shared_handler import SharedHandler
from src.presentation.handler.employee_handler import EmployeeHandler
from src.presentation.handler.candidate_handler import CandidateHandler
from src.presentation.middleware.admin_middleware import AdminMiddleware
from src.presentation.middleware.employee_middleware import EmployeeMiddleware
from src.presentation.middleware.candidate_middleware import CandidateMiddleware

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def start_bot():
    logger.info("Starting bot...")

    database = Database(DATABASE_URL)
    database.create_all()
    logger.info("Database initialized")

    # Repositories
    user_repository = SQLAlchemyUserRepository(database)
    invite_code_repository = SQLAlchemyInviteCodeRepository(database)
    theme_repository = SQLAlchemyThemeRepository(database)
    exam_variant_repository = SQLAlchemyExamVariantRepository(database)
    exam_assignment_repository = SQLAlchemyExamAssignmentRepository(database)
    exam_session_repository = SQLAlchemyExamSessionRepository(database)
    question_repository = SQLAlchemyQuestionRepository(database)
    user_settings_repository = SQLAlchemyUserSettingsRepository(database)

    invite_code_generator = RandomInviteCodeGenerator()

    # Use cases
    generate_invite_code_use_case = GenerateInviteCodeUseCase(
        invite_code_repository=invite_code_repository,
        invite_code_generator=invite_code_generator
    )
    get_user_by_id_use_case = GetUserByIdUseCase(
        user_repository=user_repository
    )
    register_user_use_case = RegisterUserUseCase(
        user_repository=user_repository,
        invite_code_repository=invite_code_repository
    )

    get_all_users_use_case = GetAllUsersUseCase(
        user_repository=user_repository
    )

    get_all_themes_use_case = GetAllThemesUseCase(
        theme_repository=theme_repository
    )

    get_theme_questions_count_use_case = GetThemeQuestionsCountUseCase(
        theme_repository=theme_repository
    )

    create_exam_variant_use_case = CreateExamVariantUseCase(
        exam_variant_repository=exam_variant_repository,
        theme_repository=theme_repository
    )

    update_user_role_use_case = UpdateUserRoleUseCase(
        user_repository=user_repository
    )

    delete_user_use_case = DeleteUserUseCase(
        user_repository=user_repository
    )

    get_all_exam_variants_use_case = GetAllExamVariantsUseCase(
        exam_variant_repository=exam_variant_repository
    )

    assign_exam_use_case = AssignExamUseCase(
        exam_assignment_repository=exam_assignment_repository,
        exam_variant_repository=exam_variant_repository,
        user_repository=user_repository
    )

    self_assign_exam_use_case = SelfAssignExamUseCase(
        exam_assignment_repository=exam_assignment_repository,
        exam_variant_repository=exam_variant_repository,
        user_repository=user_repository
    )

    get_user_exam_assignments_use_case = GetUserExamAssignmentsUseCase(
        exam_assignment_repository=exam_assignment_repository
    )

    get_exam_assignment_by_id_use_case = GetExamAssignmentByIdUseCase(
        exam_assignment_repository=exam_assignment_repository
    )

    # Exam session use cases
    start_exam_use_case = StartExamUseCase(
        exam_session_repository=exam_session_repository,
        exam_assignment_repository=exam_assignment_repository,
        exam_variant_repository=exam_variant_repository,
        question_repository=question_repository
    )

    get_active_exam_session_use_case = GetActiveExamSessionUseCase(
        exam_session_repository=exam_session_repository
    )

    get_current_exam_question_use_case = GetCurrentExamQuestionUseCase(
        exam_session_repository=exam_session_repository,
        question_repository=question_repository
    )

    answer_exam_question_use_case = AnswerExamQuestionUseCase(
        exam_session_repository=exam_session_repository,
        question_repository=question_repository
    )

    complete_exam_use_case = CompleteExamUseCase(
        exam_session_repository=exam_session_repository,
        exam_assignment_repository=exam_assignment_repository
    )

    get_exam_question_count_use_case = GetExamQuestionCountUseCase(
        exam_session_repository=exam_session_repository
    )

    get_next_unanswered_question_use_case = GetNextUnansweredQuestionUseCase(
        exam_session_repository=exam_session_repository
    )
    get_user_statistics_use_case = GetUserStatisticsUseCase(
        exam_assignment_repository=exam_assignment_repository,
        exam_session_repository=exam_session_repository,
        exam_variant_repository=exam_variant_repository
    )
    get_assignment_details_use_case = GetAssignmentDetailsUseCase(
        exam_assignment_repository=exam_assignment_repository,
        exam_session_repository=exam_session_repository,
        exam_variant_repository=exam_variant_repository,
        question_repository=question_repository
    )

    get_user_settings_use_case = GetUserSettingsUseCase(
        user_settings_repository=user_settings_repository
    )

    update_learning_mode_use_case = UpdateLearningModeUseCase(
        user_settings_repository=user_settings_repository
    )

    # Handlers

    # Handlers
    admin_handler = AdminHandler(
        update_user_role_use_case=update_user_role_use_case,
        delete_user_use_case=delete_user_use_case,
        generate_invite_code_use_case=generate_invite_code_use_case,
        get_user_by_id_use_case=get_user_by_id_use_case,
        get_all_users_use_case=get_all_users_use_case,
        create_exam_variant_use_case=create_exam_variant_use_case,
        get_all_themes_use_case=get_all_themes_use_case,
        get_theme_questions_count_use_case=get_theme_questions_count_use_case,
        get_all_exam_variants_use_case=get_all_exam_variants_use_case,
        assign_exam_use_case=assign_exam_use_case,
        get_user_statistics_use_case=get_user_statistics_use_case,
        get_assignment_details_use_case=get_assignment_details_use_case,
    )
    shared_handler = SharedHandler(
        register_user_use_case,
        get_user_by_id_use_case
    )
    employee_handler = EmployeeHandler(
        get_user_by_id_use_case=get_user_by_id_use_case,
        get_user_exam_assignments_use_case=get_user_exam_assignments_use_case,
        get_exam_assignment_by_id_use_case=get_exam_assignment_by_id_use_case,
        get_all_exam_variants_use_case=get_all_exam_variants_use_case,
        self_assign_exam_use_case=self_assign_exam_use_case,
        start_exam_use_case=start_exam_use_case,
        get_active_exam_session_use_case=get_active_exam_session_use_case,
        get_current_exam_question_use_case=get_current_exam_question_use_case,
        answer_exam_question_use_case=answer_exam_question_use_case,
        complete_exam_use_case=complete_exam_use_case,
        get_exam_question_count_use_case=get_exam_question_count_use_case,
        get_next_unanswered_question_use_case=get_next_unanswered_question_use_case,
        get_user_settings_use_case=get_user_settings_use_case,
        update_learning_mode_use_case=update_learning_mode_use_case,
    )
    candidate_handler = CandidateHandler(
        get_user_by_id_use_case=get_user_by_id_use_case,
        get_user_exam_assignments_use_case=get_user_exam_assignments_use_case,
        get_exam_assignment_by_id_use_case=get_exam_assignment_by_id_use_case,
        get_all_exam_variants_use_case=get_all_exam_variants_use_case,
        start_exam_use_case=start_exam_use_case,
        get_active_exam_session_use_case=get_active_exam_session_use_case,
        get_current_exam_question_use_case=get_current_exam_question_use_case,
        answer_exam_question_use_case=answer_exam_question_use_case,
        complete_exam_use_case=complete_exam_use_case,
        get_exam_question_count_use_case=get_exam_question_count_use_case,
        get_next_unanswered_question_use_case=get_next_unanswered_question_use_case,
    )

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    # Подключаем middleware к роутерам
    admin_handler.router.message.middleware(AdminMiddleware(get_user_by_id_use_case))
    admin_handler.router.callback_query.middleware(AdminMiddleware(get_user_by_id_use_case))

    employee_handler.router.message.middleware(EmployeeMiddleware(get_user_by_id_use_case))
    employee_handler.router.callback_query.middleware(EmployeeMiddleware(get_user_by_id_use_case))

    candidate_handler.router.message.middleware(CandidateMiddleware(get_user_by_id_use_case))
    candidate_handler.router.callback_query.middleware(CandidateMiddleware(get_user_by_id_use_case))


    dp = Dispatcher()

    dp.include_router(shared_handler.router)
    dp.include_router(admin_handler.router)
    dp.include_router(employee_handler.router)
    dp.include_router(candidate_handler.router)

    logger.info("Bot is starting polling...")

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        database.close()
        logger.info("Bot stopped")

